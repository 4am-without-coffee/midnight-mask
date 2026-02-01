"""
Map Minigame World
Creates the world for the direction-giving minigame.
"""

from arepy import ArepyEngine, SystemPipeline
from arepy.ecs import World
from arepy.bundle.components import Camera2D
from arepy.math import Vec2

from game.visual_novel import config
from .systems import map_update_system, map_render_system


def create_map_world(game: ArepyEngine) -> World:
    """Create the map directions minigame world."""
    world = game.create_world("map_minigame")

    # Create camera
    world.create_entity().with_component(
        Camera2D(
            offset=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
            target=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
            zoom=1.0,
            rotation=0.0,
        )
    ).build()

    # Note: State is managed globally via get_map_state() in systems.py
    # This allows easier access from game_state.py callbacks

    # Register systems
    world.add_system(SystemPipeline.UPDATE, map_update_system)
    world.add_system(SystemPipeline.RENDER, map_render_system)

    return world
