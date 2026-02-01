"""
Generic Sprite Render System
Renders all entities with AnimatedSprite and SpritePosition.
"""

from arepy.ecs import Query, With, Entities
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.components.sprite_animation import AnimatedSprite, SpritePosition
from game.visual_novel import config as vn_config


def sprite_animation_system(
    renderer: Renderer2D,
    query: Query[Entities, With[AnimatedSprite]],
) -> None:
    """
    Update all sprite animations.
    Just add this system to UPDATE pipeline.
    """
    dt = renderer.get_delta_time()
    
    for entity in query.get_entities():
        sprite = entity.get_component(AnimatedSprite)
        sprite.update(dt)


def render_sprites(
    renderer: Renderer2D,
    asset_store: AssetStore,
    query: Query[Entities, With[AnimatedSprite, SpritePosition]],
    camera_offset_x: float = 0.0,
) -> None:
    """
    Render all sprites.
    
    Usage in your render system:
        render_sprites(renderer, asset_store, sprite_query, cam_x)
    """
    for entity in query.get_entities():
        sprite = entity.get_component(AnimatedSprite)
        pos = entity.get_component(SpritePosition)
        
        try:
            # Get texture
            tex = asset_store.get_texture(f"sprite::{sprite.sprite_id}")
            
            # Get source rect (handles animation frame)
            src_x, src_y, src_w, src_h = sprite.get_source_rect()
            
            # Get render size (handles scaling)
            render_w, render_h = sprite.get_render_size()
            
            # Calculate screen position
            screen_x = pos.x - camera_offset_x
            screen_y = pos.y + pos.offset_y - render_h
            
            # Draw
            renderer.draw_texture_ex(
                tex,
                Rect(src_x, src_y, src_w, src_h),
                Rect(screen_x - render_w // 2, screen_y, render_w, render_h),
                (0, 0),
                0.0,
                Color(255, 255, 255, 255),
            )
            
        except Exception:
            # Fallback rectangle
            render_w, render_h = sprite.get_render_size()
            screen_x = pos.x - camera_offset_x
            screen_y = pos.y + pos.offset_y - render_h
            renderer.draw_rectangle(
                Rect(screen_x - render_w // 2, screen_y, render_w, render_h),
                Color(200, 200, 200, 255)
            )
