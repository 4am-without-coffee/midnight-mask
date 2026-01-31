"""
Visual Novel Example - Integration of Dialogue System with arepy-ui
With camera support for 320x180 resolution and render-to-texture
"""

import pyray as pr

from arepy import ArepyEngine, Color, Rect, Renderer2D, SystemPipeline
from arepy.asset_store import AssetStore
from arepy.ecs import Entities, Query, With
from arepy.bundle.components.transform import Transform
from arepy.engine.input import MouseButton, Key
from arepy.math import Vec2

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
)

from game.dialogue import DialogueSystem
from game.camera import (
    create_camera_entity,
    get_camera_entity,
    update_camera,
    GAME_WIDTH,
    GAME_HEIGHT,
    ZOOM_LEVEL,
)
from game.render_context import begin_game_render, end_game_render, get_game_texture
from game.asset_registry import register_assets


# Sample dialogue script
SAMPLE_SCRIPT = """
[scene classroom]
[bg classroom_morning]
[fade 1.5 #000000]

[music ambient.mp3 true]

[enter alice left]
[enter bob right]

[flip_w alice]
[flip_h bob]
[flip_w bob]
Alice (happy): Good morning! How are you doing today?

Bob (neutral): I'm doing well, thanks for asking.

[narrate]
The sun was shining through the classroom windows.

[think]
I hope today will be a good day...

[speed 0.03]
Alice (serious): I need [pause 0.5] to tell you something important.

[color #FF0000]
[style shake]
Alice: SOMETHING TERRIBLE HAS HAPPENED!
[clear]

[choice]
- What happened?
  [jump explain]
- I don't want to know
  [jump ignore]
- *Stay silent*
  [jump silence]
[endchoice]

[label explain]
Alice: Someone stole the exam...

[label ignore]
Alice: I understand.
[exit alice]

[label silence]
Alice: ...
[pause 2.0]
Alice: I see.

[slide left 1.0]
[scene hallway]
[bg hallway_afternoon]

[sfx door_open.wav]

[flash 0.3 #FFFFFF]

[fade 2.0]
[scene ending]
[bg sunset]
[fade 2.0 #000000]

[set friendship 10]
[if friendship > 5]
Alice: You're a good friend.
[else]
Alice: I don't know you very well.
[endif]

[wait 3.0]

[stopmusic]
"""


