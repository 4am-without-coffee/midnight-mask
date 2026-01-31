"""
Game Systems - ECS Systems for the visual novel
"""

from game.systems.dialogue import (
    dialogue_update_system,
    dialogue_render_system,
    character_render_system,
    transition_update_system,
    transition_render_system,
)

__all__ = [
    "dialogue_update_system",
    "dialogue_render_system",
    "character_render_system",
    "transition_update_system",
    "transition_render_system",
]
