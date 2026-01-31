"""
Visual Novel Render System - Simple Version
Renders characters directly from SceneManager
"""

from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.visual_novel import config


def render_visual_novel(
    renderer: Renderer2D,
    asset_store: AssetStore,
    scene_manager,
    effects_manager,
    dt: float,
) -> None:
    """
    Render the visual novel scene.
    
    Args:
        renderer: The 2D renderer
        asset_store: Asset store for textures
        scene_manager: SceneManager with characters
        effects_manager: EffectsManager with active effects
        dt: Delta time
    """
    from game.render_context import begin_game_render, end_game_render, get_game_texture
    import pyray as pr
    import random
    
    # Update effects and get camera shake
    shake_x, shake_y = effects_manager.update(dt)
    
    # Begin rendering to game texture
    begin_game_render(renderer, asset_store)
    renderer.clear(config.CLEAR_COLOR)
    
    # Apply camera shake to offset
    renderer_offset_x = shake_x
    renderer_offset_y = shake_y
    
    # Render characters from scene manager
    if scene_manager.current_scene:
        for char_name, char in scene_manager.current_scene.characters.items():
            if not char.is_visible:
                continue
            
            # Calculate base position
            base_x = char.position.x * config.GAME_WIDTH
            base_y = char.position.y * config.GAME_HEIGHT
            
            # Add bounce effect if active
            bounce_offset = effects_manager.get_character_bounce_offset(char_name, dt)
            
            x = base_x + renderer_offset_x
            y = base_y + renderer_offset_y - bounce_offset
            
            # Get sprite texture
            sprite_id = f"sprite::{char_name}"
            try:
                sprite_texture = asset_store.get_texture(sprite_id)
                tex_width, tex_height = sprite_texture.get_size()
                
                # Calculate size
                size_w = int(tex_width * char.position.scale)
                size_h = int(tex_height * char.position.scale)
                
                # Apply flips
                src_w = -tex_width if char.flip_h else tex_width
                src_h = tex_height if char.flip_w else -tex_height
                
                # Apply opacity
                alpha = int(255 * char.position.opacity)
                tint = Color(255, 255, 255, alpha)
                
                # Draw sprite
                renderer.draw_texture_ex(
                    sprite_texture,
                    Rect(0, 0, src_w, src_h),
                    Rect(x - size_w // 2, y - size_h, size_w, size_h),
                    (0, 0),
                    0.0,
                    tint,
                )
            except Exception:
                # Fallback: draw colored rectangle
                fallback_size = 64
                size_w = int(fallback_size * char.position.scale)
                size_h = int(fallback_size * char.position.scale)
                
                color_map = {
                    "alice": Color(255, 150, 150, int(255 * char.position.opacity)),
                    "bob": Color(150, 150, 255, int(255 * char.position.opacity)),
                }
                color = color_map.get(char_name, Color(200, 200, 200, int(255 * char.position.opacity)))
                
                renderer.draw_rectangle(
                    Rect(x - size_w // 2, y - size_h, size_w, size_h),
                    color=color
                )
    
    # End rendering to game texture
    end_game_render(renderer)
    
    # Draw game texture to screen
    game_texture = get_game_texture(renderer, asset_store)
    window_width = pr.get_screen_width()
    window_height = pr.get_screen_height()
    
    renderer.draw_texture_ex(
        game_texture,
        Rect(0, 0, config.GAME_WIDTH, config.GAME_HEIGHT),
        Rect(0, 0, window_width, window_height),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )
