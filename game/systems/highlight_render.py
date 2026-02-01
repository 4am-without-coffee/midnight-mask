"""
Highlight Render System
Renders entities with highlight effects (no shaders needed)
"""

from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.components.sprite_animation import AnimatedSprite, SpritePosition
from game.components.highlight import Highlightable


def draw_highlighted_entity(
    renderer: Renderer2D,
    asset_store: AssetStore,
    entity,
    camera_offset_x: float,
    time: float = 0.0
) -> None:
    """
    Draw an entity with highlight effects.
    
    This draws:
    1. Glow layers (if enabled and hovered)
    2. The sprite with color tint
    """
    sprite = entity.get_component(AnimatedSprite)
    pos = entity.get_component(SpritePosition)
    highlight = entity.get_component(Highlightable) if entity.has_component(Highlightable) else None
    
    if not sprite or not pos:
        return
    
    try:
        tex = asset_store.get_texture(f"sprite::{sprite.sprite_id}")
        src_x, src_y, src_w, src_h = sprite.get_source_rect()
        
        # Calculate render size with scale
        base_w, base_h = sprite.get_render_size()
        if highlight:
            scale = highlight.current_scale
        else:
            scale = 1.0
        render_w = int(base_w * scale)
        render_h = int(base_h * scale)
        
        screen_x = pos.x - camera_offset_x
        screen_y = pos.y + pos.offset_y - render_h
        
        # Draw glow effect if hovered
        if highlight and highlight.is_hovered and highlight.glow_enabled:
            glow_color = Color(
                highlight.hover_color[0],
                highlight.hover_color[1], 
                highlight.hover_color[2],
                highlight.glow_alpha
            )
            
            # Draw glow layers around the sprite
            for i in range(highlight.glow_layers):
                offset = highlight.glow_offset * (i + 1)
                alpha = int(highlight.glow_alpha * (1.0 - i / highlight.glow_layers))
                layer_color = Color(
                    highlight.hover_color[0],
                    highlight.hover_color[1],
                    highlight.hover_color[2],
                    alpha
                )
                
                # Draw in 4 directions
                for dx, dy in [(-offset, 0), (offset, 0), (0, -offset), (0, offset)]:
                    renderer.draw_texture_ex(
                        tex,
                        Rect(src_x, src_y, src_w, src_h),
                        Rect(screen_x - render_w // 2 + dx, screen_y + dy, render_w, render_h),
                        (0, 0),
                        0.0,
                        layer_color,
                    )
        
        # Draw main sprite with color tint
        tint_color = highlight.get_render_color() if highlight else Color(255, 255, 255, 255)
        
        renderer.draw_texture_ex(
            tex,
            Rect(src_x, src_y, src_w, src_h),
            Rect(screen_x - render_w // 2, screen_y, render_w, render_h),
            (0, 0),
            0.0,
            tint_color,
        )
        
    except Exception:
        # Fallback rectangle
        base_w, base_h = sprite.get_render_size() if sprite else (32, 32)
        if highlight:
            scale = highlight.current_scale
        else:
            scale = 1.0
        render_w = int(base_w * scale)
        render_h = int(base_h * scale)
        screen_x = pos.x - camera_offset_x
        screen_y = pos.y + pos.offset_y - render_h
        renderer.draw_rectangle(
            Rect(screen_x - render_w // 2, screen_y, render_w, render_h),
            Color(200, 200, 200, 255)
        )
