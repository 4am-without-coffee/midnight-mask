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

__all__ = [
    "Component",
    "Dialogue",
    "DialogueLine",
    "Choice",
    "TextEffect",
    "Scene",
    "Character",
    "Transition",
    "VariableStorage",
]
