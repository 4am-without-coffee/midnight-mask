"""
Highlight System - Simple visual feedback for interactive entities
No shaders needed, works with any scene
"""

from dataclasses import dataclass
from typing import Optional, Callable
from arepy.ecs.components import Component
from arepy import Color


@dataclass
class Highlightable(Component):
    """
    Makes an entity highlightable on hover.
    Works with AnimatedSprite and SpritePosition components.
    
    Usage:
        entity.with_component(Highlightable(
            normal_color=(255, 255, 255, 255),  # White (no tint)
            hover_color=(200, 255, 255, 255),   # Cyan tint when hovered
            hover_scale=1.1,                     # Slightly larger on hover
            on_hover_callback=None,              # Optional callback
        ))
    """
    # Colors (R, G, B, A)
    normal_color: tuple[int, int, int, int] = (255, 255, 255, 255)
    hover_color: tuple[int, int, int, int] = (200, 255, 255, 255)
    
    # Scale
    normal_scale: float = 1.0
    hover_scale: float = 1.1
    
    # Glow effect (draw multiple layers)
    glow_enabled: bool = True
    glow_layers: int = 3
    glow_alpha: int = 60
    glow_offset: float = 2.0  # Pixels
    
    # State (auto-managed)
    is_hovered: bool = False
    current_scale: float = 1.0
    
    def get_render_color(self) -> Color:
        """Get current render color based on hover state"""
        if self.is_hovered:
            return Color(*self.hover_color)
        return Color(*self.normal_color)
    
    def update(self, dt: float, target_hover: bool):
        """Update hover state with smooth transition"""
        # Smooth scale transition
        target_scale = self.hover_scale if target_hover else self.normal_scale
        self.current_scale += (target_scale - self.current_scale) * 10.0 * dt
        self.is_hovered = target_hover


@dataclass
class Clickable(Component):
    """
    Makes an entity clickable.
    Works with Highlightable for visual feedback.
    
    Usage:
        entity.with_component(Clickable(
            click_radius=50.0,
            on_click=lambda: print("Clicked!"),
        ))
    """
    click_radius: float = 50.0
    on_click: Optional[Callable] = None
    enabled: bool = True


class Player(Component):
    """Marker component for the player entity"""
    pass
