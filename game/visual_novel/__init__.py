"""
Visual Novel Module
Clean visual novel implementation following arepy ECS patterns.
"""

from game.visual_novel.config import (
    GAME_WIDTH,
    GAME_HEIGHT,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    CLEAR_COLOR,
    ASSET_MANIFEST,
    CHARACTER_POSITIONS,
)

from game.visual_novel.components import (
    VNCamera,
    VNCharacter,
    VNBackground,
    VNDialogue,
    VNTransition,
)

from game.visual_novel.systems import (
    vn_render_system,
    vn_dialogue_update_system,
    vn_camera_update_system,
)

from game.visual_novel.world import create_visual_novel_world

__all__ = [
    # Config
    "GAME_WIDTH",
    "GAME_HEIGHT",
    "WINDOW_WIDTH",
    "WINDOW_HEIGHT",
    "CLEAR_COLOR",
    "ASSET_MANIFEST",
    "CHARACTER_POSITIONS",
    # Components
    "VNCamera",
    "VNCharacter",
    "VNBackground",
    "VNDialogue",
    "VNTransition",
    # Systems
    "vn_render_system",
    "vn_dialogue_update_system",
    "vn_camera_update_system",
    # World
    "create_visual_novel_world",
]
