"""
Sprite Animation Component
Handles animated sprites from spritesheets.
"""

from dataclasses import dataclass
from typing import Optional

from arepy.ecs.components import Component


@dataclass
class SpriteAnimation(Component):
    """
    Animation component for spritesheet-based animations.
    
    The spritesheet is organized as a grid where frames are arranged
    horizontally. For example, a 96x32 spritesheet with 32x32 frames
    would have 3 frames in a single row.
    
    Example:
        texture_id: "alice_walk"
        frame_width: 32
        frame_height: 32
        total_frames: 3
        frame_duration: 0.1  # 10 FPS
        current_frame: 0 (auto-managed)
        timer: 0.0 (auto-managed)
        is_playing: True
        loop: True
    """
    texture_id: str              # ID of the texture in asset store
    frame_width: int             # Width of a single frame in pixels
    frame_height: int            # Height of a single frame in pixels
    total_frames: int            # Total number of frames in the animation
    frame_duration: float = 0.1  # Seconds per frame (default 10 FPS)
    
    # Runtime state (auto-managed by animation system)
    current_frame: int = 0       # Current frame index (0-based)
    timer: float = 0.0           # Time accumulator for frame switching
    is_playing: bool = True      # Whether animation is playing
    loop: bool = True            # Whether to loop the animation
    
    def get_source_rect(self) -> tuple[int, int, int, int]:
        """
        Calculate the source rectangle for the current frame.
        Returns (x, y, width, height) for the current frame.
        """
        # Assuming horizontal layout: frames are side by side
        x = self.current_frame * self.frame_width
        y = 0  # For now, single row. Can extend to multiple rows later
        return (x, y, self.frame_width, self.frame_height)
    
    def play(self):
        """Start or resume animation"""
        self.is_playing = True
    
    def pause(self):
        """Pause animation"""
        self.is_playing = False
    
    def stop(self):
        """Stop animation and reset to first frame"""
        self.is_playing = False
        self.current_frame = 0
        self.timer = 0.0
    
    def reset(self):
        """Reset animation to first frame"""
        self.current_frame = 0
        self.timer = 0.0
