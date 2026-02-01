"""
Visual Novel Components
ECS Components for the visual novel.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

from arepy.ecs.components import Component


@dataclass
class VNCamera(Component):
    """Camera component for visual novel with smooth animations"""
    # Current values
    zoom: float = 1.0
    target_x: float = 0.5
    target_y: float = 0.5
    
    # Target values for smooth interpolation
    target_zoom: float = 1.0
    target_pos_x: float = 0.5
    target_pos_y: float = 0.5
    
    # Animation settings
    animation_speed: float = 5.0  # Higher = faster
    is_animating: bool = False
    
    def set_target(self, x: float = None, y: float = None, zoom: float = None, duration: float = 1.0):
        """Set new target position/zoom with animation"""
        if x is not None:
            self.target_pos_x = x
        if y is not None:
            self.target_pos_y = y
        if zoom is not None:
            self.target_zoom = zoom
        
        # Calculate speed based on duration
        if duration > 0:
            self.animation_speed = 1.0 / duration
        else:
            self.animation_speed = 100.0  # Instant
        
        self.is_animating = True
    
    def reset(self, duration: float = 1.0):
        """Reset camera to default position"""
        self.set_target(x=0.5, y=0.5, zoom=1.0, duration=duration)
    
    def update(self, dt: float):
        """Update camera position with smooth interpolation"""
        if not self.is_animating:
            return
        
        speed = self.animation_speed * dt
        threshold = 0.001
        
        # Interpolate X
        diff_x = self.target_pos_x - self.target_x
        if abs(diff_x) < threshold:
            self.target_x = self.target_pos_x
        else:
            self.target_x += diff_x * speed
        
        # Interpolate Y
        diff_y = self.target_pos_y - self.target_y
        if abs(diff_y) < threshold:
            self.target_y = self.target_pos_y
        else:
            self.target_y += diff_y * speed
        
        # Interpolate Zoom
        diff_zoom = self.target_zoom - self.zoom
        if abs(diff_zoom) < threshold:
            self.zoom = self.target_zoom
        else:
            self.zoom += diff_zoom * speed
        
        # Check if animation is complete
        if (abs(self.target_pos_x - self.target_x) < threshold and
            abs(self.target_pos_y - self.target_y) < threshold and
            abs(self.target_zoom - self.zoom) < threshold):
            self.is_animating = False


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
