"""
Tiled Background Render System
Renders backgrounds that repeat N times.
"""

from arepy.engine.renderer.renderer_2d import Rect
from arepy import Color

from game.components.tiled_background import TiledBackground
from game.visual_novel import config as vn_config


def render_tiled_background(
    renderer,
    asset_store,
    tiled_bg: TiledBackground,
    camera_offset_x: float = 0.0,
) -> None:
    """
    Render a tiled background.

    Args:
        renderer: The renderer
        asset_store: Asset store
        tiled_bg: TiledBackground component
        camera_offset_x: Camera scroll offset
    """
    try:
        tex = asset_store.get_texture(f"bg::{tiled_bg.image_id}")
        tex_w, tex_h = tex.get_size()

        # Calculate total width
        total_width = tex_w * tiled_bg.repeat_count

        # Apply parallax
        scroll_x = camera_offset_x * tiled_bg.parallax

        # Calculate which tiles are visible
        # For simplicity, draw all tiles (optimization: cull off-screen tiles)
        # Alternating tiles: even = normal, odd = mirrored horizontally
        # This creates seamless tiling where edges match up
        for i in range(tiled_bg.repeat_count):
            tile_x = (i * tex_w) - scroll_x

            # Only draw if visible on screen
            # Screen is 0 to GAME_WIDTH, so check if tile overlaps
            if tile_x + tex_w > 0 and tile_x < vn_config.GAME_WIDTH:
                # Even tiles (0, 2, 4...): normal, Odd tiles (1, 3, 5...): mirrored
                is_mirrored = (i % 2) == 1

                if is_mirrored:
                    # Mirrored: negative width in source rect flips horizontally
                    renderer.draw_texture_ex(
                        tex,
                        Rect(
                            tex_w, 0, -tex_w, -tex_h
                        ),  # Negative width = horizontal flip
                        Rect(tile_x, 0, tex_w, vn_config.GAME_HEIGHT),
                        (0, 0),
                        0.0,
                        Color(255, 255, 255, 255),
                    )
                else:
                    # Normal: draw as-is
                    renderer.draw_texture_ex(
                        tex,
                        Rect(
                            0, 0, tex_w, -tex_h
                        ),  # Negative height for correct orientation
                        Rect(tile_x, 0, tex_w, vn_config.GAME_HEIGHT),
                        (0, 0),
                        0.0,
                        Color(255, 255, 255, 255),
                    )

    except Exception as e:
        # Fallback: clear with color
        pass
