from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum, auto


class TokenType(Enum):
    # Scene commands
    SCENE_CHANGE = auto()
    BACKGROUND = auto()

    # Characters
    CHARACTER_ENTER = auto()
    CHARACTER_EXIT = auto()
    CHARACTER_MOVE = auto()
    CHARACTER_FLIP_H = auto()
    CHARACTER_FLIP_W = auto()
    CHARACTER_BOUNCE_START = auto()
    CHARACTER_BOUNCE_STOP = auto()

    # Effects
    SHAKE_CAMERA = auto()
    SHAKE_STOP = auto()
    PULSE_START = auto()
    PULSE_STOP = auto()
    FLASH_SCREEN = auto()

    # Sprite Animation
    ANIMATE = auto()
    STOP_ANIMATE = auto()

    # Background
    BG_FLIP_H = auto()
    BG_FLIP_W = auto()

    # Camera
    CAMERA_MOVE = auto()
    CAMERA_ZOOM = auto()
    CAMERA_RESET = auto()

    # Shaders
    SHADER_LOAD = auto()
    SHADER_OFF = auto()
    SHADER_SET = auto()

    # Dialogue
    DIALOGUE = auto()
    NARRATION = auto()
    THOUGHT = auto()

    # Text effects
    TEXT_SPEED = auto()
    TEXT_PAUSE = auto()
    TEXT_COLOR = auto()
    TEXT_STYLE = auto()
    TEXT_CLEAR = auto()

    # Transitions
    TRANSITION_FADE = auto()
    TRANSITION_SLIDE = auto()
    TRANSITION_FLASH = auto()
    TRANSITION_WAIT = auto()

    # Choices
    CHOICE_START = auto()
    CHOICE_OPTION = auto()
    CHOICE_END = auto()

    # Audio
    MUSIC_PLAY = auto()
    MUSIC_STOP = auto()
    SOUND_PLAY = auto()

    # Variables
    VARIABLE_SET = auto()
    VARIABLE_GET = auto()
    VARIABLE_IF = auto()
    VARIABLE_ELSE = auto()
    VARIABLE_ENDIF = auto()

    # Others
    LABEL = auto()
    JUMP = auto()
    MINIGAME = auto()
    COMMENT = auto()
    NEWLINE = auto()

    # Cinematic text (centered, full screen)
    CINEMATIC_START = auto()
    CINEMATIC_END = auto()

    # Plain text
    TEXT = auto()
    EOF = auto()


@dataclass
class Token:
    type: TokenType
    value: Any = None
    line: int = 0
    column: int = 0


@dataclass
class DialogueLine:
    character: Optional[str] = None
    text: str = ""
    emotion: Optional[str] = None
    text_effects: List[Dict[str, Any]] = field(default_factory=list)
    is_narration: bool = False
    is_thought: bool = False


@dataclass
class ChoiceOption:
    text: str
    target_label: Optional[str] = None
    condition: Optional[str] = None
    actions: List[Any] = field(default_factory=list)


@dataclass
class ParsedNode:
    type: str
    data: Any
    line_number: int = 0
