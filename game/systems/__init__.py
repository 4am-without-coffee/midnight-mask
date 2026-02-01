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

from game.systems.visual_novel import (
    vn_render_system,
    vn_dialogue_update_system,
    vn_camera_update_system,
)

from game.systems.animation import (
    animation_system,
)

__all__ = [
    # Legacy dialogue systems
    "dialogue_update_system",
    "dialogue_render_system",
    "character_render_system",
    "transition_update_system",
    "transition_render_system",
    # Visual novel systems
    "vn_render_system",
    "vn_dialogue_update_system",
    "vn_camera_update_system",
    # Animation
    "animation_system",
]
