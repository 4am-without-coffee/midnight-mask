"""
Shadow Component and System
Draws a flattened, inverted duplicate of the sprite as a projected shadow
"""

from dataclasses import dataclass
from typing import Optional
from arepy.ecs.components import Component
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.components.sprite_animation import SpritePosition


@dataclass
class Shadow(Component):
    """
    Shadow component that renders an inverted, projected sprite shadow.
    Like sunlight casting a shadow on the ground.

    Usage:
        entity.with_component(Shadow(
            scale_x=1.0,        # Horizontal scale
            scale_y=0.4,        # Vertical scale (flattened)
            alpha=60,           # Shadow transparency (0-255)
            offset_x=15,        # Horizontal offset (light direction)
            offset_y=0,         # Vertical offset from feet
        ))
    """

    scale_x: float = 1.0
    scale_y: float = 0.4  # Flatten vertically
    alpha: int = 60
    offset_x: int = 20  # Horizontal offset (simulates sun angle)
    offset_y: int = 0


def draw_shadow(
    renderer: Renderer2D,
    entity,
    camera_offset_x: float = 0.0,
    asset_store: Optional[AssetStore] = None,
) -> None:
    """
    Draw shadow by rendering the sprite inverted and projected.
    The shadow appears as if cast by sunlight from an angle.
    """
    from game.components.sprite_animation import AnimatedSprite
    from game.components.highlight import Highlightable

    shadow = entity.get_component(Shadow) if entity.has_component(Shadow) else None
    pos = (
        entity.get_component(SpritePosition)
        if entity.has_component(SpritePosition)
        else None
    )
    sprite = (
        entity.get_component(AnimatedSprite)
        if entity.has_component(AnimatedSprite)
        else None
    )
    highlight = (
        entity.get_component(Highlightable)
        if entity.has_component(Highlightable)
        else None
    )

    if not shadow or not pos or not sprite or not asset_store:
        return

    # Get texture
    try:
        tex = asset_store.get_texture(f"sprite::{sprite.sprite_id}")
    except:
        return  # No texture, no shadow

    # Get source rect from sprite
    src_x, src_y, src_w, src_h = sprite.get_source_rect()

    # The sprite uses -h (negative height) to flip vertically
    # For the shadow we want it the OTHER way - like a reflection on the ground
    # So we use positive height (removes the flip, making shadow "upside down" relative to character)
    shadow_src_h = -src_h  # Invert height for shadow

    # Get scales
    highlight_scale = highlight.current_scale if highlight else 1.0
    base_w, base_h = sprite.get_render_size()
    render_w = int(base_w * highlight_scale)
    render_h = int(base_h * highlight_scale)

    # Shadow dimensions (flattened)
    shadow_w = int(render_w * shadow.scale_x)
    shadow_h = int(render_h * shadow.scale_y)

    # Calculate screen position
    screen_x = pos.x - camera_offset_x

    # The character's feet are at: pos.y + pos.offset_y
    # (sprite draws upward from there due to the -h flip)
    feet_y = (pos.y + pos.offset_y) / 2

    # Shadow position:
    # - Starts at feet level and extends DOWN (into the ground plane)
    # - Offset horizontally to simulate sun angle
    shadow_x = screen_x + shadow.offset_x - shadow_w
    shadow_y = feet_y + shadow.offset_y  # Shadow starts at feet

    # Shadow color (dark with transparency)
    shadow_color = Color(0, 0, 0, shadow.alpha)

    # Draw the shadow (inverted sprite, flattened, extending from feet)
    renderer.draw_texture_ex(
        tex,
        Rect(
            src_x, src_y, src_w, shadow_src_h
        ),  # Positive h = inverted relative to character
        Rect(int(shadow_x), int(shadow_y), shadow_w, shadow_h),
        (0, 0),
        0.0,
        shadow_color,
    )
