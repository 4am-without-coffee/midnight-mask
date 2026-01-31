"""
Visual Novel Game State
Manages the complete visual novel state including UI and dialogue.
"""

from arepy_ui import (
    UIManager, Node, Text, Button, Style, Color as UIColor,
    Unit, FlexDirection, JustifyContent, AlignItems, Spacing, PositionType
)
from arepy import Color

from game.dialogue import DialogueSystem
from game.visual_novel import config
from game.visual_novel.effects import EffectsManager
from game.visual_novel.config import COLORS


class VisualNovelState:
    """Manages the complete visual novel state"""

    def __init__(self, game):
        self.game = game
        self.ui_manager = UIManager.from_engine(game)
        self.dialogue_system: DialogueSystem | None = None
        self.effects = EffectsManager()

        # UI elements - initialized in _setup_ui
        self.dialogue_box: Node
        self.speaker_name: Text
        self.dialogue_text: Text
        self.choice_container: Node
        self.continue_indicator: Node
        self.choice_buttons: list[Button] = []
        
        # Cinematic text (centered, full screen)
        self.cinematic_container: Node
        self.cinematic_text: Text
        
        # Track if we're in cinematic mode
        self.is_cinematic_mode: bool = False

        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the UI layout"""
        # Root container
        root = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.percent(100),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.END,
                align_items=AlignItems.CENTER,
                background_color=UIColor(0, 0, 0, 0),
            )
        )
        
        # Dialogue box with improved styling
        self.dialogue_box = Node(
            style=Style(
                width=Unit.percent(90),
                height=Unit.px(config.DIALOGUE_BOX_HEIGHT),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.START,
                align_items=AlignItems.START,
                padding=Spacing.all(config.DIALOGUE_PADDING),
                background_color=UIColor(*COLORS["bg_dialogue"]),
                border_radius=config.DIALOGUE_BORDER_RADIUS,
                margin=Spacing.all(config.DIALOGUE_MARGIN),

            )
        )

        # Speaker name with accent color
        self.speaker_name = Text(
            text="",
            size=config.SPEAKER_NAME_SIZE,
            color=UIColor(*COLORS["text_accent"]),
        )

        # Dialogue text with primary text color
        self.dialogue_text = Text(
            text="",
            size=config.DIALOGUE_TEXT_SIZE,
            color=UIColor(*COLORS["text_primary"]),
        )
        
        # Continue indicator - pulsing triangle/arrow
        self.continue_indicator = Node(
            style=Style(
                width=Unit.px(12),
                height=Unit.px(12),
                background_color=UIColor(*COLORS["accent_gold"]),
                border_radius=6,
                position=PositionType.ABSOLUTE,
                right=Unit.px(20),
                bottom=Unit.px(20),
            )
        )
        self.continue_indicator.style.visible = False
        
        # Assemble dialogue box
        self.dialogue_box.add_child(self.speaker_name)
        self.dialogue_box.add_child(Node(style=Style(height=Unit.px(8))))
        self.dialogue_box.add_child(self.dialogue_text)
        self.dialogue_box.add_child(self.continue_indicator)
        
        # Choice container - horizontal layout above dialogue box
        self.choice_container = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.auto(),
                flex_direction=FlexDirection.ROW,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.END,
                gap=12,
                padding=Spacing.all(16),
                background_color=UIColor(0, 0, 0, 0),  # Transparent
                visible=False,
                position=PositionType.ABSOLUTE,
                bottom=Unit.px(180),  # Position above dialogue box
            )
        )
        
        # Cinematic container (centered text, full screen, black background)
        self.cinematic_container = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.percent(100),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.CENTER,
                background_color=UIColor(0, 0, 0, 255),  # Full black
                visible=False,  # Hidden by default
            )
        )
        
        self.cinematic_text = Text(
            text="",
            size=32,  # Larger text for cinematic feel
            color=UIColor(255, 255, 255, 255),
        )
        
        self.cinematic_container.add_child(self.cinematic_text)
        
        root.add_child(self.cinematic_container)
        root.add_child(self.choice_container)
        root.add_child(self.dialogue_box)
        
        self.ui_manager.set_root(root)
    
    def load_script(self, script: str):
        """Load a dialogue script"""
        self.dialogue_system = DialogueSystem(config.GAME_WIDTH, config.GAME_HEIGHT)
        self.dialogue_system.load_script(script)
        
        # Setup callbacks
        self.dialogue_system.on_dialogue_start = self._on_dialogue_start
        self.dialogue_system.on_dialogue_end = self._on_dialogue_end
        self.dialogue_system.on_choice_presented = self._on_choice_presented
        self.dialogue_system.on_scene_change = self._on_scene_change
        self.dialogue_system.on_effect = self._on_effect

        self.dialogue_system.start()
    
    def _on_dialogue_start(self):
        pass
    
    def _on_dialogue_end(self):
        pass
    
    def _on_scene_change(self, scene_name: str):
        pass

    def _on_effect(self, effect_type: str, data: dict):
        """Handle visual effects from dialogue script"""
        if effect_type == 'bounce_start':
            target = data.get('target', '')
            self.effects.start_character_bounce(target)
        elif effect_type == 'bounce_stop':
            target = data.get('target', '')
            self.effects.stop_character_bounce(target)
        elif effect_type == 'shake':
            intensity = data.get('intensity', 5.0)
            duration = data.get('duration', 0.5)
            self.effects.start_shake(intensity, duration)
        elif effect_type == 'shake_stop':
            self.effects.shake.stop()
        elif effect_type == 'pulse_start':
            target = data.get('target', '')
            if target:
                self.effects.start_character_pulse(target)
        elif effect_type == 'pulse_stop':
            target = data.get('target', '')
            if target:
                self.effects.stop_character_pulse(target)
        elif effect_type == 'flash':
            duration = data.get('duration', 0.3)
            color_str = data.get('color', '#FFFFFF')
            # Parse hex color to RGB
            try:
                color_str = color_str.lstrip('#')
                if len(color_str) == 3:
                    color_str = ''.join([c * 2 for c in color_str])
                r = int(color_str[0:2], 16)
                g = int(color_str[2:4], 16)
                b = int(color_str[4:6], 16)
                self.effects.flash.start(color=(r, g, b, 255), duration=duration)
            except Exception:
                # Fallback to white flash if color parsing fails
                self.effects.flash.start(color=(255, 255, 255, 255), duration=duration)
        
        elif effect_type == 'cinematic_start':
            # Switch to cinematic mode (centered text, black background)
            self.is_cinematic_mode = True
            # Clear dialogue box text completely
            self.dialogue_text.text = ""
            self.speaker_name.text = ""
            self.speaker_name.style.visible = False
            # Clear cinematic text initially
            self.cinematic_text.text = ""
            self.cinematic_container.style.visible = True
            self.dialogue_box.style.visible = False
            self.choice_container.style.visible = False
        
        elif effect_type == 'cinematic_end':
            # Return to normal dialogue mode
            self.is_cinematic_mode = False
            # Clear cinematic text
            self.cinematic_text.text = ""
            self.cinematic_container.style.visible = False
            # Clear dialogue text to prevent bleeding
            self.dialogue_text.text = ""
            self.speaker_name.text = ""
            self.dialogue_box.style.visible = True

    def _on_choice_presented(self, choices):
        """Show choice buttons"""
        self.choice_container.children.clear()
        self.choice_buttons.clear()
        
        self.choice_container.style.visible = True
        self.dialogue_box.style.visible = False
        
        for i, choice in enumerate(choices):
            def make_handler(idx):
                return lambda: self._on_choice_selected(idx)
            
            # Create button with shortcut number
            shortcut_num = i + 1
            btn_text = f"[{shortcut_num}] {choice.text}"
            
            btn = Button(
                text=btn_text,
                on_click=make_handler(i),
                style=Style(
                    width=Unit.px(config.CHOICE_BUTTON_WIDTH),
                    height=Unit.px(config.CHOICE_BUTTON_HEIGHT),
                    padding=Spacing.all(12),
                    background_color=UIColor(*COLORS["bg_choice"]),
                    border_radius=config.CHOICE_BUTTON_BORDER_RADIUS,
                    # Add subtle border
                    border_width=1,
                    border_color=UIColor(100, 100, 130, 150),
                ),
            )
            self.choice_buttons.append(btn)
            self.choice_container.add_child(btn)
    
    def select_choice_by_index(self, choice_index: int):
        """Select a choice by index (for keyboard shortcuts)"""
        if not self.dialogue_system or not self.dialogue_system.state.is_waiting_for_choice:
            return
        
        # Check if index is valid
        if choice_index < 0 or choice_index >= len(self.dialogue_system.state.current_choices):
            return
        
        self._on_choice_selected(choice_index)

    def _on_choice_selected(self, choice_index: int):
        """Handle choice selection"""
        self.choice_container.style.visible = False
        self.dialogue_box.style.visible = True
        if self.dialogue_system:
            self.dialogue_system.select_choice(choice_index)
    
    def update(self, dt: float):
        """Update dialogue and UI"""
        # Update effects (bounce, shake, etc.)
        self.effects.update(dt)
        
        if self.dialogue_system:
            self.dialogue_system.update(dt)
            
            # Update UI text
            if self.dialogue_system.is_active():
                speaker = self.dialogue_system.get_current_speaker()
                text = self.dialogue_system.text_renderer.transformer.get_visible_text()
                
                if self.is_cinematic_mode:
                    # Cinematic mode: update centered text only
                    self.cinematic_text.text = text
                    # Ensure dialogue box text is cleared
                    if self.dialogue_text.text:
                        self.dialogue_text.text = ""
                        self.speaker_name.text = ""
                else:
                    # Normal dialogue mode
                    if speaker:
                        self.speaker_name.text = speaker
                        self.speaker_name.style.visible = True
                    else:
                        self.speaker_name.style.visible = False
                    
                    self.dialogue_text.text = text
                    # Ensure cinematic text is cleared
                    if self.cinematic_text.text:
                        self.cinematic_text.text = ""
                    
                    # Show continue indicator
                    self.continue_indicator.style.visible = (
                        self.dialogue_system.is_waiting() and 
                        not self.dialogue_system.state.is_waiting_for_choice
                    )
        
        # Update UI
        wheel_scroll = self.game.input.get_mouse_wheel_delta()
        self.ui_manager.update(dt, wheel_scroll=wheel_scroll)
    
    def on_input(self):
        """Handle input"""
        if self.dialogue_system and self.dialogue_system.is_active():
            self.dialogue_system.on_input()
    
    def render_ui(self):
        """Render the UI"""
        self.ui_manager.render()

    def show_cinematic_text(self, text: str):
        """
        Show centered cinematic text on black background.
        Hides the normal dialogue box.
        """
        self.cinematic_text.text = text
        self.cinematic_container.style.visible = True
        self.dialogue_box.style.visible = False
        self.choice_container.style.visible = False

    def hide_cinematic_text(self):
        """
        Hide cinematic text and show normal dialogue box.
        """
        self.cinematic_container.style.visible = False
        self.dialogue_box.style.visible = True
