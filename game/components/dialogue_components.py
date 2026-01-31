"""
ECS Components for Dialogue System
These are pure data components used by the ECS architecture.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


@dataclass
class DialogueComponent:
    """Component that marks an entity as having dialogue"""
    current_node_index: int = 0
    is_active: bool = False
    is_waiting_for_input: bool = False
    is_waiting_for_choice: bool = False
    current_speaker: Optional[str] = None
    current_text: str = ""
    dialogue_history: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class DialogueLineComponent:
    """Component representing a single dialogue line"""
    character: Optional[str] = None
    text: str = ""
    emotion: Optional[str] = None
    is_narration: bool = False
    is_thought: bool = False


@dataclass
class ChoiceComponent:
    """Component representing available choices"""
    options: List[Any] = field(default_factory=list)
    selected_index: Optional[int] = None


@dataclass
class TextEffectComponent:
    """Component for text effects"""
    effects: List[Dict[str, Any]] = field(default_factory=list)
    current_speed: float = 0.05
    current_color: str = "#FFFFFF"


@dataclass
class SceneComponent:
    """Component for scene/background data"""
    scene_name: str = ""
    background_image: Optional[str] = None


@dataclass
class CharacterComponent:
    """Component for character data"""
    name: str = ""
    sprite: str = ""
    emotion: str = "neutral"
    position_x: float = 0.5
    position_y: float = 0.5
    opacity: float = 1.0
    scale: float = 1.0


@dataclass
class TransitionComponent:
    """Component for transition effects"""
    transition_type: str = "fade"
    duration: float = 1.0
    color: str = "#000000"
    is_active: bool = False
    progress: float = 0.0


@dataclass
class VariableStorageComponent:
    """Component for storing dialogue variables"""
    variables: Dict[str, Any] = field(default_factory=dict)
    
    def set(self, name: str, value: Any):
        self.variables[name] = value
    
    def get(self, name: str, default: Any = None) -> Any:
        return self.variables.get(name, default)
