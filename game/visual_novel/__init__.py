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
    DEFAULT_SCRIPT_PATH,
)

from game.visual_novel.game_state import VisualNovelState
from game.visual_novel.effects import (
    BounceEffect,
    ShakeEffect,
    PulseEffect,
    FlashEffect,
    EffectsManager,
)

__all__ = [
    # Config
    "GAME_WIDTH",
    "GAME_HEIGHT",
    "WINDOW_WIDTH",
    "WINDOW_HEIGHT",
    "CLEAR_COLOR",
    "ASSET_MANIFEST",
    "CHARACTER_POSITIONS",
    "DEFAULT_SCRIPT_PATH",
    # Game State
    "VisualNovelState",
    # Effects
    "BounceEffect",
    "ShakeEffect",
    "PulseEffect",
    "FlashEffect",
    "EffectsManager",
]
