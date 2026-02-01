"""
Tiled Background Component
For repeating backgrounds N times horizontally.
"""

from dataclasses import dataclass

from arepy.ecs.components import Component


@dataclass
class TiledBackground(Component):
    """
    Background that repeats N times horizontally.
    
    Usage:
        # Background that repeats 3 times
        TiledBackground(image_id="train", repeat_count=3)
        
        # Single background (no repeat)
        TiledBackground(image_id="train", repeat_count=1)
    """
    image_id: str
    repeat_count: int = 1
    
    # Optional: parallax factor (0.0 = static, 1.0 = moves with camera)
    parallax: float = 0.0
    
    def get_total_width(self, tile_width: int) -> int:
        """Calculate total width of all tiles"""
        return tile_width * self.repeat_count
