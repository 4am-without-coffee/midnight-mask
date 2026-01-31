"""
Visual Novel Systems
ECS Systems for the visual novel.
"""

from arepy.ecs import Query, With, Entities
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.components.visual_novel import (
    VNCamera, VNCharacter, VNBackground, VNDialogue, VNEffects
)
from game.visual_novel import config


def vn_render_system(
    renderer: Renderer2D,
    asset_store: AssetStore,
    camera_query: Query[Entities, With[VNCamera]],
    character_query: Query[Entities, With[VNCharacter]],
    background_query: Query[Entities, With[VNBackground]],
    effects_query: Query[Entities, With[VNEffects]],
) -> None:
    """
    Render system for visual novel.
    Renders backgrounds and characters to the game texture.
    """
    from game.render_context import begin_game_render, end_game_render, get_game_texture
    import pyray as pr
    
    # Begin rendering to game texture
    begin_game_render(renderer, asset_store)
    renderer.clear(config.CLEAR_COLOR)
    
    # Get camera
    camera_entity = next(iter(camera_query.get_entities()), None)
    camera = camera_entity.get_component(VNCamera) if camera_entity else None
    
    if camera:
        # TODO: Implement camera mode if needed
        pass
    
    # Render background
    for entity in background_query.get_entities():
        bg = entity.get_component(VNBackground)
        # TODO: Render background texture
        pass
    
    # Render characters
    for entity in character_query.get_entities():
        char = entity.get_component(VNCharacter)
        if not char.is_visible:
            continue
        
        # Calculate base position
        x = char.position_x * config.GAME_WIDTH
        y = char.position_y * config.GAME_HEIGHT
        
        # Get sprite texture
        sprite_id = f"sprite::{char.name}"
        try:
            sprite_texture = asset_store.get_texture(sprite_id)
            tex_width, tex_height = sprite_texture.get_size()
            
            # Calculate size
            size_w = int(tex_width * char.scale)
            size_h = int(tex_height * char.scale)
            
            # Apply flips
            # Note: In raylib, negative source height flips the texture vertically
            # We start with negative to correct the default orientation
            src_w = -tex_width if char.flip_h else tex_width
            src_h = tex_height if char.flip_w else -tex_height  # Inverted logic
            
            # Apply opacity
            alpha = int(255 * char.opacity)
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
            size_w = int(fallback_size * char.scale)
            size_h = int(fallback_size * char.scale)
            
            color_map = {
                "alice": Color(255, 150, 150, int(255 * char.opacity)),
                "bob": Color(150, 150, 255, int(255 * char.opacity)),
            }
            color = color_map.get(char.name, Color(200, 200, 200, int(255 * char.opacity)))
            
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


def vn_dialogue_update_system(
    renderer: Renderer2D,
    dialogue_query: Query[Entities, With[VNDialogue]],
) -> None:
    """
    Update system for dialogue.
    Updates dialogue state and text animation.
    """
    dt = renderer.get_delta_time()
    
    for entity in dialogue_query.get_entities():
        dialogue = entity.get_component(VNDialogue)
        if not dialogue.is_active:
            continue
        
        # TODO: Update dialogue logic here
        pass


def vn_camera_update_system(
    renderer: Renderer2D,
    camera_query: Query[Entities, With[VNCamera]],
) -> None:
    """
    Update system for camera.
    Updates camera position and zoom.
    """
    for entity in camera_query.get_entities():
        camera = entity.get_component(VNCamera)
        # TODO: Update camera logic if needed
        pass