class VisualNovelWorld:
    """Main world for the visual novel"""

    def __init__(self, game: ArepyEngine):
        self.game = game
        # Game resolution (320x180)
        self.width = GAME_WIDTH
        self.height = GAME_HEIGHT

        # Initialize UI manager
        self.ui_manager = UIManager.from_engine(game)

        # Initialize dialogue system
        self.dialogue_system = DialogueSystem(self.width, self.height)
        self.dialogue_system.load_script(SAMPLE_SCRIPT)

        # Set up callbacks
        self.dialogue_system.on_dialogue_start = self._on_dialogue_start
        self.dialogue_system.on_dialogue_end = self._on_dialogue_end
        self.dialogue_system.on_choice_presented = self._on_choice_presented
        self.dialogue_system.on_scene_change = self._on_scene_change

        # UI elements - initialized in _setup_ui
        self.dialogue_box: Node
        self.speaker_name: Text
        self.dialogue_text: Text
        self.choice_buttons: list[Button] = []
        self.continue_indicator: Node
        self.choice_container: Node

        # Background
        self.background_color = Color(25, 25, 35, 255)

        # Setup camera
        create_camera_entity(game)

        # Setup UI
        self._setup_ui()

        # Start dialogue
        self.dialogue_system.start()

    def _setup_ui(self):
        """Create the visual novel UI layout"""
        # Root container
        root = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.percent(100),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.END,
                align_items=AlignItems.CENTER,
                background_color=UIColor(0, 0, 0, 0),  # Transparent
            )
        )

        # Dialogue box container - sized for 1280x720 window
        self.dialogue_box = Node(
            style=Style(
                width=Unit.percent(90),
                height=Unit.px(160),  # Larger for 1280x720
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.START,
                align_items=AlignItems.START,
                padding=Spacing.all(16),
                background_color=UIColor(0, 0, 0, 200),
                border_radius=8,
                margin=Spacing.all(16),
            )
        )

        # Speaker name - larger font for 1280x720
        self.speaker_name = Text(
            text="",
            size=24,
            color=UIColor(255, 200, 100, 255),
        )

        # Dialogue text - larger font for 1280x720
        self.dialogue_text = Text(
            text="",
            size=20,
            color=UIColor(255, 255, 255, 255),
        )

        # Continue indicator (shown when waiting for input)
        self.continue_indicator = Node(
            style=Style(
                width=Unit.px(16),
                height=Unit.px(16),
                background_color=UIColor(255, 255, 255, 255),
                border_radius=8,
                position=PositionType.ABSOLUTE,
                right=Unit.px(16),
                bottom=Unit.px(16),
            )
        )
        self.continue_indicator.style.visible = False

        # Assemble dialogue box
        self.dialogue_box.add_child(self.speaker_name)
        self.dialogue_box.add_child(Node(style=Style(height=Unit.px(8))))  # Spacer
        self.dialogue_box.add_child(self.dialogue_text)
        self.dialogue_box.add_child(self.continue_indicator)

        # Choice container (initially hidden)
        self.choice_container = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.percent(100),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.CENTER,
                background_color=UIColor(0, 0, 0, 150),
                visible=False,
            )
        )

        root.add_child(self.choice_container)
        root.add_child(self.dialogue_box)

        self.ui_manager.set_root(root)

    def _on_dialogue_start(self):
        """Called when dialogue starts"""
        print("Dialogue started")

    def _on_dialogue_end(self):
        """Called when dialogue ends"""
        print("Dialogue ended")
        # Could transition to main menu or credits here

    def _on_choice_presented(self, choices):
        """Called when choices are presented"""
        # Clear previous choices
        self.choice_container.children.clear()
        self.choice_buttons.clear()

        # Show choice container
        self.choice_container.style.visible = True
        self.dialogue_box.style.visible = False

        # Create buttons for each choice
        for i, choice in enumerate(choices):
            # Use default argument to capture i by value
            def make_handler(idx):
                return lambda: self._on_choice_selected(idx)

            btn = Button(
                text=choice.text,
                on_click=make_handler(i),
                style=Style(
                    width=Unit.px(400),  # Larger for 1280x720
                    height=Unit.px(50),  # Larger for 1280x720
                    margin=Spacing.all(8),
                    background_color=UIColor(50, 50, 70, 230),
                    border_radius=8,
                ),
            )
            self.choice_buttons.append(btn)
            self.choice_container.add_child(btn)

    def _on_choice_selected(self, choice_index: int):
        """Handle choice selection"""
        self.choice_container.style.visible = False
        self.dialogue_box.style.visible = True
        self.dialogue_system.select_choice(choice_index)

    def _on_scene_change(self, scene_name: str):
        """Called when scene changes"""
        print(f"Scene changed to: {scene_name}")
        # Could load different backgrounds here

    def update(self, dt: float):
        """Update dialogue system and UI"""
        # Update dialogue system
        self.dialogue_system.update(dt)

        # Update UI
        wheel_scroll = self.game.input.get_mouse_wheel_delta()
        self.ui_manager.update(dt, wheel_scroll=wheel_scroll)

        # Update camera
        update_camera(self.game)

        # Update dialogue text display
        if self.dialogue_system.is_active():
            speaker = self.dialogue_system.get_current_speaker()
            text = self.dialogue_system.text_renderer.transformer.get_visible_text()

            if speaker:
                self.speaker_name.text = speaker
                self.speaker_name.style.visible = True
            else:
                self.speaker_name.style.visible = False

            self.dialogue_text.text = text

            # Show continue indicator when waiting for input
            self.continue_indicator.style.visible = (
                self.dialogue_system.is_waiting()
                and not self.dialogue_system.state.is_waiting_for_choice
            )

    def on_input(self):
        """Handle user input"""
        if self.dialogue_system.is_active():
            self.dialogue_system.on_input()

    def render(self, renderer: Renderer2D, asset_store: AssetStore):
        """Render the visual novel using render-to-texture approach"""
        renderer.start_frame()

        # Clear the screen first
        renderer.clear(color=self.background_color)

        # Begin rendering to game texture (320x180)
        begin_game_render(renderer, asset_store)

        # Clear game texture
        renderer.clear(color=self.background_color)

        # Render characters using sprite textures
        self._render_characters(renderer, asset_store)

        # End rendering to game texture
        end_game_render(renderer)

        # Get the game texture and draw it scaled to the screen
        game_texture = get_game_texture(renderer, asset_store)

        # Calculate scaling to fit the window while maintaining aspect ratio
        window_width = pr.get_screen_width()
        window_height = pr.get_screen_height()

        # Draw the game texture scaled to fill the screen
        # Using renderer's draw_texture_ex for proper scaling
        renderer.draw_texture_ex(
            game_texture,
            Rect(0, 0, GAME_WIDTH, GAME_HEIGHT),  # Source rectangle
            Rect(0, 0, window_width, window_height),  # Destination rectangle
            (0, 0),  # Origin
            0.0,  # Rotation
            Color(255, 255, 255, 255),  # Tint (white)
        )

        # Render UI on top (at screen resolution)
        self.ui_manager.render()

        renderer.end_frame()

    def _render_characters(self, renderer: Renderer2D, asset_store: AssetStore):
        """Render characters in the scene using sprite textures

        Note: The camera handles all zoom/scaling. We draw at 1:1 scale
        and the camera transforms everything automatically.
        """
        if not self.dialogue_system.scene_manager.current_scene:
            return

        # Get camera component
        from game.camera import get_camera_component

        camera = get_camera_component()

        if camera:
            renderer.begin_camera_mode(camera)

        for (
            char_name,
            char,
        ) in self.dialogue_system.scene_manager.current_scene.characters.items():
            # Calculate position (in game coordinates 320x180)
            # Note: NO ZOOM multiplication - camera handles it!
            x = char.position.x * self.width
            y = char.position.y * self.height

            # Get sprite texture from asset store
            sprite_id = f"sprite::{char_name}"
            try:
                sprite_texture = asset_store.get_texture(sprite_id)

                # Get actual texture dimensions from the texture itself
                tex_width, tex_height = sprite_texture.get_size()

                # Draw the actual sprite texture at 1:1 scale
                # The camera will handle all zooming automatically
                size_w = int(tex_width * char.position.scale)  # No hardcoded values!
                size_h = int(tex_height * char.position.scale)  # No hardcoded values!

                # Apply opacity as tint
                alpha = int(255 * char.position.opacity)
                tint = Color(255, 255, 255, alpha)

                # Draw sprite centered at position, with bottom at y
                # Apply dynamic flip based on character state
                src_w = tex_width
                src_h = tex_height

                # Flip horizontal: negate width
                if char.flip_h:
                    src_w = -tex_width

                # Flip vertical: negate height
                if char.flip_w:
                    src_h = -tex_height

                renderer.draw_texture_ex(
                    sprite_texture,
                    Rect(0, 0, src_w, src_h),  # Source with dynamic flip
                    Rect(
                        x - size_w // 2, y - size_h, size_w, size_h
                    ),  # Dest: positioned
                    (0, 0),  # Origin
                    0.0,  # Rotation
                    tint,
                )
            except Exception as e:
                # Fallback: draw colored rectangle if sprite not found
                # Use default size for fallback
                fallback_size = 64
                size_w = int(fallback_size * char.position.scale)
                size_h = int(fallback_size * char.position.scale)
                alpha = int(255 * char.position.opacity)

                if char_name == "alice":
                    color = Color(255, 150, 150, alpha)
                elif char_name == "bob":
                    color = Color(150, 150, 255, alpha)
                else:
                    color = Color(200, 200, 200, alpha)

                renderer.draw_rectangle(
                    Rect(x - size_w // 2, y - size_h, size_w, size_h), color=color
                )

        if camera:
            renderer.end_camera_mode()


# Global instance for ECS systems
_visual_novel: VisualNovelWorld | None = None


def update_system(renderer: Renderer2D) -> None:
    """ECS update system"""
    global _visual_novel
    if _visual_novel is None:
        return

    dt = renderer.get_delta_time()

    # Check for input
    if _visual_novel.game.input.is_mouse_button_pressed(
        MouseButton.LEFT
    ) or _visual_novel.game.input.is_key_pressed(Key.SPACE):
        _visual_novel.on_input()

    _visual_novel.update(dt)


def render_system(
    renderer: Renderer2D,
    asset_store: AssetStore,
) -> None:
    """ECS render system"""
    global _visual_novel
    if _visual_novel is None:
        return

    _visual_novel.render(renderer, asset_store)


def main():
    """Main entry point"""
    global _visual_novel

    # Window size (larger for visibility)
    WINDOW_WIDTH = 1280
    WINDOW_HEIGHT = 720

    # Create game
    game = ArepyEngine(
        title="Visual Novel Example",
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
    )

    world = game.create_world("visual_novel")

    # Register all assets (including render textures)
    print("=== Registering Assets ===")
    register_assets(game)
    print("=== Assets Registered ===")

    # Create visual novel instance before running the game
    _visual_novel = VisualNovelWorld(game)

    # Add systems
    world.add_system(SystemPipeline.UPDATE, update_system)
    world.add_system(SystemPipeline.RENDER, render_system)

    game.set_current_world("visual_novel")
    game.run()


if __name__ == "__main__":
    main()
