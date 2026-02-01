"""
Simple Sprite Renderer
Reusable sprite rendering utilities.
"""

from arepy.engine.renderer.renderer_2d import Rect
from arepy import Color


def draw_sprite(
    renderer,
    texture,
    x: float,
    y: float,
    frame: int = 0,
    frame_width: int = 32,
    frame_height: int = 32,
    scale: float = 1.0,
    flip_h: bool = False,
    centered: bool = True,
) -> None:
    """
    Draw a sprite with animation frame support.
    
    Args:
        renderer: The renderer
        texture: The texture/sprite sheet
        x, y: Position in world coordinates
        frame: Animation frame index (0-based)
        frame_width: Width of a single frame
        frame_height: Height of a single frame
        scale: Scale multiplier (1.0 = original size)
        flip_h: Flip horizontally
        centered: If True, x,y is the center bottom of the sprite
    """
    # Calculate render size
    render_w = int(frame_width * scale)
    render_h = int(frame_height * scale)
    
    # Source rectangle (which frame to show)
    src_x = frame * frame_width
    src_w = frame_width
    
    # Apply horizontal flip to source
    if flip_h:
        src_w = -frame_width
    
    # Destination rectangle (where to draw)
    if centered:
        dest_x = x - render_w // 2
        dest_y = y - render_h
    else:
        dest_x = x
        dest_y = y
    
    # Draw with vertical flip in source to match arepy's coordinate system
    renderer.draw_texture_ex(
        texture,
        Rect(src_x, 0, src_w, -frame_height),  # Negative height for vertical flip
        Rect(dest_x, dest_y, render_w, render_h),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )


def draw_sprite_simple(
    renderer,
    texture,
    x: float,
    y: float,
    width: int,
    height: int,
) -> None:
    """
    Draw a simple sprite without animation.
    
    Args:
        renderer: The renderer
        texture: The texture
        x, y: Center-bottom position
        width, height: Sprite dimensions
    """
    renderer.draw_texture_ex(
        texture,
        Rect(0, 0, width, -height),
        Rect(x - width // 2, y - height, width, height),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )
