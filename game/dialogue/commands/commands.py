"""
Command Pattern Implementation for Dialogue System
Each command represents an action that can be executed.
Follows Command Pattern and Open/Closed Principle (OCP).
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from dataclasses import dataclass


class DialogueCommand(ABC):
    """Abstract base class for all dialogue commands"""
    
    @abstractmethod
    def execute(self, context: 'DialogueContext') -> bool:
        """
        Execute the command.
        
        Args:
            context: The dialogue execution context
            
        Returns:
            True if command completed, False if still executing (e.g., animations)
        """
        pass
    
    @abstractmethod
    def is_blocking(self) -> bool:
        """Returns True if this command blocks execution until complete"""
        pass


@dataclass
class DialogueContext:
    """Context passed to commands during execution"""
    scene_manager: Any
    transition_manager: Any
    text_renderer: Any
    audio_manager: Any
    variables: Dict[str, Any]
    current_speaker: Optional[str] = None
    
    def set_variable(self, name: str, value: Any):
        self.variables[name] = value
    
    def get_variable(self, name: str, default: Any = None) -> Any:
        return self.variables.get(name, default)


class DialogueLineCommand(DialogueCommand):
    """Command to display a dialogue line"""
    
    def __init__(self, character: Optional[str], text: str, 
                 emotion: Optional[str] = None, is_narration: bool = False,
                 is_thought: bool = False):
        self.character = character
        self.text = text
        self.emotion = emotion
        self.is_narration = is_narration
        self.is_thought = is_thought
        self.started = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.started:
            context.current_speaker = self.character
            context.text_renderer.set_text(
                text=self.text,
                speaker=self.character,
                typewriter=True,
                speed=0.03
            )
            self.started = True
            return False  # Still executing (typewriter effect)
        
        # Check if text rendering is complete
        return context.text_renderer.is_complete()
    
    def is_blocking(self) -> bool:
        return True


class WaitCommand(DialogueCommand):
    """Command to wait for a duration"""
    
    def __init__(self, duration: float):
        self.duration = duration
        self.elapsed = 0.0
        self.started = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.started:
            self.started = True
            return False
        
        self.elapsed += context.text_renderer.transformer.time
        return self.elapsed >= self.duration
    
    def is_blocking(self) -> bool:
        return True


class SceneChangeCommand(DialogueCommand):
    """Command to change scene"""
    
    def __init__(self, scene_name: str):
        self.scene_name = scene_name
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            context.scene_manager.change_scene(self.scene_name)
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class CharacterEnterCommand(DialogueCommand):
    """Command to make a character enter the scene"""
    
    def __init__(self, name: str, position: str = "center"):
        self.name = name
        self.position = position
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            sprite = f"characters/{self.name}.png"
            context.scene_manager.enter_character(self.name, sprite, self.position)
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class CharacterExitCommand(DialogueCommand):
    """Command to make a character exit the scene"""
    
    def __init__(self, name: str):
        self.name = name
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            context.scene_manager.exit_character(self.name)
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class TransitionCommand(DialogueCommand):
    """Command to execute a transition effect"""
    
    def __init__(self, transition_type: str, duration: float, 
                 color: str = "#000000", direction: Optional[str] = None):
        self.transition_type = transition_type
        self.duration = duration
        self.color = color
        self.direction = direction
        self.started = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.started:
            from game.dialogue.transitions import Transition
            
            transition = Transition.from_string(
                self.transition_type, 
                self.duration, 
                self.color
            )
            context.transition_manager.add_transition(transition)
            self.started = True
            return False
        
        return not context.transition_manager.is_transitioning()
    
    def is_blocking(self) -> bool:
        return True


class ChoiceCommand(DialogueCommand):
    """Command to present choices to the player"""
    
    def __init__(self, options: list):
        self.options = options
        self.presented = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.presented:
            # Present choices - this would trigger UI
            self.presented = True
            return False
        
        # Check if choice was made
        # This would be handled by the dialogue system
        return True
    
    def is_blocking(self) -> bool:
        return True


class AudioCommand(DialogueCommand):
    """Command to play audio"""
    
    def __init__(self, audio_type: str, file: str, loop: bool = False):
        self.audio_type = audio_type
        self.file = file
        self.loop = loop
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            if self.audio_type == "music":
                # context.audio_manager.play_music(self.file, self.loop)
                pass
            elif self.audio_type == "sfx":
                # context.audio_manager.play_sound(self.file)
                pass
            elif self.audio_type == "stop_music":
                # context.audio_manager.stop_music()
                pass
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class VariableCommand(DialogueCommand):
    """Command to set a variable"""
    
    def __init__(self, name: str, value: Any):
        self.name = name
        self.value = value
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            # Try to convert to number
            try:
                self.value = int(self.value)
            except ValueError:
                try:
                    self.value = float(self.value)
                except ValueError:
                    pass
            
            context.set_variable(self.name, self.value)
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class JumpCommand(DialogueCommand):
    """Command to jump to a label"""
    
    def __init__(self, target_index: int):
        self.target_index = target_index
    
    def execute(self, context: DialogueContext) -> bool:
        # Jump is handled by the dialogue system
        return True
    
    def is_blocking(self) -> bool:
        return False
    
    def get_target_index(self) -> int:
        return self.target_index


class CommandFactory:
    """Factory for creating commands from parsed nodes"""
    
    @staticmethod
    def create_command(node_type: str, data: Any) -> DialogueCommand:
        """Create appropriate command from node data"""
        if node_type == 'dialogue':
            return DialogueLineCommand(
                character=data.character,
                text=data.text,
                emotion=data.emotion,
                is_narration=data.is_narration,
                is_thought=data.is_thought
            )
        elif node_type == 'wait':
            return WaitCommand(duration=data['duration'])
        elif node_type == 'scene_change':
            return SceneChangeCommand(scene_name=data['scene_name'])
        elif node_type == 'character':
            if data['action'] == 'enter':
                return CharacterEnterCommand(
                    name=data['name'],
                    position=data.get('position', 'center')
                )
            elif data['action'] == 'exit':
                return CharacterExitCommand(name=data['name'])
        elif node_type == 'transition':
            return TransitionCommand(
                transition_type=data['type'],
                duration=data['duration'],
                color=data.get('color', '#000000'),
                direction=data.get('direction')
            )
        elif node_type == 'choice':
            return ChoiceCommand(options=data)
        elif node_type == 'audio':
            return AudioCommand(
                audio_type=data['type'],
                file=data.get('file', ''),
                loop=data.get('loop', False)
            )
        elif node_type == 'variable':
            return VariableCommand(
                name=data['name'],
                value=data['value']
            )
        elif node_type == 'jump':
            return JumpCommand(target_index=data.get('target_index', 0))
        
        # Default: no-op command
        return NoOpCommand()


class NoOpCommand(DialogueCommand):
    """No-operation command"""
    
    def execute(self, context: DialogueContext) -> bool:
        return True
    
    def is_blocking(self) -> bool:
        return False


class AnimateCommand(DialogueCommand):
    """Command to configure and start sprite animation"""
    
    def __init__(self, name: str, frame_width: int, frame_height: int, 
                 total_frames: int, frame_duration: float = 0.1, loop: bool = True):
        self.name = name
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.total_frames = total_frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            char = context.scene_manager.get_character(self.name)
            if char:
                char.set_animation(
                    frame_width=self.frame_width,
                    frame_height=self.frame_height,
                    total_frames=self.total_frames,
                    frame_duration=self.frame_duration,
                    loop=self.loop
                )
                char.start_animation()
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False


class StopAnimateCommand(DialogueCommand):
    """Command to stop sprite animation"""
    
    def __init__(self, name: str):
        self.name = name
        self.executed = False
    
    def execute(self, context: DialogueContext) -> bool:
        if not self.executed:
            char = context.scene_manager.get_character(self.name)
            if char:
                char.stop_animation()
            self.executed = True
        return True
    
    def is_blocking(self) -> bool:
        return False
