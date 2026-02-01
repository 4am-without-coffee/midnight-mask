"""
Dialogue System - Main system class
Integrates all dialogue subsystems.
"""

import random
from typing import Optional, List, Callable, Any, Dict
from dataclasses import dataclass, field

from game.dialogue.core.models import ParsedNode, DialogueLine, ChoiceOption
from game.dialogue.parsers import parse_dialogue_script
from game.dialogue.transitions import TransitionManager, Transition, TransitionType
from game.dialogue.scene_manager import SceneManager
from game.dialogue.text_effects import DialogueTextRenderer
from game.audio_manager import get_audio_manager


@dataclass
class DialogueState:
    """Current state of the dialogue system"""

    is_active: bool = False
    is_paused: bool = False  # True when paused for minigame
    is_waiting_for_choice: bool = False
    is_waiting_for_input: bool = False
    current_node_index: int = 0
    nodes: List[ParsedNode] = field(default_factory=list)
    labels: Dict[str, int] = field(default_factory=dict)  # Label name -> node index
    current_speaker: Optional[str] = None
    current_text: str = ""
    current_choices: List[ChoiceOption] = field(default_factory=list)

    # Choice timer fields (for timed decisions)
    choice_timer: Optional[float] = None  # Seconds until auto-select (None = no timer)
    choice_timer_elapsed: float = 0.0  # Time elapsed since choice started

    # Script variables
    variables: Dict[str, Any] = field(default_factory=dict)

    # History
    dialogue_history: List[Dict] = field(default_factory=list)


class DialogueSystem:
    """
    Main dialogue system that integrates parser, transitions,
    scenes and text effects.
    """

    def __init__(self, width: float = 1280, height: float = 720):
        self.width = width
        self.height = height

        # Subsystems
        self.scene_manager = SceneManager()
        self.transition_manager = TransitionManager()
        self.text_renderer = DialogueTextRenderer(
            x=50, y=height - 200, width=width - 100, height=150
        )

        # State
        self.state = DialogueState()

        # Callbacks
        self.on_dialogue_start: Optional[Callable[[], None]] = None
        self.on_dialogue_end: Optional[Callable[[], None]] = None
        self.on_choice_presented: Optional[Callable[[List[ChoiceOption]], None]] = None
        self.on_scene_change: Optional[Callable[[str], None]] = None
        self.on_effect: Optional[Callable[[str, Dict], None]] = (
            None  # (effect_type, data)
        )
        self.on_minigame: Optional[Callable[[Dict], None]] = None  # (data)

        # Configuration
        self.auto_advance = False
        self.auto_advance_delay = 2.0
        self.auto_advance_timer = 0.0

    def load_script(self, script: str):
        """Loads and parses a dialogue script"""
        nodes, labels = parse_dialogue_script(script)
        self.state.nodes = nodes
        self.state.labels = labels
        self.state.current_node_index = 0
        self.state.dialogue_history.clear()

    def start(self):
        """Starts the dialogue sequence"""
        self.state.is_active = True
        self.state.current_node_index = 0

        if self.on_dialogue_start:
            self.on_dialogue_start()

        self._process_next_node()

    def stop(self):
        """Stops the dialogue system"""
        self.state.is_active = False
        if self.on_dialogue_end:
            self.on_dialogue_end()

    def update(self, dt: float):
        """Updates the dialogue system"""
        if not self.state.is_active:
            return

        # Update subsystems
        self.transition_manager.update(dt)
        self.scene_manager.update(dt)
        self.text_renderer.update(dt)

        # If there is an active transition, wait
        if self.transition_manager.is_transitioning():
            return

        # Auto-advance if enabled
        if self.auto_advance and not self.state.is_waiting_for_choice:
            # Check if text finished typing (not waiting for user input)
            if not self.text_renderer.transformer.is_typing:
                self.auto_advance_timer += dt
                if self.auto_advance_timer >= self.auto_advance_delay:
                    self.advance()
                    self.auto_advance_timer = 0.0
                    # Reset waiting state so next text can start
                    self.text_renderer.is_waiting_for_input = False

        # Handle choice timer countdown
        if (
            self.state.is_waiting_for_choice
            and self.state.choice_timer is not None
            and self.state.choice_timer > 0
        ):
            self.state.choice_timer_elapsed += dt

            # Check if timer has expired
            if self.state.choice_timer_elapsed >= self.state.choice_timer:
                # Timer expired - randomly select an option
                if self.state.current_choices:
                    random_index = random.randint(
                        0, len(self.state.current_choices) - 1
                    )
                    print(
                        f"⏱️  Choice timer expired! Auto-selecting option {random_index + 1}"
                    )
                    self.select_choice(random_index)

    def on_input(self) -> bool:
        """
        Handles user input (click, space, etc).
        Returns True if the input was processed.
        """
        if not self.state.is_active:
            return False

        if self.state.is_waiting_for_choice:
            # Don't process normal input during choices
            return False

        if self.transition_manager.is_transitioning():
            # Don't process during transitions
            return False

        # Try to advance text or dialogue
        if self.text_renderer.on_input():
            if self.text_renderer.is_complete():
                self.advance()
            return True

        return False

    def select_choice(self, choice_index: int):
        """Selects a dialogue option"""
        if not self.state.is_waiting_for_choice:
            return

        if choice_index < 0 or choice_index >= len(self.state.current_choices):
            return

        choice = self.state.current_choices[choice_index]

        # Clear choice state first
        self.state.is_waiting_for_choice = False
        self.state.current_choices = []

        # Execute actions associated with the choice
        if choice.actions:
            for action in choice.actions:
                self._execute_node(action)
                # If the action was a jump, it already called _process_next_node
                # So we should not continue processing
                if action.type == "jump":
                    return

        # Continue with the next node (only if we didn't jump)
        self._process_next_node()

    def advance(self):
        """Advances to the next node in the script"""
        if self.state.is_waiting_for_choice:
            return

        self.state.current_node_index += 1
        self._process_next_node()

    def _process_next_node(self):
        """Processes the next node in the script"""
        if self.state.current_node_index >= len(self.state.nodes):
            # End of script
            self.stop()
            return

        node = self.state.nodes[self.state.current_node_index]
        self._execute_node(node)

    def _execute_node(self, node: ParsedNode):
        """Executes a parsed node"""
        if node.type == "dialogue":
            self._handle_dialogue(node.data)

        elif node.type == "scene_change":
            self._handle_scene_change(node.data)

        elif node.type == "background":
            self._handle_background(node.data)

        elif node.type == "character":
            self._handle_character_command(node.data)

        elif node.type == "transition":
            self._handle_transition(node.data)

        elif node.type == "wait":
            self._handle_wait(node.data)

        elif node.type == "choice":
            self._handle_choice(node.data)

        elif node.type == "text_effect":
            self._handle_text_effect(node.data)

        elif node.type == "effect":
            self._handle_visual_effect(node.data)

        elif node.type == "cinematic":
            self._handle_cinematic(node.data)

        elif node.type == "audio":
            self._handle_audio(node.data)

        elif node.type == "variable":
            self._handle_variable(node.data)

        elif node.type == "minigame":
            self._handle_minigame(node.data)

        elif node.type == "condition":
            self._handle_condition(node.data)

        elif node.type == "jump":
            self._handle_jump(node.data)

        elif node.type == "label":
            # Labels are markers, just advance
            self.advance()

    def _handle_dialogue(self, data: DialogueLine):
        """Handles a dialogue node"""
        self.state.current_speaker = data.character
        self.state.current_text = data.text

        # Configure text in the renderer
        self.text_renderer.set_text(
            text=data.text, speaker=data.character, typewriter=True, speed=0.03
        )

        # Save to history
        self.state.dialogue_history.append(
            {
                "speaker": data.character,
                "text": data.text,
                "is_narration": data.is_narration,
                "is_thought": data.is_thought,
            }
        )

        # If it's a thought, apply special style
        if data.is_thought:
            # We could apply a different color or effect
            pass

    def _handle_scene_change(self, data: Dict):
        """Handles scene change"""
        scene_name = data["scene_name"]

        # Create scene if it doesn't exist
        if scene_name not in self.scene_manager.scenes:
            self.scene_manager.create_scene(scene_name)

        # Change scene
        self.scene_manager.change_scene(scene_name)

        if self.on_scene_change:
            self.on_scene_change(scene_name)

        # Advance to the next node
        self.advance()

    def _handle_background(self, data: Dict):
        """Handles background change"""
        if self.scene_manager.current_scene:
            self.scene_manager.current_scene.set_background(data["image"])
        self.advance()

    def _handle_character_command(self, data: Dict):
        """Handles character commands"""
        action = data["action"]
        name = data["name"]

        if action == "enter":
            position = data.get("position", "center")
            # Use generic sprite or search configuration
            sprite = f"characters/{name}.png"
            self.scene_manager.enter_character(name, sprite, position)

        elif action == "exit":
            self.scene_manager.exit_character(name)

        elif action == "move":
            position = data.get("position", "center")
            self.scene_manager.move_character(name, position)

        elif action == "flip_h":
            self.scene_manager.flip_character_h(name)

        elif action == "flip_w":
            self.scene_manager.flip_character_w(name)

        self.advance()

    def _handle_transition(self, data: Dict):
        """Handles transitions"""
        trans_type = data["type"]
        duration = data["duration"]
        color = data.get("color", "#000000")

        # Convert hex color to tuple
        if isinstance(color, str) and color.startswith("#"):
            hex_color = color.lstrip("#")
            color_tuple = (
                int(hex_color[0:2], 16),
                int(hex_color[2:4], 16),
                int(hex_color[4:6], 16),
                255,
            )
        else:
            color_tuple = (0, 0, 0, 255)

        # Create transition
        transition = Transition.from_string(
            trans_type, duration, color if isinstance(color, str) else None
        )
        transition.color = color_tuple

        # Configure callback to advance when finished
        def on_complete():
            self.advance()

        transition.on_complete = on_complete
        self.transition_manager.add_transition(transition)

    def _handle_wait(self, data: Dict):
        """Handles waits - simple wait without visual effects"""
        duration = data["duration"]

        # Create wait transition (no visual effect, just waits)
        transition = Transition(TransitionType.WAIT, duration)

        def on_complete():
            self.advance()

        transition.on_complete = on_complete
        self.transition_manager.add_transition(transition)

    def _handle_choice(self, data):
        """Handles choices with optional timer"""
        # Handle both old format (list) and new format (dict with timer)
        if isinstance(data, dict):
            options = data.get("options", [])
            timer = data.get("timer")
        else:
            options = data
            timer = None

        self.state.is_waiting_for_choice = True
        self.state.current_choices = options
        self.state.choice_timer = timer  # Store timer
        self.state.choice_timer_elapsed = 0.0  # Reset elapsed time

        if self.on_choice_presented:
            self.on_choice_presented(options, timer)  # Pass timer to UI

    def _handle_text_effect(self, data: Dict):
        """Handles text effects that appear as separate commands (not inline)"""
        effect_type = data["type"]

        if effect_type == "speed":
            # Change typewriter speed
            speed = data.get("value", 0.05)
            self.text_renderer.transformer.typewriter_speed = speed

        elif effect_type == "color":
            # Change text color
            pass  # Implement as needed

        elif effect_type == "style":
            # Apply style to text
            pass  # Implement as needed

        elif effect_type == "clear":
            # Clear effects
            pass

        # Note: [pause] inside dialogue text is handled inline by TextTransformer

        self.advance()

    def _handle_visual_effect(self, data: Dict):
        """Handles visual effects (shake, bounce, flash, etc.)"""
        action = data.get("action")

        # Trigger the effect callback if set
        if self.on_effect:
            self.on_effect(action, data)

        # Handle character-specific effects
        if action == "bounce_start":
            target = data.get("target")
            # TODO: Start bounce effect for character
            pass

        elif action == "bounce_stop":
            target = data.get("target")
            # TODO: Stop bounce effect for character
            pass

        elif action == "pulse_start":
            target = data.get("target")
            # TODO: Start pulse effect
            pass

        elif action == "pulse_stop":
            target = data.get("target")
            # TODO: Stop pulse effect
            pass

        elif action == "shake":
            intensity = data.get("intensity", 5.0)
            duration = data.get("duration", 0.5)
            # TODO: Start camera shake
            pass

        elif action == "shake_stop":
            # TODO: Stop camera shake
            pass

        elif action == "flash":
            duration = data.get("duration", 0.3)
            color = data.get("color", "#FFFFFF")
            # TODO: Start screen flash
            pass

        elif action == "animate":
            # Sprite animation configuration
            target = data.get("target")
            if target and self.on_effect:
                self.on_effect("animate", data)

        elif action == "stop_animate":
            target = data.get("target")
            if target and self.on_effect:
                self.on_effect("stop_animate", data)

        elif action == "bg_flip_h":
            if self.on_effect:
                self.on_effect("bg_flip_h", data)

        elif action == "bg_flip_w":
            if self.on_effect:
                self.on_effect("bg_flip_w", data)

        elif action == "camera_move":
            if self.on_effect:
                self.on_effect("camera_move", data)

        elif action == "camera_zoom":
            if self.on_effect:
                self.on_effect("camera_zoom", data)

        elif action == "camera_reset":
            if self.on_effect:
                self.on_effect("camera_reset", data)

        elif action == "shader_load":
            if self.on_effect:
                self.on_effect("shader_load", data)

        elif action == "shader_off":
            if self.on_effect:
                self.on_effect("shader_off", data)

        elif action == "shader_set":
            if self.on_effect:
                self.on_effect("shader_set", data)

        self.advance()

    def _handle_cinematic(self, data: Dict):
        """Handles cinematic text mode (centered, full screen)"""
        action = data.get("action")

        if self.on_effect:
            self.on_effect(f"cinematic_{action}", data)

        self.advance()

    def _handle_audio(self, data: Dict):
        """Handles audio commands"""
        audio_type = data["type"]
        audio_mgr = get_audio_manager()

        if audio_mgr is None:
            self.advance()
            return

        if audio_type == "music":
            file = data["file"]
            loop = data.get("loop", False)
            # Play music with fade in
            audio_mgr.play_music(file, loop=loop, fade_in=True, fade_duration=2.0)

        elif audio_type == "stop_music":
            # Stop music with fade out
            audio_mgr.stop_music(fade_out=True, fade_duration=2.0)

        elif audio_type == "sfx":
            file = data["file"]
            # Remove extension if present (scripts use "sound.mp3", manifest uses "sound")
            sound_name = (
                file.replace(".mp3", "").replace(".wav", "").replace(".ogg", "")
            )
            # Play sound effect
            audio_mgr.play_sound(sound_name, volume=1.0)

        self.advance()

    def _handle_variable(self, data: Dict):
        """Handles variables"""
        action = data["action"]

        if action == "set":
            name = data["name"]
            value = data["value"]

            # Try to convert to number
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass  # Keep as string

            self.state.variables[name] = value

        elif action == "get":
            # Display variable value as narration
            name = data["name"]
            value = self.get_variable(name, "undefined")

            self.state.current_speaker = None
            self.state.current_text = str(value)

            # Configure text in the renderer
            self.text_renderer.set_text(
                text=str(value),
                speaker=None,
                typewriter=False,  # Don't typewrite for variable display
                speed=0,
            )

            return  # Don't advance, wait for user input

        self.advance()

    def _handle_minigame(self, data: Dict):
        """Triggers a minigame and pauses dialogue"""
        print(
            f"🎮 Triggering minigame: {data.get('name')} (Difficulty: {data.get('difficulty')})"
        )
        print(f"🎮 on_minigame callback is: {self.on_minigame}")
        if self.on_minigame:
            # Pause dialogue and signal engine to start minigame
            self.state.is_active = False
            self.state.is_paused = True  # Mark as paused, not ended
            print(f"🎮 About to call on_minigame callback...")
            try:
                self.on_minigame(data)
                print(f"🎮 on_minigame callback returned successfully")
            except Exception as e:
                print(f"❌ Error in minigame callback: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("⚠ Minigame triggered but no handler assigned. Skipping...")
            # If no minigame handler, just skip
            self._process_next_node()

    def _handle_condition(self, data: Dict):
        """Handles if/else conditions with expression evaluation"""
        condition_type = data.get("type")

        if condition_type == "if":
            condition_str = data.get("condition", "") or ""
            result = self._evaluate_condition(condition_str)

            if result:
                # Condition is true, continue to next node
                self.advance()
            else:
                # Condition is false, skip to else or endif
                self._skip_to_else_or_endif()

        elif condition_type == "else":
            # We got here because the if was true, so skip to endif
            self._skip_to_endif()

        elif condition_type == "endif":
            # End of conditional block, just continue
            self.advance()

    def _evaluate_condition(self, condition: str) -> bool:
        """
        Evaluates a condition expression.

        Supports:
        - Simple variable check: [if has_key]
        - Equality: [if outcome == airport]
        - Inequality: [if outcome != airport]
        - Comparisons: [if score > 100], [if health < 10]
        - Boolean literals: true, false

        Args:
            condition: The condition string (e.g., "outcome == airport")

        Returns:
            True if condition is met, False otherwise
        """
        condition = condition.strip()

        if not condition:
            return True

        # Try to parse as comparison expression
        # Pattern: variable operator value
        operators = {
            "==": lambda a, b: str(a).lower() == str(b).lower(),
            "!=": lambda a, b: str(a).lower() != str(b).lower(),
            "<=": lambda a, b: float(a) <= float(b),
            ">=": lambda a, b: float(a) >= float(b),
            "<": lambda a, b: float(a) < float(b),
            ">": lambda a, b: float(a) > float(b),
        }

        # Check for two-character operators first (<=, >=, ==, !=)
        for op in ["==", "!=", "<=", ">="]:
            if op in condition:
                parts = condition.split(op, 1)
                if len(parts) == 2:
                    left = parts[0].strip()
                    right = parts[1].strip()

                    # Get variable value or use as literal
                    left_val = self.get_variable(left, left)
                    right_val = self.get_variable(right, right)

                    try:
                        return operators[op](left_val, right_val)
                    except (ValueError, TypeError):
                        return False

        # Check for single-character operators (<, >)
        for op in ["<", ">"]:
            if op in condition:
                parts = condition.split(op, 1)
                if len(parts) == 2:
                    left = parts[0].strip()
                    right = parts[1].strip()

                    left_val = self.get_variable(left, left)
                    right_val = self.get_variable(right, right)

                    try:
                        return operators[op](left_val, right_val)
                    except (ValueError, TypeError):
                        return False

        # Simple variable existence/truthiness check
        # [if has_key] -> checks if has_key exists and is truthy
        var_value = self.get_variable(condition, None)

        if var_value is None:
            return False

        if isinstance(var_value, bool):
            return var_value

        if isinstance(var_value, str):
            return var_value.lower() in ["true", "yes", "1", "on"]

        if isinstance(var_value, (int, float)):
            return var_value != 0

        return bool(var_value)

    def _skip_to_else_or_endif(self):
        """Skips nodes until finding else or endif at the same nesting level"""
        depth = 1
        while self.state.current_node_index < len(self.state.nodes) - 1:
            self.state.current_node_index += 1
            node = self.state.nodes[self.state.current_node_index]

            if node.type == "condition":
                if node.data.get("type") == "if":
                    depth += 1
                elif node.data.get("type") == "endif":
                    depth -= 1
                    if depth == 0:
                        # Found matching endif, stop here (will process it next)
                        break
                elif node.data.get("type") == "else" and depth == 1:
                    # Found else at our level, continue from here
                    break

        self._process_next_node()

    def _skip_to_endif(self):
        """Skips nodes until finding matching endif"""
        depth = 1
        while self.state.current_node_index < len(self.state.nodes) - 1:
            self.state.current_node_index += 1
            node = self.state.nodes[self.state.current_node_index]

            if node.type == "condition":
                if node.data.get("type") == "if":
                    depth += 1
                elif node.data.get("type") == "endif":
                    depth -= 1
                    if depth == 0:
                        break

        self._process_next_node()

    def _handle_jump(self, data: Dict):
        """Handles jumps to labels"""
        target_index = data.get("target_index", 0)
        self.state.current_node_index = target_index
        self._process_next_node()

    # Utility methods

    def is_active(self) -> bool:
        """Returns True if the system is active"""
        return self.state.is_active

    def is_waiting(self) -> bool:
        """Returns True if waiting for user input"""
        return self.state.is_waiting_for_input or self.state.is_waiting_for_choice

    def get_current_speaker(self) -> Optional[str]:
        """Gets the character who is speaking"""
        return self.state.current_speaker

    def get_current_text(self) -> str:
        """Gets the current text"""
        return self.state.current_text

    def get_current_choices(self) -> List[ChoiceOption]:
        """Gets the current choice options"""
        return self.state.current_choices

    def get_history(self) -> List[Dict]:
        """Gets the dialogue history"""
        return self.state.dialogue_history

    def set_variable(self, name: str, value: Any):
        """Sets a script variable"""
        self.state.variables[name] = value

    def get_variable(self, name: str, default: Any = None) -> Any:
        """Gets a script variable"""
        return self.state.variables.get(name, default)

    def jump_to_label(self, label_name: str):
        """Jumps to a specific label in the script"""
        if label_name in self.state.labels:
            self.state.current_node_index = self.state.labels[label_name]
            print(
                f"Jumping to label: {label_name} (index {self.state.current_node_index})"
            )
        else:
            print(f"Label not found: {label_name}")

    def resume(self):
        """Resumes dialogue processing after minigame"""
        self.state.is_active = True
        self.state.is_paused = False
        self._process_next_node()
