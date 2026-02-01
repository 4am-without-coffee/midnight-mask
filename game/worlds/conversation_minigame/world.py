"""
Conversation Minigame World
Creates the world and entities for the "The Call" minigame
"""

from arepy import ArepyEngine, SystemPipeline
from arepy.ecs import World
from arepy.bundle.components import Camera2D
from arepy.math import Vec2

from game.visual_novel import config
from game.worlds.conversation_minigame.systems import (
    conversation_update_system,
    conversation_render_system,
)


def create_conversation_world(game: ArepyEngine) -> World:
    """
    Create the conversation (The Call) minigame world.

    Args:
        game: The ArepyEngine instance

    Returns:
        The configured world
    """
    world = game.create_world("conversation_minigame")

    # Create camera
    world.create_entity().with_component(
        Camera2D(
            offset=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
            target=Vec2(config.GAME_WIDTH / 2, config.GAME_HEIGHT / 2),
            zoom=1.0,
            rotation=0.0,
        )
    ).build()

    # Note: State is managed globally via get_conv_state() in systems.py
    # This allows easier access from game_state.py callbacks

    # Register systems
    world.add_system(SystemPipeline.UPDATE, conversation_update_system)
    world.add_system(SystemPipeline.RENDER, conversation_render_system)

    return world
