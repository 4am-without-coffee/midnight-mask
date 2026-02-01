"""
Main Menu World - Creates the world and entities
"""

from arepy import ArepyEngine
from arepy.ecs import World
from arepy.bundle.components import Camera2D
from arepy.math import Vec2

from game.visual_novel import config


def create_main_menu_world(game: ArepyEngine) -> World:
    """
    Create the main menu world.

    Args:
        game: The ArepyEngine instance

    Returns:
        The configured world
    """
    world = game.create_world("main_menu")

    # Create camera
    camera_entity = (
        world.create_entity()
        .with_component(
            Camera2D(
                offset=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
                target=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
                zoom=1.0,
                rotation=0.0,
            )
        )
        .build()
    )

    return world
