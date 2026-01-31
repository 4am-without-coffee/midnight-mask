"""
Dialogue System - Modular dialogue system for visual novels

This module provides a complete dialogue system with:
- Script parsing (lexer + parser)
- Command pattern for executable actions
- Scene management
- Text effects and transitions
- ECS components and systems

Following SOLID principles:
- SRP: Each module has a single responsibility
- OCP: Commands are extensible via the Command pattern
- LSP: Components inherit properly from arepy's Component
- ISP: Small, focused interfaces
- DIP: Dependencies injected via context
"""

# Core models
from game.dialogue.core.models import (
    Token,
    TokenType,
    DialogueLine,
    ChoiceOption,
    ParsedNode,
)

# Parsers
from game.dialogue.parsers import parse_dialogue_script
from game.dialogue.parsers.lexer import DialogueLexer
from game.dialogue.parsers.parser import DialogueParser

# Commands
from game.dialogue.commands.commands import (
    DialogueCommand,
    DialogueContext,
    DialogueLineCommand,
    WaitCommand,
    SceneChangeCommand,
    CharacterEnterCommand,
    CharacterExitCommand,
    TransitionCommand,
    ChoiceCommand,
    AudioCommand,
    VariableCommand,
    JumpCommand,
    CommandFactory,
)

# Scene management
from game.dialogue.scene_manager import (
    SceneManager,
    SceneState,
    SceneCharacter,
    SceneBackground,
    CharacterPosition,
    SceneLayer,
    CHARACTER_POSITIONS,
    CHARACTER_EMOTIONS,
)

# Transitions
from game.dialogue.transitions import (
    Transition,
    TransitionManager,
    TransitionType,
    hex_to_rgb,
    rgb_to_hex,
)

# Text effects
from game.dialogue.text_effects import (
    TextEffectType,
    TextEffect,
    TextSegment,
    TextTransformer,
    MultilineTextFormatter,
    DialogueTextRenderer,
)

# Legacy imports for backwards compatibility
from game.dialogue.dialogue_system import DialogueSystem, DialogueState

__all__ = [
    # Core models
    'Token',
    'TokenType',
    'DialogueLine',
    'ChoiceOption',
    'ParsedNode',
    
    # Parsers
    'parse_dialogue_script',
    'DialogueLexer',
    'DialogueParser',
    
    # Commands
    'DialogueCommand',
    'DialogueContext',
    'DialogueLineCommand',
    'WaitCommand',
    'SceneChangeCommand',
    'CharacterEnterCommand',
    'CharacterExitCommand',
    'TransitionCommand',
    'ChoiceCommand',
    'AudioCommand',
    'VariableCommand',
    'JumpCommand',
    'CommandFactory',
    
    # Scene management
    'SceneManager',
    'SceneState',
    'SceneCharacter',
    'SceneBackground',
    'CharacterPosition',
    'SceneLayer',
    'CHARACTER_POSITIONS',
    'CHARACTER_EMOTIONS',
    
    # Transitions
    'Transition',
    'TransitionManager',
    'TransitionType',
    'hex_to_rgb',
    'rgb_to_hex',
    
    # Text effects
    'TextEffectType',
    'TextEffect',
    'TextSegment',
    'TextTransformer',
    'MultilineTextFormatter',
    'DialogueTextRenderer',
    
    # Legacy
    'DialogueSystem',
    'DialogueState',
]
