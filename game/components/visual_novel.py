"""
Visual Novel Components
ECS Components for the visual novel.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

from arepy.ecs.components import Component


@dataclass
class VNCamera(Component):
    """Camera component for visual novel"""
    zoom: float = 1.0
    target_x: float = 0.5
    target_y: float = 0.5


@dataclass
class VNCharacter(Component):
    """Character component for visual novel"""
    name: str = ""
    sprite_id: str = ""
    emotion: str = "neutral"
    position_x: float = 0.5
    position_y: float = 0.5
    scale: float = 1.0
    opacity: float = 1.0
    flip_h: bool = False
    flip_w: bool = False
    is_visible: bool = True


@dataclass
class VNBackground(Component):
    """Background component"""
    bg_id: str = ""


@dataclass
class VNEffects(Component):
    """Visual effects component"""
    # Camera shake
    shake_intensity: float = 0.0
    shake_duration: float = 0.0
    shake_elapsed: float = 0.0
    shake_active: bool = False
    
    # Character bounce (stored as JSON-like dict)
    bouncing_characters: Dict[str, bool] = field(default_factory=dict)
    
    # Flash effect
    flash_active: bool = False
    flash_duration: float = 0.0
    flash_elapsed: float = 0.0
    flash_color: str = "#FFFFFF"


@dataclass
class VNDialogue(Component):
    """Dialogue state component"""
    is_active: bool = False
    is_waiting_for_choice: bool = False
    current_speaker: Optional[str] = None
    current_text: str = ""
    current_choices: List[Any] = field(default_factory=list)
    bridge: Any = None  # DialogueECSBridge instance


@dataclass
class VNTransition(Component):
    """Transition effect component"""
    transition_type: str = "fade"
    duration: float = 1.0
    color: str = "#000000"
    is_active: bool = False
    progress: float = 0.0
