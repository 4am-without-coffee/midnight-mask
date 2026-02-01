"""
Dialogue Script Lexer - Tokenizes dialogue scripts into tokens.
Follows Single Responsibility Principle (SRP) - only handles tokenization.
"""

import re
from typing import Optional, List, Any

from game.dialogue.core.models import Token, TokenType


class DialogueLexer:
    """
    Lexer for tokenizing dialogue scripts.

    Responsible only for converting raw text into tokens.
    Does not interpret semantics - that's the parser's job.
    """

    # Regex patterns for commands
    COMMAND_PATTERNS = {
        r"\[scene\s+(\w+)\]": TokenType.SCENE_CHANGE,
        r"\[bg\s+(\S+)\]": TokenType.BACKGROUND,
        r"\[enter\s+(\w+)(?:\s+(\w+))?\]": TokenType.CHARACTER_ENTER,
        r"\[exit\s+(\w+)\]": TokenType.CHARACTER_EXIT,
        r"\[move\s+(\w+)\s+(\w+)\]": TokenType.CHARACTER_MOVE,
        r"\[flip_h\s+(\w+)\]": TokenType.CHARACTER_FLIP_H,
        r"\[flip_w\s+(\w+)\]": TokenType.CHARACTER_FLIP_W,
        r"\[bounce_start\s+(\w+)(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.CHARACTER_BOUNCE_START,
        r"\[bounce_stop\s+(\w+)\]": TokenType.CHARACTER_BOUNCE_STOP,
        r"\[shake\s+(\d+(?:\.\d+)?)(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.SHAKE_CAMERA,
        r"\[shake_stop\]": TokenType.SHAKE_STOP,
        r"\[pulse_start\s+(\w+)(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.PULSE_START,
        r"\[pulse_stop\s+(\w+)\]": TokenType.PULSE_STOP,
        r"\[animate\s+(\w+)\s+(\d+)\s+(\d+)\s+(\d+)(?:\s+(\d+(?:\.\d+)?))?(?:\s+(true|false))?\]": TokenType.ANIMATE,
        r"\[stop_animate\s+(\w+)\]": TokenType.STOP_ANIMATE,
        r"\[flash\s+(\d+(?:\.\d+)?)(?:\s+(#[0-9a-fA-F]{6}))?\]": TokenType.FLASH_SCREEN,
        r"\[narrate\]": TokenType.NARRATION,
        r"\[think\]": TokenType.THOUGHT,
        r"\[speed\s+(\d+(?:\.\d+)?)\]": TokenType.TEXT_SPEED,
        r"\[pause\s+(\d+(?:\.\d+)?)\]": TokenType.TEXT_PAUSE,
        r"\[color\s+(#[0-9a-fA-F]{6})\]": TokenType.TEXT_COLOR,
        r"\[style\s+(\w+)\]": TokenType.TEXT_STYLE,
        r"\[clear\]": TokenType.TEXT_CLEAR,
        r"\[fade\s+(\d+(?:\.\d+)?)(?:\s+(#[0-9a-fA-F]{6}|\w+))?\]": TokenType.TRANSITION_FADE,
        r"\[slide\s+(\w+)\s+(\d+(?:\.\d+)?)\]": TokenType.TRANSITION_SLIDE,
        r"\[flash\s+(\d+(?:\.\d+)?)(?:\s+(#[0-9a-fA-F]{6}|\w+))?\]": TokenType.TRANSITION_FLASH,
        r"\[wait\s+(\d+(?:\.\d+)?)\]": TokenType.TRANSITION_WAIT,
        r"\[choice(?:\s+timer=(\d+(?:\.\d+)?))?\]": TokenType.CHOICE_START,
        r"\[endchoice\]": TokenType.CHOICE_END,
        r"\[music\s+(\S+)(?:\s+(true|false))?\]": TokenType.MUSIC_PLAY,
        r"\[stopmusic\]": TokenType.MUSIC_STOP,
        r"\[sfx\s+(\S+)\]": TokenType.SOUND_PLAY,
        r"\[bg_flip_h\]": TokenType.BG_FLIP_H,
        r"\[bg_flip_w\]": TokenType.BG_FLIP_W,
        r"\[set\s+(\w+)\s+(.+)\]": TokenType.VARIABLE_SET,
        r"\[get\s+(\w+)\]": TokenType.VARIABLE_GET,
        r"\[if\s+(.+)\]": TokenType.VARIABLE_IF,
        r"\[else\]": TokenType.VARIABLE_ELSE,
        r"\[endif\]": TokenType.VARIABLE_ENDIF,
        r"\[label\s+(\w+)\]": TokenType.LABEL,
        r"\[jump\s+(\w+)\]": TokenType.JUMP,
        r"\[cinematic\]": TokenType.CINEMATIC_START,
        r"\[endcinematic\]": TokenType.CINEMATIC_END,
        # Camera commands
        r"\[camera_move\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.CAMERA_MOVE,
        r"\[camera_zoom\s+(\d+(?:\.\d+)?)(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.CAMERA_ZOOM,
        r"\[camera_reset(?:\s+(\d+(?:\.\d+)?))?\]": TokenType.CAMERA_RESET,
        # Shader commands
        r"\[shader\s+(\w+)\s+(\w+)(?:\s+([^\]]+))?\]": TokenType.SHADER_LOAD,
        r"\[shader_off\s+(\w+)\]": TokenType.SHADER_OFF,
        r"\[shader_set\s+(\w+)\s+(\w+)\s+([^\]]+)\]": TokenType.SHADER_SET,
        r"\[minigame\s+(\w+)(?:\s+difficulty=(\w+))?(?:\s+success=(\w+))?(?:\s+failure=(\w+))?\]": TokenType.MINIGAME,
    }

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []

    def error(self, msg: str):
        raise SyntaxError(f"{msg} at line {self.line}, column {self.column}")

    def advance(self):
        if self.pos < len(self.text) and self.text[self.pos] == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.pos += 1

    def peek(self, offset: int = 0) -> str:
        pos = self.pos + offset
        if pos >= len(self.text):
            return "\0"
        return self.text[pos]

    def skip_whitespace(self):
        while self.peek() in " \t":
            self.advance()

    def skip_comment(self):
        if self.peek() == "#":
            while self.peek() not in "\n\0":
                self.advance()

    def read_string(self) -> str:
        """Read text until finding a command or end of line"""
        start = self.pos
        while self.peek() not in "\n\0[":
            self.advance()
        return self.text[start : self.pos]

    def read_dialogue_text(self) -> str:
        """Read dialogue text including inline commands like [pause], [color], etc."""
        start = self.pos
        while self.peek() not in "\n\0":
            self.advance()
        return self.text[start : self.pos]

    def try_match_command(self) -> Optional[Token]:
        """Try to match a command between brackets"""
        remaining = self.text[self.pos :]

        for pattern, token_type in self.COMMAND_PATTERNS.items():
            match = re.match(pattern, remaining)
            if match:
                # Advance position
                for _ in range(len(match.group(0))):
                    self.advance()
                return Token(token_type, match.groups(), self.line, self.column)

        return None

    def tokenize(self) -> List[Token]:
        """Main tokenization loop"""
        while self.pos < len(self.text):
            self.skip_whitespace()
            self.skip_comment()

            if self.pos >= len(self.text):
                break

            char = self.peek()

            # Commands between brackets
            if char == "[":
                token = self.try_match_command()
                if token:
                    self.tokens.append(token)
                else:
                    self.error(f"Unknown command: {self.text[self.pos:self.pos+20]}...")

            # Choice options
            elif char == "-" and self.peek(1) in " \t":
                self.advance()  # Skip '-'
                self.advance()  # Skip space
                text = self.read_string().strip()
                self.tokens.append(
                    Token(TokenType.CHOICE_OPTION, text, self.line, self.column)
                )

            # Dialogue with character
            elif char.isalpha():
                start_line = self.line
                start_col = self.column

                # Try to read "Name: " or "Name (emotion): "
                name_match = re.match(
                    r"^(\w+)(?:\s*\((\w+)\))?\s*:", self.text[self.pos :]
                )

                if name_match:
                    # Advance until after the colon
                    for _ in range(len(name_match.group(0))):
                        self.advance()

                    character = name_match.group(1)
                    emotion = name_match.group(2)

                    # Read the dialogue text (including inline commands like [pause])
                    text = self.read_dialogue_text().strip()

                    self.tokens.append(
                        Token(
                            TokenType.DIALOGUE,
                            {"character": character, "emotion": emotion, "text": text},
                            start_line,
                            start_col,
                        )
                    )
                else:
                    # Plain text
                    text = self.read_string().strip()
                    if text:
                        self.tokens.append(
                            Token(TokenType.TEXT, text, start_line, start_col)
                        )

            # New line
            elif char == "\n":
                self.tokens.append(
                    Token(TokenType.NEWLINE, None, self.line, self.column)
                )
                self.advance()

            else:
                # Any other text
                text = self.read_string().strip()
                if text:
                    self.tokens.append(
                        Token(TokenType.TEXT, text, self.line, self.column)
                    )

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
