"""
Generic Animated Sprite System
Reusable animation and rendering for sprites.
"""

from dataclasses import dataclass
from typing import Optional, Callable

from arepy.ecs.components import Component


@dataclass
class AnimatedSprite(Component):
    """
    Generic animated sprite component.
    
    Usage:
        # Static sprite (1 frame)
        sprite = AnimatedSprite(sprite_id="player", frame_width=32, frame_height=32)
        
        # Animated sprite (multiple frames)
        sprite = AnimatedSprite(
            sprite_id="player_run",
            frame_width=80,
            frame_height=132,
            total_frames=5,
            frame_duration=0.15,
        )
    """
    # Sprite info
    sprite_id: str
    frame_width: int
    frame_height: int
    
    # Animation
    total_frames: int = 1
    frame_duration: float = 0.1
    
    # State (auto-managed)
    current_frame: int = 0
    frame_timer: float = 0.0
    is_playing: bool = True
    
    # Visual
    scale: float = 1.0
    flip_h: bool = False
    
    def update(self, dt: float):
        """Update animation frame"""
        if not self.is_playing or self.total_frames <= 1:
            return
        
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer = 0.0
            self.current_frame = (self.current_frame + 1) % self.total_frames
    
    def get_source_rect(self) -> tuple[int, int, int, int]:
        """Get source rectangle for current frame: (x, y, w, h)"""
        x = self.current_frame * self.frame_width
        y = 0
        w = self.frame_width
        h = self.frame_height
        
        if self.flip_h:
            w = -w
        
        return (x, y, w, -h)  # Negative h for arepy convention
    
    def get_render_size(self) -> tuple[int, int]:
        """Get scaled render size: (width, height)"""
        return (
            int(self.frame_width * self.scale),
            int(self.frame_height * self.scale)
        )
    
    def play(self):
        """Start/resume animation"""
        self.is_playing = True
    
    def pause(self):
        """Pause animation"""
        self.is_playing = False
    
    def reset(self):
        """Reset to first frame"""
        self.current_frame = 0
        self.frame_timer = 0.0
    
    def set_frame(self, frame: int):
        """Set specific frame"""
        self.current_frame = frame % self.total_frames
        self.frame_timer = 0.0


@dataclass
class SpritePosition(Component):
    """Position component for sprites"""
    x: float = 0.0
    y: float = 0.0
    
    # Optional offset from center
    offset_y: float = 0.0  # Positive = higher up on screen


@dataclass  
class SpriteInteractor(Component):
    """Makes a sprite clickable/interactive"""
    click_radius: float = 50.0
    on_click: Optional[Callable] = None


