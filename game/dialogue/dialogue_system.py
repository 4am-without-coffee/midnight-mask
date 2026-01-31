"""
Dialogue System - Main system class
Integrates all dialogue subsystems.
"""

from typing import Optional, List, Callable, Any, Dict
from dataclasses import dataclass, field

from game.dialogue.core.models import ParsedNode, DialogueLine, ChoiceOption
from game.dialogue.parsers import parse_dialogue_script
from game.dialogue.transitions import TransitionManager, Transition, TransitionType
from game.dialogue.scene_manager import SceneManager
from game.dialogue.text_effects import DialogueTextRenderer


@dataclass
class DialogueState:
    """Current state of the dialogue system"""
    is_active: bool = False
    is_waiting_for_choice: bool = False
    is_waiting_for_input: bool = False
    current_node_index: int = 0
    nodes: List[ParsedNode] = field(default_factory=list)
    current_speaker: Optional[str] = None
    current_text: str = ""
    current_choices: List[ChoiceOption] = field(default_factory=list)
    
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
            x=50, 
            y=height - 200, 
            width=width - 100, 
            height=150
        )
        
        # State
        self.state = DialogueState()
        
        # Callbacks
        self.on_dialogue_start: Optional[Callable[[], None]] = None
        self.on_dialogue_end: Optional[Callable[[], None]] = None
        self.on_choice_presented: Optional[Callable[[List[ChoiceOption]], None]] = None
        self.on_scene_change: Optional[Callable[[str], None]] = None
        self.on_effect: Optional[Callable[[str, Dict], None]] = None  # (effect_type, data)
        
        # Configuration
        self.auto_advance = False
        self.auto_advance_delay = 2.0
        self.auto_advance_timer = 0.0
    
    def load_script(self, script: str):
        """Loads and parses a dialogue script"""
        self.state.nodes = parse_dialogue_script(script)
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
            if self.text_renderer.is_complete():
                self.auto_advance_timer += dt
                if self.auto_advance_timer >= self.auto_advance_delay:
                    self.advance()
                    self.auto_advance_timer = 0.0
    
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
                if action.type == 'jump':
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
        if node.type == 'dialogue':
            self._handle_dialogue(node.data)
        
        elif node.type == 'scene_change':
            self._handle_scene_change(node.data)
        
        elif node.type == 'background':
            self._handle_background(node.data)
        
        elif node.type == 'character':
            self._handle_character_command(node.data)
        
        elif node.type == 'transition':
            self._handle_transition(node.data)
        
        elif node.type == 'wait':
            self._handle_wait(node.data)
        
        elif node.type == 'choice':
            self._handle_choice(node.data)
        
        elif node.type == 'text_effect':
            self._handle_text_effect(node.data)
        
        elif node.type == 'effect':
            self._handle_visual_effect(node.data)
        
        elif node.type == 'cinematic':
            self._handle_cinematic(node.data)
        
        elif node.type == 'audio':
            self._handle_audio(node.data)
        
        elif node.type == 'variable':
            self._handle_variable(node.data)
        
        elif node.type == 'condition':
            self._handle_condition(node.data)
        
        elif node.type == 'jump':
            self._handle_jump(node.data)
        
        elif node.type == 'label':
            # Labels are markers, just advance
            self.advance()
    
    def _handle_dialogue(self, data: DialogueLine):
        """Handles a dialogue node"""
        self.state.current_speaker = data.character
        self.state.current_text = data.text
        
        # Configure text in the renderer
        self.text_renderer.set_text(
            text=data.text,
            speaker=data.character,
            typewriter=True,
            speed=0.03
        )
        
        # Save to history
        self.state.dialogue_history.append({
            'speaker': data.character,
            'text': data.text,
            'is_narration': data.is_narration,
            'is_thought': data.is_thought,
        })
        
        # If it's a thought, apply special style
        if data.is_thought:
            # We could apply a different color or effect
            pass
    
    def _handle_scene_change(self, data: Dict):
        """Handles scene change"""
        scene_name = data['scene_name']
        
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
            self.scene_manager.current_scene.set_background(data['image'])
        self.advance()
    
    def _handle_character_command(self, data: Dict):
        """Handles character commands"""
        action = data['action']
        name = data['name']
        
        if action == 'enter':
            position = data.get('position', 'center')
            # Use generic sprite or search configuration
            sprite = f"characters/{name}.png"
            self.scene_manager.enter_character(name, sprite, position)
        
        elif action == 'exit':
            self.scene_manager.exit_character(name)
        
        elif action == 'move':
            position = data.get('position', 'center')
            self.scene_manager.move_character(name, position)

        elif action == 'flip_h':
            self.scene_manager.flip_character_h(name)

        elif action == 'flip_w':
            self.scene_manager.flip_character_w(name)

        self.advance()
    
    def _handle_transition(self, data: Dict):
        """Handles transitions"""
        trans_type = data['type']
        duration = data['duration']
        color = data.get('color', '#000000')
        
        # Convert hex color to tuple
        if isinstance(color, str) and color.startswith('#'):
            hex_color = color.lstrip('#')
            color_tuple = (
                int(hex_color[0:2], 16),
                int(hex_color[2:4], 16),
                int(hex_color[4:6], 16),
                255
            )
        else:
            color_tuple = (0, 0, 0, 255)
        
        # Create transition
        transition = Transition.from_string(trans_type, duration, color if isinstance(color, str) else None)
        transition.color = color_tuple
        
        # Configure callback to advance when finished
        def on_complete():
            self.advance()
        
        transition.on_complete = on_complete
        self.transition_manager.add_transition(transition)
    
    def _handle_wait(self, data: Dict):
        """Handles waits - simple wait without visual effects"""
        duration = data['duration']
        
        # Create wait transition (no visual effect, just waits)
        transition = Transition(TransitionType.WAIT, duration)
        
        def on_complete():
            self.advance()
        
        transition.on_complete = on_complete
        self.transition_manager.add_transition(transition)
    
    def _handle_choice(self, options: List[ChoiceOption]):
        """Handles choices"""
        self.state.is_waiting_for_choice = True
        self.state.current_choices = options
        
        if self.on_choice_presented:
            self.on_choice_presented(options)
    
    def _handle_text_effect(self, data: Dict):
        """Handles text effects that appear as separate commands (not inline)"""
        effect_type = data['type']
        
        if effect_type == 'speed':
            # Change typewriter speed
            speed = data.get('value', 0.05)
            self.text_renderer.transformer.typewriter_speed = speed
        
        elif effect_type == 'color':
            # Change text color
            pass  # Implement as needed
        
        elif effect_type == 'style':
            # Apply style to text
            pass  # Implement as needed
        
        elif effect_type == 'clear':
            # Clear effects
            pass
        
        # Note: [pause] inside dialogue text is handled inline by TextTransformer
        
        self.advance()
    
    def _handle_visual_effect(self, data: Dict):
        """Handles visual effects (shake, bounce, flash, etc.)"""
        action = data.get('action')
        
        # Trigger the effect callback if set
        if self.on_effect:
            self.on_effect(action, data)
        
        # Handle character-specific effects
        if action == 'bounce_start':
            target = data.get('target')
            # TODO: Start bounce effect for character
            pass
        
        elif action == 'bounce_stop':
            target = data.get('target')
            # TODO: Stop bounce effect for character
            pass
        
        elif action == 'pulse_start':
            target = data.get('target')
            # TODO: Start pulse effect
            pass
        
        elif action == 'pulse_stop':
            target = data.get('target')
            # TODO: Stop pulse effect
            pass
        
        elif action == 'shake':
            intensity = data.get('intensity', 5.0)
            duration = data.get('duration', 0.5)
            # TODO: Start camera shake
            pass
        
        elif action == 'shake_stop':
            # TODO: Stop camera shake
            pass
        
        elif action == 'flash':
            duration = data.get('duration', 0.3)
            color = data.get('color', '#FFFFFF')
            # TODO: Start screen flash
            pass
        
        self.advance()

    def _handle_cinematic(self, data: Dict):
        """Handles cinematic text mode (centered, full screen)"""
        action = data.get('action')
        
        if self.on_effect:
            self.on_effect(f'cinematic_{action}', data)
        
        self.advance()

    def _handle_audio(self, data: Dict):
        """Handles audio commands"""
        audio_type = data['type']
        
        if audio_type == 'music':
            file = data['file']
            loop = data.get('loop', False)
            # TODO: Play music
            pass
        
        elif audio_type == 'stop_music':
            # TODO: Stop music
            pass
        
        elif audio_type == 'sfx':
            file = data['file']
            # TODO: Play sound effect
            pass
        
        self.advance()
    
    def _handle_variable(self, data: Dict):
        """Handles variables"""
        action = data['action']
        
        if action == 'set':
            name = data['name']
            value = data['value']
            
            # Try to convert to number
            try:
                value = int(value)
            except ValueError:
                try:
                    value = float(value)
                except ValueError:
                    pass  # Keep as string
            
            self.state.variables[name] = value
        
        self.advance()
    
    def _handle_condition(self, data: Dict):
        """Handles if/else conditions"""
        # TODO: Implement condition evaluation
        self.advance()
    
    def _handle_jump(self, data: Dict):
        """Handles jumps to labels"""
        target_index = data.get('target_index', 0)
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
