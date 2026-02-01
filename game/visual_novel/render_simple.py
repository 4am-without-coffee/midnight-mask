"""
Visual Novel Render System - Simple Version
Renders characters directly from SceneManager with camera support
"""

from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.asset_store import AssetStore
from arepy import Color

from game.visual_novel import config
from arepy.bundle.components import Camera2D

from game.render_context import begin_game_render, end_game_render, get_game_texture
from game.shaders import get_global_shaders
import pyray as pr
import random


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color to RGB tuple"""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join([c * 2 for c in hex_color])
    return (int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


def render_visual_novel(
    renderer: Renderer2D,
    asset_store: AssetStore,
    scene_manager,
    effects_manager,
    dt: float,
    camera_entity=None,
) -> None:
    """
    Render the visual novel scene.

    Args:
        renderer: The 2D renderer
        asset_store: Asset store for textures
        scene_manager: SceneManager with characters
        effects_manager: EffectsManager with active effects
        dt: Delta time
        camera_entity: Optional camera entity for zoom/pan
    """

    # Update effects and get camera shake
    shake_x, shake_y = effects_manager.update(dt)

    # Get camera parameters
    camera_zoom = 1.0
    camera_offset_x = 0.0
    camera_offset_y = 0.0

    if camera_entity:
        camera = camera_entity.get_component(Camera2D)
        if camera:
            camera_zoom = camera.zoom
            # Calculate offset based on camera target
            # camera.target is where the camera is looking (center)
            # We need to offset everything so that point appears at screen center
            camera_offset_x = (config.GAME_WIDTH / 2) - (camera.target.x * camera_zoom)
            camera_offset_y = (config.GAME_HEIGHT / 2) - (camera.target.y * camera_zoom)

    # Combine camera offset with shake
    renderer_offset_x = shake_x + camera_offset_x
    renderer_offset_y = shake_y + camera_offset_y

    # Begin rendering to game texture
    begin_game_render(renderer, asset_store)
    renderer.clear(config.CLEAR_COLOR)

    # Render background first
    if scene_manager.current_scene and scene_manager.current_scene.background:
        try:
            bg_id = f"bg::{scene_manager.current_scene.background.image}"
            bg_texture = asset_store.get_texture(bg_id)
            bg = scene_manager.current_scene.background
            tex_width, tex_height = bg_texture.get_size()

            # Apply flips to background
            src_w = -tex_width if bg.flip_h else tex_width
            src_h = tex_height if bg.flip_w else -tex_height

            # Calculate background position with camera zoom and offset
            # Scale background to cover the screen accounting for zoom
            bg_width = int(config.GAME_WIDTH * camera_zoom)
            bg_height = int(config.GAME_HEIGHT * camera_zoom)
            bg_x = renderer_offset_x
            bg_y = renderer_offset_y

            # Draw background covering the entire game area
            renderer.draw_texture_ex(
                bg_texture,
                Rect(0, 0, src_w, src_h),
                Rect(bg_x, bg_y, bg_width, bg_height),
                (0, 0),
                0.0,
                Color(255, 255, 255, 255),
            )
        except Exception:
            # If background fails to load, just use clear color (already set)
            pass

    # Render characters from scene manager
    if scene_manager.current_scene:
        for char_name, char in scene_manager.current_scene.characters.items():
            if not char.is_visible:
                continue

            # Calculate base position with camera zoom
            base_x = char.position.x * config.GAME_WIDTH * camera_zoom
            base_y = char.position.y * config.GAME_HEIGHT * camera_zoom

            # Add bounce effect if active
            bounce_offset = effects_manager.get_character_bounce_offset(char_name, dt)
            bounce_offset_scaled = bounce_offset * camera_zoom

            # Apply pulse effect to scale
            pulse_scale = effects_manager.get_character_pulse_scale(char_name, dt)

            x = base_x + renderer_offset_x
            y = base_y + renderer_offset_y - bounce_offset_scaled

            # Get sprite texture
            sprite_id = f"sprite::{char_name}"
            try:
                sprite_texture = asset_store.get_texture(sprite_id)
                tex_width, tex_height = sprite_texture.get_size()

                # Check if character has animation configured
                source_rect = char.get_source_rect()

                if source_rect:
                    # Use animation frame dimensions
                    frame_w, frame_h = source_rect[2], source_rect[3]
                    size_w = int(
                        frame_w * char.position.scale * pulse_scale * camera_zoom
                    )
                    size_h = int(
                        frame_h * char.position.scale * pulse_scale * camera_zoom
                    )

                    # Source rectangle from animation
                    src_x = source_rect[0]
                    src_y = source_rect[1]
                    src_w = source_rect[2]
                    src_h = source_rect[3]

                    # Apply flips to source width/height
                    if char.flip_h:
                        src_w = -src_w
                    if char.flip_w:
                        src_h = -src_h
                else:
                    # Use full texture
                    size_w = int(
                        tex_width * char.position.scale * pulse_scale * camera_zoom
                    )
                    size_h = int(
                        tex_height * char.position.scale * pulse_scale * camera_zoom
                    )

                    # Apply flips
                    src_w = -tex_width if char.flip_h else tex_width
                    src_h = tex_height if char.flip_w else -tex_height
                    src_x = 0
                    src_y = 0

                # Apply opacity
                alpha = int(255 * char.position.opacity)
                tint = Color(255, 255, 255, alpha)

                # Draw sprite
                renderer.draw_texture_ex(
                    sprite_texture,
                    Rect(src_x, src_y, src_w, src_h),
                    Rect(x - size_w // 2, y - size_h, size_w, size_h),
                    (0, 0),
                    0.0,
                    tint,
                )
            except Exception:
                # Fallback: draw colored rectangle
                fallback_size = 64
                size_w = int(
                    fallback_size * char.position.scale * pulse_scale * camera_zoom
                )
                size_h = int(
                    fallback_size * char.position.scale * pulse_scale * camera_zoom
                )

                color_map = {
                    "alice": Color(255, 150, 150, int(255 * char.position.opacity)),
                    "bob": Color(150, 150, 255, int(255 * char.position.opacity)),
                }
                color = color_map.get(
                    char_name, Color(200, 200, 200, int(255 * char.position.opacity))
                )

                renderer.draw_rectangle(
                    Rect(x - size_w // 2, y - size_h, size_w, size_h), color=color
                )

    # End rendering to game texture
    end_game_render(renderer)

    # Get the game texture
    game_texture = get_game_texture(renderer, asset_store)
    window_width = pr.get_screen_width()
    window_height = pr.get_screen_height()

    # Calculate scaled dimensions for pixel-perfect rendering
    scale_x = window_width // config.GAME_WIDTH
    scale_y = window_height // config.GAME_HEIGHT
    scale = min(scale_x, scale_y)
    if scale < 1:
        scale = 1

    scaled_width = config.GAME_WIDTH * scale
    scaled_height = config.GAME_HEIGHT * scale
    offset_x = (window_width - scaled_width) // 2
    offset_y = (window_height - scaled_height) // 2

    # Clear letterbox areas
    if offset_x > 0 or offset_y > 0:
        pr.draw_rectangle(0, 0, window_width, window_height, pr.BLACK)

    # Apply active shaders
    from game.shaders import get_shader_manager, ShaderType

    shader_manager = get_shader_manager()

    # Check if blur shader is active
    blur_shader = shader_manager.get_active_shader(ShaderType.BLUR)

    # Apply CRT shader effect
    global_shaders = get_global_shaders()
    global_shaders.begin_crt(scaled_width, scaled_height)

    if blur_shader:
        # Begin shader mode
        if shader_manager.begin_shader_mode(ShaderType.BLUR):
            renderer.draw_texture_ex(
                game_texture,
                Rect(0, 0, config.GAME_WIDTH, config.GAME_HEIGHT),
                Rect(offset_x, offset_y, scaled_width, scaled_height),
                (0, 0),
                0.0,
                Color(255, 255, 255, 255),
            )
            shader_manager.end_shader_mode()
    else:
        # Draw without blur shader (but still with CRT)
        renderer.draw_texture_ex(
            game_texture,
            Rect(0, 0, config.GAME_WIDTH, config.GAME_HEIGHT),
            Rect(offset_x, offset_y, scaled_width, scaled_height),
            (0, 0),
            0.0,
            Color(255, 255, 255, 255),
        )

    global_shaders.end_crt()

    # Apply flash effect on top (in screen space)
    flash_color = effects_manager.flash.update(dt)
    if flash_color is not None:
        # Convert flash color to arepy Color
        flash_arepy_color = Color(
            flash_color[0], flash_color[1], flash_color[2], flash_color[3]
        )
        # Draw full-screen flash overlay
        renderer.draw_rectangle(
            Rect(0, 0, window_width, window_height),
            color=flash_arepy_color,
        )
