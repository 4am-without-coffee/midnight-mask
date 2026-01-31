"""
Camera setup for visual novel
"""

from arepy import ArepyEngine
from arepy.bundle.components import Camera2D
from arepy.ecs.entities import Entity
from arepy.math import Vec2

# Game resolution (320x180 for pixel art style)
GAME_WIDTH = 320
GAME_HEIGHT = 180

# Sprite dimensions
SPRITE_WIDTH = 64
SPRITE_HEIGHT = 120

# Zoom level for camera
# When rendering to a texture at game resolution (320x180), 
# we want 1:1 scale (zoom = 1.0)
# The scaling to window size happens automatically when drawing the texture
ZOOM_LEVEL = 1.0

_camera_entity: Entity | None = None


def create_camera_entity(game: ArepyEngine, world_name: str = "visual_novel") -> Entity:
    """Create camera entity with proper settings for 320x180 resolution"""
    global _camera_entity
    
    world = game.worlds[world_name]
    
    # Calculate camera offset (center of screen)
    offset = Vec2(GAME_WIDTH / 2, GAME_HEIGHT / 2)
    
    # Initial target (center of world)
    target = Vec2(GAME_WIDTH / 2, GAME_HEIGHT / 2)
    
    _camera_entity = (
        world.create_entity()
        .with_component(
            Camera2D(
                offset=offset,
                target=target,
                zoom=ZOOM_LEVEL,
                rotation=0.0,
            )
        )
        .build()
    )
    
    camera_component = _camera_entity.get_component(Camera2D)
    game.renderer_2d.add_camera(camera_component)
    game.renderer_2d.update_camera(camera_component)
    
    return _camera_entity


def get_camera_entity() -> Entity | None:
    """Get the camera entity"""
    return _camera_entity


def get_camera_component() -> Camera2D | None:
    """Get the camera component"""
    if _camera_entity is None:
        return None
    return _camera_entity.get_component(Camera2D)


def update_camera(game: ArepyEngine) -> None:
    """Update camera"""
    if _camera_entity is None:
        return
    
    camera = _camera_entity.get_component(Camera2D)
    if camera:
        game.renderer_2d.update_camera(camera)
