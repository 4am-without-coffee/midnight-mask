"""
Main Menu Systems - Telltale Games Style
Handles update and render for the main menu.
"""

from typing import Callable, Optional
import pyray as pr
import math

from arepy import ArepyEngine
from arepy.engine.renderer.renderer_2d import Renderer2D
from arepy import Color
from arepy_ui import (
    UIManager,
    Node,
    Text,
    Button,
    Style,
    Color as UIColor,
    Unit,
    FlexDirection,
    JustifyContent,
    AlignItems,
    Spacing,
    PositionType,
    load_font,
)
from arepy import TextureFilter

from game.visual_novel import config
from game.render_context import begin_game_render, end_game_render, get_game_texture
from game.shaders import get_global_shaders


# ============================================
# MENU STATE
# ============================================


class MainMenuState:
    """State for the main menu"""

    def __init__(self):
        self.is_active: bool = True
        self.selected_option: int = 0
        self.fade_alpha: float = 0.0
        self.fade_in_complete: bool = False
        self.time_elapsed: float = 0.0
        self.title_offset_y: float = 0.0
        self.on_start_game: Optional[Callable[[], None]] = None
        self.ui_manager: Optional[UIManager] = None
        self.background_texture = None
        self.shader = None
        self.start_button: Optional[Button] = None
        self.game: Optional[ArepyEngine] = None


_menu_state: Optional[MainMenuState] = None


def get_menu_state() -> MainMenuState:
    """Get the menu state, creating if needed"""
    global _menu_state
    if _menu_state is None:
        _menu_state = MainMenuState()
    return _menu_state


def set_menu_callback(on_start: Callable[[], None]):
    """Set the callback for when game starts"""
    state = get_menu_state()
    state.on_start_game = on_start


# ============================================
# SHADER LOADING
# ============================================


def load_menu_shader():
    """Load the CRT effect shader for menu"""
    state = get_menu_state()
    try:
        state.shader = pr.load_shader("", "assets/shaders/crt_menu.frag")
    except Exception as e:
        print(f"Warning: Could not load CRT menu shader: {e}")
        state.shader = None


# ============================================
# UI SETUP
# ============================================


def setup_menu_ui(game):
    """Setup the main menu UI - Telltale Games style"""
    state = get_menu_state()
    state.game = game  # Store game reference

    # Create UIManager first (this configures the runtime)
    state.ui_manager = UIManager.from_engine(game)

    # Load custom pixel font AFTER UIManager is created
    # Use base_size=16 for crisp pixel rendering at small sizes
    load_font(
        "pixel",
        "assets/fonts/dogica/TTF/dogicapixel.ttf",
        base_size=12,
        set_as_default=True,
    )

    # Use point filtering for crisp pixel font
    state.ui_manager.set_font_texture_filter(TextureFilter.NEAREST)

    # Root container - full screen
    root = Node(
        style=Style(
            width=Unit.percent(100),
            height=Unit.percent(100),
            flex_direction=FlexDirection.COLUMN,
            justify_content=JustifyContent.CENTER,  # Center everything
            align_items=AlignItems.CENTER,
            padding=Spacing.symmetric(vertical=40, horizontal=40),
            background_color=UIColor(0, 0, 0, 0),  # Transparent
        )
    )

    # ========== MAIN CONTENT - Centered vertically ==========
    main_content = Node(
        style=Style(
            flex_direction=FlexDirection.COLUMN,
            align_items=AlignItems.CENTER,
            gap=20,
        )
    )

    # Title container
    title_container = Node(
        style=Style(
            flex_direction=FlexDirection.COLUMN,
            align_items=AlignItems.CENTER,
            gap=18,
        )
    )

    title_text = Text(
        text="BEFORE I",
        size=42,
        color=UIColor(25, 50, 120, 255),  # Deep blue
        font_name="pixel",
    )

    subtitle_text = Text(
        text="LEAVE",
        size=52,
        color=UIColor(200, 80, 60, 255),  # Vibrant coral red
        font_name="pixel",
    )

    # Tagline
    tagline_text = Text(
        text="Every choice reveals who you are",
        size=8,
        color=UIColor(255, 255, 255, 255),  # White
        font_name="pixel",
    )

    title_container.add_child(title_text)
    title_container.add_child(subtitle_text)
    title_container.add_child(Node(style=Style(height=Unit.px(8))))
    title_container.add_child(tagline_text)

    # ========== Credits ==========
    credits_container = Node(
        style=Style(
            flex_direction=FlexDirection.COLUMN,
            align_items=AlignItems.CENTER,
            gap=4,
            margin=Spacing.symmetric(vertical=20, horizontal=0),
        )
    )

    # Participants label
    participants_label = Text(
        text="TEAM",
        size=12,
        color=UIColor(255, 255, 255, 255),  # Warm orange
        font_name="pixel",
    )

    # Separator
    separator_top = Node(
        style=Style(
            width=Unit.px(180),
            height=Unit.px(1),
            background_color=UIColor(255, 255, 255, 150),
            margin=Spacing.symmetric(vertical=0, horizontal=0),
        )
    )

    # Team members
    credit_color = UIColor(255, 255, 255, 255)  # White
    credit_size = 8

    credit1 = Text(
        text="Ernesto Lopez", size=credit_size, color=credit_color, font_name="pixel"
    )
    credit2 = Text(
        text="Abrahan Gil", size=credit_size, color=credit_color, font_name="pixel"
    )
    credit3 = Text(
        text="Norlet Flores", size=credit_size, color=credit_color, font_name="pixel"
    )
    credit4 = Text(
        text="Matheus Suzart", size=credit_size, color=credit_color, font_name="pixel"
    )
    credit5 = Text(
        text="Gabriela Moncada", size=credit_size, color=credit_color, font_name="pixel"
    )

    credits_container.add_child(participants_label)
    credits_container.add_child(separator_top)
    credits_container.add_child(credit1)
    credits_container.add_child(credit2)
    credits_container.add_child(credit3)
    credits_container.add_child(credit4)
    credits_container.add_child(credit5)

    # Assemble main content
    main_content.add_child(title_container)
    main_content.add_child(credits_container)

    # ========== BOTTOM - Start Button (absolute positioned) ==========
    button_container = Node(
        style=Style(
            flex_direction=FlexDirection.COLUMN,
            align_items=AlignItems.CENTER,
            gap=8,
            position=PositionType.ABSOLUTE,
            bottom=Unit.px(60),
            width=Unit.percent(100),
        )
    )

    def on_start_click():
        state = get_menu_state()
        if state.on_start_game:
            state.on_start_game()

    # Start button - elegant, minimal with rounded borders
    state.start_button = Button(
        text="START",
        on_click=on_start_click,
        width=Unit.px(180),
        height=Unit.px(40),
        bg_color=UIColor(255, 255, 255, 230),
        text_color=UIColor(0, 0, 0, 255),
        border_radius=24,
        font_size=12,
    )

    # Built with - small footer
    built_with = Text(
        text="Built with arepy & arepy-ui",
        size=6,
        color=UIColor(100, 80, 120, 180),  # Soft purple
        font_name="pixel",
    )

    button_container.add_child(state.start_button)
    button_container.add_child(Node(style=Style(height=Unit.px(8))))
    button_container.add_child(built_with)

    # Assemble root (main content centered, button at bottom)
    root.add_child(main_content)
    root.add_child(button_container)

    state.ui_manager.set_root(root)


# ============================================
# UPDATE SYSTEM
# ============================================


def main_menu_update_system(renderer: Renderer2D) -> None:
    """Update the main menu"""
    state = get_menu_state()
    if not state.is_active:
        return

    dt = renderer.get_delta_time()
    state.time_elapsed += dt

    # Update global shaders time
    get_global_shaders().update(dt)

    # Update UI (handles button clicks, hover, etc.)
    if state.ui_manager:
        state.ui_manager.update(dt)

    # Fade in effect
    if not state.fade_in_complete:
        state.fade_alpha = min(1.0, state.fade_alpha + dt * 0.5)
        if state.fade_alpha >= 1.0:
            state.fade_in_complete = True

    # Title floating animation
    state.title_offset_y = math.sin(state.time_elapsed * 0.8) * 3


# ============================================
# RENDER SYSTEM
# ============================================


