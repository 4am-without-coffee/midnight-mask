"""
Game Components - ECS Components for the visual novel
"""

from arepy.ecs.components import Component

from game.components.dialogue import (
    Dialogue,
    DialogueLine,
    Choice,
    TextEffect,
    Scene,
    Character,
    Transition,
    VariableStorage,
)

from game.components.visual_novel import (
    VNCamera,
    VNCharacter,
    VNBackground,
    VNEffects,
    VNDialogue,
    VNTransition,
)

__all__ = [
    "Component",
    # Legacy dialogue components
    "Dialogue",
    "DialogueLine",
    "Choice",
    "TextEffect",
    "Scene",
    "Character",
    "Transition",
    "VariableStorage",
    # Visual novel components
    "VNCamera",
    "VNCharacter",
    "VNBackground",
    "VNEffects",
    "VNDialogue",
    "VNTransition",
]
