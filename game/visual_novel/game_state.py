"""
Visual Novel Game State
Manages the complete visual novel state including UI and dialogue.
"""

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
from arepy import Color, TextureFilter

from game.dialogue import DialogueSystem
from game.visual_novel import config
from game.visual_novel.effects import EffectsManager
from game.visual_novel.config import COLORS
from game.audio_manager import get_audio_manager


class VisualNovelState:
    """Manages the complete visual novel state"""

    def __init__(self, game, camera_entity=None):
        self.game = game
        self.camera_entity = camera_entity
        self.ui_manager = UIManager.from_engine(game)

        # Load pixel font for dialogue
        load_font(
            "pixel",
            "assets/fonts/dogica/TTF/dogicapixel.ttf",
            base_size=16,
            set_as_default=True,
        )
        self.ui_manager.set_font_texture_filter(TextureFilter.NEAREST)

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

        # Choice timer tracking
        self._choice_timer_value: float | None = None
        self._choice_timer_elapsed: float = 0.0
        
        # Minigame result tracking (for delayed processing after world switch)
        self._pending_minigame_result: str | None = None  # 'success' or 'failure'
        self._pending_minigame_label: str | None = None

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

        # Dialogue box with improved styling - elegant dark panel
        self.dialogue_box = Node(
            style=Style(
                width=Unit.percent(80),
                height=Unit.px(80),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.START,
                align_items=AlignItems.START,
                padding=Spacing.symmetric(
                    vertical=16, horizontal=config.DIALOGUE_PADDING
                ),
                background_color=UIColor(*COLORS["bg_dialogue"]),
                border_radius=0,
                margin=Spacing.symmetric(vertical=0, horizontal=0),
                border_width=1,
                border_color=UIColor(*COLORS["border_dialogue"]),
                position=PositionType.ABSOLUTE,
                bottom=Unit.px(40),
                left=Unit.percent(10),
            )
        )

        # Speaker name with accent color
        self.speaker_name = Text(
            text="",
            size=config.SPEAKER_NAME_SIZE,
            color=UIColor(*COLORS["text_accent"]),
            font_name="pixel",
        )

        # Dialogue text with primary text color
        self.dialogue_text = Text(
            text="",
            size=config.DIALOGUE_TEXT_SIZE,
            color=UIColor(*COLORS["text_primary"]),
            font_name="pixel",
        )

        # Continue indicator - small blinking dot/arrow
        self.continue_indicator = Node(
            style=Style(
                width=Unit.px(8),
                height=Unit.px(8),
                background_color=UIColor(*COLORS["accent_gold"]),
                border_radius=0,
                position=PositionType.ABSOLUTE,
                right=Unit.px(16),
                bottom=Unit.px(16),
            )
        )
        self.continue_indicator.style.visible = False

        # Assemble dialogue box
        self.dialogue_box.add_child(self.speaker_name)
        self.dialogue_box.add_child(
            Node(style=Style(height=Unit.px(12)))
        )  # Increased spacing between speaker and text
        self.dialogue_box.add_child(self.dialogue_text)
        self.dialogue_box.add_child(self.continue_indicator)

        # Main choice container (vertical - holds timer + buttons row)
        self.choice_container = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.auto(),
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.CENTER,
                gap=8,
                padding=Spacing.symmetric(vertical=8, horizontal=8),
                background_color=UIColor(0, 0, 0, 0),  # Transparent
                visible=False,
                position=PositionType.ABSOLUTE,
                bottom=Unit.px(110),  # Position above dialogue box (40 + 60 + 10 margin)
            )
        )
        
        # Buttons container (horizontal row)
        self.choice_buttons_container = Node(
            style=Style(
                width=Unit.percent(100),
                height=Unit.auto(),
                flex_direction=FlexDirection.ROW,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.CENTER,
                gap=35,
            )
        )
        
        self.choice_container.add_child(self.choice_buttons_container)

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

        # Wrapper to constrain text width and enable proper centering
        self.cinematic_text_wrapper = Node(
            style=Style(
                width=Unit.percent(80),  # 80% of screen width
                flex_direction=FlexDirection.COLUMN,
                justify_content=JustifyContent.CENTER,
                align_items=AlignItems.CENTER,
            )
        )

        self.cinematic_text = Text(
            text="",
            size=16,  # Pixel font size for cinematic
            color=UIColor(255, 255, 255, 255),
            font_name="pixel",
        )

        self.cinematic_text_wrapper.add_child(self.cinematic_text)
        self.cinematic_container.add_child(self.cinematic_text_wrapper)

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
        self.dialogue_system.on_minigame = self._on_minigame_start

        self.dialogue_system.start()

    def _on_dialogue_start(self):
        pass

    def _on_dialogue_end(self):
        pass

    def _on_scene_change(self, scene_name: str):
        pass

    def _on_minigame_start(self, data: dict):
        """Handle minigame trigger from dialogue script"""
        minigame_name = data.get("name")
        difficulty_str = data.get("difficulty", "TENSE")
        success_label = data.get("success", "success")
        failure_label = data.get("failure", "failure")

        if minigame_name == "conversation" or minigame_name == "the_call":
            # Switch to minigame world
            self.game.set_current_world("conversation_minigame")

            from game.worlds.conversation_minigame.components import (
                CallDifficulty,
                CallPhase,
            )
            from game.worlds.conversation_minigame.systems import get_conv_state

            # Get conversation state from global singleton (matching the system implementation)
            state = get_conv_state()
            if state:
                # Map difficulty string to enum
                difficulty = getattr(
                    CallDifficulty, difficulty_str, CallDifficulty.TENSE
                )
                state.difficulty = difficulty
                state.phase = CallPhase.DIALING  # Reset to start
                state.honesty = 0.3
                state.composure_position = 0.5
                state.composure_velocity = 0.0
                state.tension_position = 0.5
                state.tension_timer = 0.0
                state.time_elapsed = 0.0

                # Define what happens when minigame finishes
                # Store result and label for processing in next update cycle
                # (can't access dialogue_system immediately after world switch)
                def on_finish(success: bool):
                    self._pending_minigame_result = 'success' if success else 'failure'
                    self._pending_minigame_label = success_label if success else failure_label
                    # Switch back to scene 1 - actual dialogue jump happens in update()
                    self.game.set_current_world("scene_1")
                    print(f"🎮 Minigame finished: {self._pending_minigame_result} -> {self._pending_minigame_label}")

                state.on_success = lambda t: on_finish(True)
                state.on_failure = lambda: on_finish(False)
                
                print(f"🎮 Started conversation minigame with difficulty: {difficulty_str}")

    def _on_effect(self, effect_type: str, data: dict):
        """Handle visual effects from dialogue script"""
        if effect_type == "bounce_start":
            target = data.get("target", "")
            duration = data.get("duration")  # None if not specified (infinite)
            self.effects.start_character_bounce(target, duration)
        elif effect_type == "bounce_stop":
            target = data.get("target", "")
            self.effects.stop_character_bounce(target)
        elif effect_type == "shake":
            intensity = data.get("intensity", 5.0)
            duration = data.get("duration", 0.5)
            self.effects.start_shake(intensity, duration)
        elif effect_type == "shake_stop":
            self.effects.shake.stop()
        elif effect_type == "pulse_start":
            target = data.get("target", "")
            duration = data.get("duration")  # None if not specified
            if target:
                self.effects.start_character_pulse(target, duration)
        elif effect_type == "pulse_stop":
            target = data.get("target", "")
            if target:
                self.effects.stop_character_pulse(target)
        elif effect_type == "flash":
            duration = data.get("duration", 0.3)
            color_str = data.get("color", "#FFFFFF")
            # Parse hex color to RGB
            try:
                color_str = color_str.lstrip("#")
                if len(color_str) == 3:
                    color_str = "".join([c * 2 for c in color_str])
                r = int(color_str[0:2], 16)
                g = int(color_str[2:4], 16)
                b = int(color_str[4:6], 16)
                self.effects.flash.start(color=(r, g, b, 255), duration=duration)
            except Exception:
                # Fallback to white flash if color parsing fails
                self.effects.flash.start(color=(255, 255, 255, 255), duration=duration)

        elif effect_type == "animate":
            # Configure sprite animation
            target = data.get("target", "")
            frame_width = data.get("frame_width", 32)
            frame_height = data.get("frame_height", 32)
            total_frames = data.get("total_frames", 1)
            frame_duration = data.get("frame_duration", 0.1)
            loop = data.get("loop", True)

            if target and self.dialogue_system:
                char = self.dialogue_system.scene_manager.get_character(target)
                if char:
                    char.set_animation(
                        frame_width, frame_height, total_frames, frame_duration, loop
                    )
                    char.start_animation()

        elif effect_type == "stop_animate":
            target = data.get("target", "")
            if target and self.dialogue_system:
                char = self.dialogue_system.scene_manager.get_character(target)
                if char:
                    char.stop_animation()

        elif effect_type == "bg_flip_h":
            # Toggle horizontal flip of background
            if (
                self.dialogue_system
                and self.dialogue_system.scene_manager.current_scene
            ):
                bg = self.dialogue_system.scene_manager.current_scene.background
                if bg:
                    bg.flip_h = not bg.flip_h

        elif effect_type == "bg_flip_w":
            # Toggle vertical flip of background
            if (
                self.dialogue_system
                and self.dialogue_system.scene_manager.current_scene
            ):
                bg = self.dialogue_system.scene_manager.current_scene.background
                if bg:
                    bg.flip_w = not bg.flip_w

        elif effect_type == "camera_move":
            # Move camera to position (x, y are 0.0 to 1.0)
            x = data.get("x", 0.5)
            y = data.get("y", 0.5)
            duration = data.get("duration", 1.0)
            if self.camera_entity:
                from arepy.bundle.components import Camera2D

                camera = self.camera_entity.get_component(Camera2D)
                # Convert normalized coordinates to pixel coordinates
                target_x = x * config.GAME_WIDTH
                target_y = y * config.GAME_HEIGHT
                # For now, instant update. TODO: smooth animation
                camera.target.x = target_x
                camera.target.y = target_y

        elif effect_type == "camera_zoom":
            # Zoom camera (1.0 = normal, 2.0 = 2x zoom)
            zoom = data.get("zoom", 1.0)
            duration = data.get("duration", 1.0)
            if self.camera_entity:
                from arepy.bundle.components import Camera2D

                camera = self.camera_entity.get_component(Camera2D)
                # For now, instant update. TODO: smooth animation
                camera.zoom = zoom

        elif effect_type == "camera_reset":
            # Reset camera to default
            duration = data.get("duration", 1.0)
            if self.camera_entity:
                from arepy.bundle.components import Camera2D

                camera = self.camera_entity.get_component(Camera2D)
                camera.target.x = config.GAME_WIDTH / 2
                camera.target.y = config.GAME_HEIGHT / 2
                camera.zoom = 1.0

        elif effect_type == "shader_load":
            # Load and activate a shader
            from game.shaders import get_shader_manager, ShaderType

            manager = get_shader_manager()

            shader_type_name = data.get("shader_type", "custom")
            name = data.get("name", "default")

            # Map string to ShaderType
            type_map = {
                "blur": ShaderType.BLUR,
                "grayscale": ShaderType.GRAYSCALE,
                "sepia": ShaderType.SEPIA,
                "vignette": ShaderType.VIGNETTE,
                "bloom": ShaderType.BLOOM,
                "custom": ShaderType.CUSTOM,
            }
            shader_type = type_map.get(shader_type_name.lower(), ShaderType.CUSTOM)

            # Load shader file based on type
            frag_file = f"{shader_type_name}.frag"

            # Define uniforms based on shader type
            uniforms = {
                "blur": ("resolution", "blurAmount"),
                "grayscale": (),
                "sepia": (),
                "vignette": ("resolution",),
                "bloom": ("resolution", "intensity"),
            }.get(shader_type_name.lower(), ())

            shader = manager.load_shader(shader_type, name, frag_file, uniforms)
            if shader:
                # Set default values
                if shader_type_name == "blur":
                    shader.set_vec2(
                        "resolution", (config.GAME_WIDTH, config.GAME_HEIGHT)
                    )
                    shader.set_float("blurAmount", 0.5)

                # Activate shader
                manager.activate_shader(shader_type, name)
                print(f"Loaded and activated shader: {name} ({shader_type_name})")

        elif effect_type == "shader_off":
            # Deactivate a shader
            from game.shaders import get_shader_manager, ShaderType

            manager = get_shader_manager()

            shader_type_name = data.get("shader_type", "custom")
            type_map = {
                "blur": ShaderType.BLUR,
                "grayscale": ShaderType.GRAYSCALE,
                "sepia": ShaderType.SEPIA,
                "vignette": ShaderType.VIGNETTE,
                "bloom": ShaderType.BLOOM,
                "custom": ShaderType.CUSTOM,
            }
            shader_type = type_map.get(shader_type_name.lower(), ShaderType.CUSTOM)

            manager.deactivate_shader(shader_type)
            print(f"Deactivated shader: {shader_type_name}")

        elif effect_type == "shader_set":
            # Set a shader uniform value
            from game.shaders import get_shader_manager, ShaderType

            manager = get_shader_manager()

            shader_type_name = data.get("shader_type", "custom")
            uniform_name = data.get("uniform", "")
            value_str = data.get("value", "")

            type_map = {
                "blur": ShaderType.BLUR,
                "grayscale": ShaderType.GRAYSCALE,
                "sepia": ShaderType.SEPIA,
                "vignette": ShaderType.VIGNETTE,
                "bloom": ShaderType.BLOOM,
                "custom": ShaderType.CUSTOM,
            }
            shader_type = type_map.get(shader_type_name.lower(), ShaderType.CUSTOM)

            shader = manager.get_active_shader(shader_type)
            if shader and uniform_name:
                try:
                    # Try to parse as float
                    value = float(value_str)
                    shader.set_float(uniform_name, value)
                    print(f"Set shader uniform: {uniform_name} = {value}")
                except ValueError:
                    # Try to parse as vec2 (comma-separated)
                    if "," in value_str:
                        parts = value_str.split(",")
                        values = [float(p.strip()) for p in parts]
                        if len(values) == 2:
                            shader.set_vec2(uniform_name, (values[0], values[1]))
                            print(
                                f"Set shader uniform: {uniform_name} = ({values[0]}, {values[1]})"
                            )

        elif effect_type == "cinematic_start":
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
            # Enable auto-advance for cinematic mode
            if self.dialogue_system:
                self.dialogue_system.auto_advance = True
                self.dialogue_system.auto_advance_delay = (
                    4.0  # 4 seconds to read each line
                )

        elif effect_type == "cinematic_end":
            # Return to normal dialogue mode
            self.is_cinematic_mode = False
            # Clear cinematic text
            self.cinematic_text.text = ""
            self.cinematic_container.style.visible = False
            # Clear dialogue text to prevent bleeding
            self.dialogue_text.text = ""
            self.speaker_name.text = ""
            self.dialogue_box.style.visible = True
            # Disable auto-advance for normal mode
            if self.dialogue_system:
                self.dialogue_system.auto_advance = False

    def _on_choice_presented(self, choices, timer=None):
        """Show choice buttons with optional timer"""
        # Clear containers
        self.choice_buttons_container.children.clear()
        self.choice_container.children.clear()
        self.choice_buttons.clear()

        # Store timer info
        self._choice_timer_value = timer
        self._choice_timer_elapsed = 0.0

        self.choice_container.style.visible = True
        self.dialogue_box.style.visible = False

        # Add timer display FIRST (will appear at top)
        if timer is not None:
            self._timer_text = Text(
                text=f"⏱️ {timer:.1f}s",
                size=10,
                color=UIColor(255, 200, 100, 255),  # Gold/yellow color
                font_name="pixel",
            )
            self.choice_container.add_child(self._timer_text)

            # Add timer progress bar
            self._timer_bar_container = Node(
                style=Style(
                    width=Unit.px(200),
                    height=Unit.px(4),
                    background_color=UIColor(50, 50, 50, 200),
                    border_radius=0,
                    margin=Spacing.symmetric(vertical=4, horizontal=0),
                )
            )

            self._timer_bar = Node(
                style=Style(
                    width=Unit.percent(100),
                    height=Unit.percent(100),
                    background_color=UIColor(255, 100, 100, 255),  # Red color
                    border_radius=0,
                )
            )

            self._timer_bar_container.add_child(self._timer_bar)
            self.choice_container.add_child(self._timer_bar_container)

        # Add buttons container AFTER timer (will appear below)
        self.choice_container.add_child(self.choice_buttons_container)

        for i, choice in enumerate(choices):

            def make_handler(idx):
                return lambda: self._on_choice_selected(idx)

            # Create button with shortcut number
            shortcut_num = i + 1
            btn_text = f"[{shortcut_num}] {choice.text}"

            btn = Button(
                text=btn_text,
                on_click=make_handler(i),
                width=Unit.px(325),
                height=Unit.px(50),
                bg_color=UIColor(*COLORS["bg_choice"]),
                text_color=UIColor(*COLORS["text_primary"]),
                border_radius=0,
                font_size=10,
            )
            self.choice_buttons.append(btn)
            self.choice_buttons_container.add_child(btn)

    def select_choice_by_index(self, choice_index: int):
        """Select a choice by index (for keyboard shortcuts)"""
        if (
            not self.dialogue_system
            or not self.dialogue_system.state.is_waiting_for_choice
        ):
            return

        # Check if index is valid
        if choice_index < 0 or choice_index >= len(
            self.dialogue_system.state.current_choices
        ):
            return

        self._on_choice_selected(choice_index)

    def _on_choice_selected(self, choice_index: int):
        """Handle choice selection"""
        self.choice_container.style.visible = False
        self.dialogue_box.style.visible = True
        # Clear timer display
        self._choice_timer_value = None
        self._choice_timer_elapsed = 0.0
        if self.dialogue_system:
            self.dialogue_system.select_choice(choice_index)

    def update(self, dt: float):
        """Update dialogue and UI"""
        # Update effects (bounce, shake, etc.)
        self.effects.update(dt)

        # Update audio (fade in/out)
        audio_mgr = get_audio_manager()
        if audio_mgr:
            audio_mgr.update(dt)
        
        # Process pending minigame result (if we just returned from a minigame)
        if self._pending_minigame_label is not None and self.dialogue_system:
            print(f"🎮 Processing pending minigame result: {self._pending_minigame_result} -> {self._pending_minigame_label}")
            self.dialogue_system.jump_to_label(self._pending_minigame_label)
            self.dialogue_system.resume()
            # Clear pending result
            self._pending_minigame_result = None
            self._pending_minigame_label = None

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
                        self.dialogue_system.is_waiting()
                        and not self.dialogue_system.state.is_waiting_for_choice
                    )

            # Update choice timer display
            if (
                self._choice_timer_value is not None
                and self.dialogue_system.state.is_waiting_for_choice
            ):
                # Sync with dialogue system timer
                self._choice_timer_elapsed = (
                    self.dialogue_system.state.choice_timer_elapsed
                )
                remaining = max(
                    0, self._choice_timer_value - self._choice_timer_elapsed
                )

                # Update timer text
                if hasattr(self, "_timer_text"):
                    self._timer_text.text = f"⏱️ {remaining:.1f}s"

                # Update progress bar
                if hasattr(self, "_timer_bar"):
                    progress = max(0, (remaining / self._choice_timer_value) * 100)
                    self._timer_bar.style.width = Unit.percent(progress)
                    # Change color based on remaining time
                    if remaining < 1.0:
                        self._timer_bar.style.background_color = UIColor(
                            255, 50, 50, 255
                        )  # Red
                    elif remaining < 2.0:
                        self._timer_bar.style.background_color = UIColor(
                            255, 200, 50, 255
                        )  # Orange
                    else:
                        self._timer_bar.style.background_color = UIColor(
                            100, 255, 100, 255
                        )  # Green
            elif not self.dialogue_system.state.is_waiting_for_choice:
                # Reset timer when choice is done
                self._choice_timer_value = None
                self._choice_timer_elapsed = 0.0
                # Hide choice container if still visible
                if self.choice_container.style.visible:
                    self.choice_container.style.visible = False
                    self.dialogue_box.style.visible = True

        # Update UI
        wheel_scroll = self.game.input.get_mouse_wheel_delta()
        self.ui_manager.update(dt, wheel_scroll=wheel_scroll)

    def on_input(self):
        """Handle input"""
        if not self.dialogue_system or not self.dialogue_system.is_active():
            return

        # DEBUG: Skip cinematic mode with RIGHT CLICK
        if self.is_cinematic_mode:
            from arepy.engine.input import MouseButton

            if self.game.input.is_mouse_button_pressed(MouseButton.RIGHT):
                self._skip_cinematic()
                return

        self.dialogue_system.on_input()

    def _skip_cinematic(self):
        """Skip entire cinematic sequence (DEBUG MODE)"""
        print("DEBUG: Skipping cinematic...")
        # Advance through all nodes until we find [endcinematic] or dialogue starts
        while self.dialogue_system.is_active() and self.is_cinematic_mode:
            # Check if next node ends cinematic
            current_idx = self.dialogue_system.state.current_node_index
            nodes = self.dialogue_system.state.nodes

            if current_idx < len(nodes):
                node = nodes[current_idx]
                # Check if this is endcinematic
                if node.type == "cinematic" and node.data.get("action") == "end":
                    self.dialogue_system.advance()
                    break

            # Advance to next node
            self.dialogue_system.advance()

            # Safety check: if we're no longer in cinematic, stop
            if not self.is_cinematic_mode:
                break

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