def main_menu_render_system(renderer: Renderer2D) -> None:
    """Render the main menu with Telltale-style visuals"""
    state = get_menu_state()
    if not state.is_active or state.game is None:
        return

    asset_store = state.game.get_asset_store()

    # Begin rendering to game texture (320x180)
    begin_game_render(renderer, asset_store)
    renderer.clear(Color(15, 15, 20, 255))

    # Draw background if loaded
    try:
        bg_texture = asset_store.get_texture("bg::main-ui")
        tex_w, tex_h = bg_texture.get_size()

        # Draw background with slight tint for mood
        from arepy.engine.renderer.renderer_2d import Rect

        renderer.draw_texture_ex(
            bg_texture,
            Rect(0, 0, tex_w, tex_h),
            Rect(0, 0, config.GAME_WIDTH, config.GAME_HEIGHT),
            (0, 0),
            0.0,
            Color(255, 255, 255, 255),  # Full color
        )
    except Exception:
        pass

    # Draw vignette overlay manually (dark edges)
    _draw_vignette(renderer)

    # Draw dark gradient at bottom for credits readability
    _draw_bottom_gradient(renderer)

    end_game_render(renderer)

    # Draw to screen with pixel-perfect scaling
    game_texture = get_game_texture(renderer, asset_store)
    window_width = pr.get_screen_width()
    window_height = pr.get_screen_height()

    # Calculate integer scale factor
    scale_x = window_width // config.GAME_WIDTH
    scale_y = window_height // config.GAME_HEIGHT
    scale = min(scale_x, scale_y)

    scaled_width = config.GAME_WIDTH * scale
    scaled_height = config.GAME_HEIGHT * scale
    offset_x = (window_width - scaled_width) // 2
    offset_y = (window_height - scaled_height) // 2

    # Clear letterbox area
    renderer.clear(Color(0, 0, 0, 255))

    from arepy.engine.renderer.renderer_2d import Rect

    # Apply CRT shader effect using global shaders
    global_shaders = get_global_shaders()
    global_shaders.begin_crt(scaled_width, scaled_height)

    renderer.draw_texture_ex(
        game_texture,
        Rect(0, 0, config.GAME_WIDTH, -config.GAME_HEIGHT),
        Rect(offset_x, offset_y, scaled_width, scaled_height),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )

    global_shaders.end_crt()

    # Render UI on top
    if state.ui_manager:
        state.ui_manager.render()

    # Fade overlay (for fade in effect)
    if state.fade_alpha < 1.0:
        alpha = int((1.0 - state.fade_alpha) * 255)
        pr.draw_rectangle(0, 0, window_width, window_height, pr.Color(0, 0, 0, alpha))


def _draw_vignette(renderer: Renderer2D):
    """Draw vignette effect (darkened edges)"""
    from arepy.engine.renderer.renderer_2d import Rect

    # Semi-transparent black overlays at edges
    edge_alpha = 80
    edge_width = 40

    # Left edge
    for i in range(edge_width):
        alpha = int(edge_alpha * (1.0 - i / edge_width))
        renderer.draw_rectangle(
            Rect(i, 0, 1, config.GAME_HEIGHT), Color(0, 0, 0, alpha)
        )

    # Right edge
    for i in range(edge_width):
        alpha = int(edge_alpha * (1.0 - i / edge_width))
        renderer.draw_rectangle(
            Rect(config.GAME_WIDTH - i - 1, 0, 1, config.GAME_HEIGHT),
            Color(0, 0, 0, alpha),
        )

    # Top edge
    for i in range(30):
        alpha = int(edge_alpha * (1.0 - i / 30))
        renderer.draw_rectangle(Rect(0, i, config.GAME_WIDTH, 1), Color(0, 0, 0, alpha))


def _draw_bottom_gradient(renderer: Renderer2D):
    """Draw gradient at bottom for credits area"""
    from arepy.engine.renderer.renderer_2d import Rect

    gradient_height = 60
    for i in range(gradient_height):
        progress = i / gradient_height
        alpha = int(150 * progress)
        y = config.GAME_HEIGHT - gradient_height + i
        renderer.draw_rectangle(Rect(0, y, config.GAME_WIDTH, 1), Color(0, 0, 0, alpha))
