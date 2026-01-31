from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable, Any, Union
from enum import Enum, auto
import re


class TokenType(Enum):
    # Scene commands
    SCENE_CHANGE = auto()      # [scene name]
    BACKGROUND = auto()        # [bg image]
    
    # Characters
    CHARACTER_ENTER = auto()   # [enter name pos]
    CHARACTER_EXIT = auto()    # [exit name]
    CHARACTER_MOVE = auto()    # [move name pos]
    
    # Dialogue
    DIALOGUE = auto()          # Name: Text
    NARRATION = auto()         # [narrate] Text
    THOUGHT = auto()           # [think] Text
    
    # Text effects
    TEXT_SPEED = auto()        # [speed value]
    TEXT_PAUSE = auto()        # [pause seconds]
    TEXT_COLOR = auto()        # [color #hex]
    TEXT_STYLE = auto()        # [style bold|italic|shake|wave]
    TEXT_CLEAR = auto()        # [clear]
    
    # Transitions
    TRANSITION_FADE = auto()   # [fade duration color]
    TRANSITION_SLIDE = auto()  # [slide direction duration]
    TRANSITION_FLASH = auto()  # [flash duration color]
    TRANSITION_WAIT = auto()   # [wait seconds]
    
    # Options/Choices
    CHOICE_START = auto()      # [choice]
    CHOICE_OPTION = auto()     # - Option text
    CHOICE_END = auto()        # [endchoice]
    
    # Audio
    MUSIC_PLAY = auto()        # [music file loop]
    MUSIC_STOP = auto()        # [stopmusic]
    SOUND_PLAY = auto()        # [sfx file]
    
    # Variables
    VARIABLE_SET = auto()      # [set name value]
    VARIABLE_IF = auto()       # [if condition]
    VARIABLE_ELSE = auto()     # [else]
    VARIABLE_ENDIF = auto()    # [endif]
    
    # Others
    LABEL = auto()             # [label name]
    JUMP = auto()              # [jump name]
    COMMENT = auto()           # # Comment
    NEWLINE = auto()           # Explicit line break
    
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
    """Represents a processed dialogue line"""
    character: Optional[str] = None
    text: str = ""
    emotion: Optional[str] = None
    text_effects: List[Dict[str, Any]] = field(default_factory=list)
    is_narration: bool = False
    is_thought: bool = False
    

@dataclass
class SceneCommand:
    """Scene change or transition command"""
    type: str  # 'scene', 'bg', 'fade', 'slide', 'flash', 'wait'
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CharacterCommand:
    """Character-related command"""
    action: str  # 'enter', 'exit', 'move'
    name: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChoiceOption:
    """Choice option"""
    text: str
    target_label: Optional[str] = None
    condition: Optional[str] = None
    actions: List[Any] = field(default_factory=list)


@dataclass
class ParsedNode:
    """Parsed node from the script"""
    type: str
    data: Any
    line_number: int = 0


class DialogueLexer:
    """Lexer to tokenize the dialogue script"""
    
    # Regex patterns for commands
    COMMAND_PATTERNS = {
        r'\[scene\s+(\w+)\]': TokenType.SCENE_CHANGE,
        r'\[bg\s+(\S+)\]': TokenType.BACKGROUND,
        r'\[enter\s+(\w+)(?:\s+(\w+))?\]': TokenType.CHARACTER_ENTER,
        r'\[exit\s+(\w+)\]': TokenType.CHARACTER_EXIT,
        r'\[move\s+(\w+)\s+(\w+)\]': TokenType.CHARACTER_MOVE,
        r'\[narrate\]': TokenType.NARRATION,
        r'\[think\]': TokenType.THOUGHT,
        r'\[speed\s+(\d+(?:\.\d+)?)\]': TokenType.TEXT_SPEED,
        r'\[pause\s+(\d+(?:\.\d+)?)\]': TokenType.TEXT_PAUSE,
        r'\[color\s+(#[0-9a-fA-F]{6})\]': TokenType.TEXT_COLOR,
        r'\[style\s+(\w+)\]': TokenType.TEXT_STYLE,
        r'\[clear\]': TokenType.TEXT_CLEAR,
        r'\[fade\s+(\d+(?:\.\d+)?)(?:\s+(#[0-9a-fA-F]{6}|\w+))?\]': TokenType.TRANSITION_FADE,
        r'\[slide\s+(\w+)\s+(\d+(?:\.\d+)?)\]': TokenType.TRANSITION_SLIDE,
        r'\[flash\s+(\d+(?:\.\d+)?)(?:\s+(#[0-9a-fA-F]{6}|\w+))?\]': TokenType.TRANSITION_FLASH,
        r'\[wait\s+(\d+(?:\.\d+)?)\]': TokenType.TRANSITION_WAIT,
        r'\[choice\]': TokenType.CHOICE_START,
        r'\[endchoice\]': TokenType.CHOICE_END,
        r'\[music\s+(\S+)(?:\s+(true|false))?\]': TokenType.MUSIC_PLAY,
        r'\[stopmusic\]': TokenType.MUSIC_STOP,
        r'\[sfx\s+(\S+)\]': TokenType.SOUND_PLAY,
        r'\[set\s+(\w+)\s+(.+)\]': TokenType.VARIABLE_SET,
        r'\[if\s+(.+)\]': TokenType.VARIABLE_IF,
        r'\[else\]': TokenType.VARIABLE_ELSE,
        r'\[endif\]': TokenType.VARIABLE_ENDIF,
        r'\[label\s+(\w+)\]': TokenType.LABEL,
        r'\[jump\s+(\w+)\]': TokenType.JUMP,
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
        if self.pos < len(self.text) and self.text[self.pos] == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.pos += 1
    
    def peek(self, offset: int = 0) -> str:
        pos = self.pos + offset
        if pos >= len(self.text):
            return '\0'
        return self.text[pos]
    
    def skip_whitespace(self):
        while self.peek() in ' \t':
            self.advance()
    
    def skip_comment(self):
        if self.peek() == '#':
            while self.peek() not in '\n\0':
                self.advance()
    
    def read_string(self) -> str:
        """Reads text until finding a command or end of line"""
        start = self.pos
        while self.peek() not in '\n\0[':
            self.advance()
        return self.text[start:self.pos]
    
    def try_match_command(self) -> Optional[Token]:
        """Tries to match a command between brackets"""
        remaining = self.text[self.pos:]
        
        for pattern, token_type in self.COMMAND_PATTERNS.items():
            match = re.match(pattern, remaining)
            if match:
                # Advance position
                for _ in range(len(match.group(0))):
                    self.advance()
                return Token(token_type, match.groups(), self.line, self.column)
        
        return None
    
    def tokenize(self) -> List[Token]:
        while self.pos < len(self.text):
            self.skip_whitespace()
            self.skip_comment()
            
            if self.pos >= len(self.text):
                break
            
            char = self.peek()
            
            # Commands between brackets
            if char == '[':
                token = self.try_match_command()
                if token:
                    self.tokens.append(token)
                else:
                    self.error(f"Unknown command: {self.text[self.pos:self.pos+20]}...")
            
            # Choice options
            elif char == '-' and self.peek(1) in ' \t':
                self.advance()  # Skip '-'
                self.advance()  # Skip space
                text = self.read_string().strip()
                self.tokens.append(Token(TokenType.CHOICE_OPTION, text, self.line, self.column))
            
            # Dialogue with character
            elif char.isalpha():
                start_line = self.line
                start_col = self.column
                
                # Try to read "Name: " or "Name (emotion): "
                name_match = re.match(r'^(\w+)(?:\s*\((\w+)\))?\s*:', self.text[self.pos:])
                
                if name_match:
                    # Advance until after the colon
                    for _ in range(len(name_match.group(0))):
                        self.advance()
                    
                    character = name_match.group(1)
                    emotion = name_match.group(2)
                    
                    # Read the dialogue text
                    text = self.read_string().strip()
                    
                    self.tokens.append(Token(TokenType.DIALOGUE, {
                        'character': character,
                        'emotion': emotion,
                        'text': text
                    }, start_line, start_col))
                else:
                    # Plain text
                    text = self.read_string().strip()
                    if text:
                        self.tokens.append(Token(TokenType.TEXT, text, start_line, start_col))
            
            # New line
            elif char == '\n':
                self.tokens.append(Token(TokenType.NEWLINE, None, self.line, self.column))
                self.advance()
            
            else:
                # Any other text
                text = self.read_string().strip()
                if text:
                    self.tokens.append(Token(TokenType.TEXT, text, self.line, self.column))
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens


class DialogueParser:
    """Parser that converts tokens into executable nodes"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.nodes: List[ParsedNode] = []
        self.labels: Dict[str, int] = {}  # Label name -> node index
    
    def current(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF
    
    def advance(self):
        self.pos += 1
    
    def parse(self) -> List[ParsedNode]:
        while self.current().type != TokenType.EOF:
            self.parse_statement()
        
        # Second pass: resolve labels
        self._resolve_labels()
        
        return self.nodes
    
    def parse_statement(self):
        token = self.current()
        
        if token.type == TokenType.SCENE_CHANGE:
            self.nodes.append(ParsedNode('scene_change', {
                'scene_name': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.BACKGROUND:
            self.nodes.append(ParsedNode('background', {
                'image': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.CHARACTER_ENTER:
            self.nodes.append(ParsedNode('character', {
                'action': 'enter',
                'name': token.value[0],
                'position': token.value[1] if len(token.value) > 1 and token.value[1] else 'center'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.CHARACTER_EXIT:
            self.nodes.append(ParsedNode('character', {
                'action': 'exit',
                'name': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.CHARACTER_MOVE:
            self.nodes.append(ParsedNode('character', {
                'action': 'move',
                'name': token.value[0],
                'position': token.value[1]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.DIALOGUE:
            data = token.value
            self.nodes.append(ParsedNode('dialogue', DialogueLine(
                character=data['character'],
                text=data['text'],
                emotion=data['emotion'],
                is_narration=False,
                is_thought=False
            ), token.line))
            self.advance()
        
        elif token.type == TokenType.NARRATION:
            self.advance()
            # Read the next text as narration
            if self.current().type in (TokenType.TEXT, TokenType.DIALOGUE):
                text = self.current().value if self.current().type == TokenType.TEXT else self.current().value['text']
                self.nodes.append(ParsedNode('dialogue', DialogueLine(
                    character=None,
                    text=text,
                    is_narration=True
                ), token.line))
                self.advance()
        
        elif token.type == TokenType.THOUGHT:
            self.advance()
            if self.current().type in (TokenType.TEXT, TokenType.DIALOGUE):
                text = self.current().value if self.current().type == TokenType.TEXT else self.current().value['text']
                self.nodes.append(ParsedNode('dialogue', DialogueLine(
                    character=None,
                    text=text,
                    is_thought=True
                ), token.line))
                self.advance()
        
        elif token.type == TokenType.TEXT_SPEED:
            self.nodes.append(ParsedNode('text_effect', {
                'type': 'speed',
                'value': float(token.value[0])
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TEXT_PAUSE:
            self.nodes.append(ParsedNode('text_effect', {
                'type': 'pause',
                'duration': float(token.value[0])
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TEXT_COLOR:
            self.nodes.append(ParsedNode('text_effect', {
                'type': 'color',
                'value': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TEXT_STYLE:
            self.nodes.append(ParsedNode('text_effect', {
                'type': 'style',
                'value': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TEXT_CLEAR:
            self.nodes.append(ParsedNode('text_effect', {
                'type': 'clear'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TRANSITION_FADE:
            self.nodes.append(ParsedNode('transition', {
                'type': 'fade',
                'duration': float(token.value[0]),
                'color': token.value[1] if len(token.value) > 1 and token.value[1] else '#000000'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TRANSITION_SLIDE:
            self.nodes.append(ParsedNode('transition', {
                'type': 'slide',
                'direction': token.value[0],
                'duration': float(token.value[1])
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TRANSITION_FLASH:
            self.nodes.append(ParsedNode('transition', {
                'type': 'flash',
                'duration': float(token.value[0]),
                'color': token.value[1] if len(token.value) > 1 and token.value[1] else '#FFFFFF'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TRANSITION_WAIT:
            self.nodes.append(ParsedNode('wait', {
                'duration': float(token.value[0])
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.CHOICE_START:
            self.advance()
            self.parse_choice_block()
        
        elif token.type == TokenType.MUSIC_PLAY:
            loop = token.value[1].lower() == 'true' if len(token.value) > 1 and token.value[1] else False
            self.nodes.append(ParsedNode('audio', {
                'type': 'music',
                'file': token.value[0],
                'loop': loop
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.MUSIC_STOP:
            self.nodes.append(ParsedNode('audio', {
                'type': 'stop_music'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.SOUND_PLAY:
            self.nodes.append(ParsedNode('audio', {
                'type': 'sfx',
                'file': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.VARIABLE_SET:
            self.nodes.append(ParsedNode('variable', {
                'action': 'set',
                'name': token.value[0],
                'value': token.value[1]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.VARIABLE_IF:
            self.nodes.append(ParsedNode('condition', {
                'type': 'if',
                'condition': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.VARIABLE_ELSE:
            self.nodes.append(ParsedNode('condition', {
                'type': 'else'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.VARIABLE_ENDIF:
            self.nodes.append(ParsedNode('condition', {
                'type': 'endif'
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.LABEL:
            label_name = token.value[0]
            self.labels[label_name] = len(self.nodes)
            self.nodes.append(ParsedNode('label', {
                'name': label_name
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.JUMP:
            self.nodes.append(ParsedNode('jump', {
                'target': token.value[0]
            }, token.line))
            self.advance()
        
        elif token.type == TokenType.TEXT:
            # Loose text (implicit narration)
            self.nodes.append(ParsedNode('dialogue', DialogueLine(
                character=None,
                text=token.value,
                is_narration=True
            ), token.line))
            self.advance()
        
        elif token.type == TokenType.NEWLINE:
            self.advance()
        
        else:
            self.advance()
    
    def parse_choice_block(self):
        """Parses a choice block"""
        options = []
        
        while self.current().type != TokenType.CHOICE_END and self.current().type != TokenType.EOF:
            if self.current().type == TokenType.CHOICE_OPTION:
                option_text = self.current().value
                self.advance()
                
                # Collect actions associated with this option
                actions = []
                while (self.current().type not in (TokenType.CHOICE_OPTION, TokenType.CHOICE_END, TokenType.EOF)):
                    # Save current position
                    current_pos = self.pos
                    start_len = len(self.nodes)
                    
                    self.parse_statement()
                    
                    # Parsed actions are added to nodes, move them
                    if len(self.nodes) > start_len:
                        actions.extend(self.nodes[start_len:])
                        self.nodes = self.nodes[:start_len]
                
                options.append(ChoiceOption(option_text, actions=actions))
            else:
                self.advance()
        
        self.nodes.append(ParsedNode('choice', options, self.current().line))
        
        if self.current().type == TokenType.CHOICE_END:
            self.advance()
    
    def _resolve_labels(self):
        """Resolves jumps to labels"""
        for node in self.nodes:
            if node.type == 'jump':
                target = node.data['target']
                if target in self.labels:
                    node.data['target_index'] = self.labels[target]
                else:
                    raise SyntaxError(f"Label not found: {target}")


def parse_dialogue_script(script: str) -> List[ParsedNode]:
    """Main function to parse a dialogue script"""
    lexer = DialogueLexer(script)
    tokens = lexer.tokenize()
    parser = DialogueParser(tokens)
    return parser.parse()


# Usage example and supported syntax
EXAMPLE_SCRIPT = '''
# Comment: This is a script example

[scene intro]
[bg classroom_morning]
[fade 1.5 #000000]

[music ambient.mp3 true]

[label start]

# Character enters
[enter alice left]
[enter bob right]

# Basic dialogue
Alice: Good morning! How are you?

Bob (happy): I'm doing very well, thanks for asking.

# Narration
[narrate]
The sun was shining through the classroom windows.

# Protagonist's thought
[think]
I hope today will be a good day...

# Text effects
[speed 0.05]
Alice (serious): I need [pause 0.5] to tell you something important.

[color #FF0000]
[style shake]
Alice: SOMETHING TERRIBLE HAS HAPPENED!
[clear]

# Choices
[choice]
- What happened?
  [jump explain]
- I don't want to know
  [jump ignore]
- *Stay silent*
  [jump silence]
[endchoice]

[label explain]
Alice: Someone stole the exam...

[label ignore]
Alice: That's okay, I understand.
[exit alice]

[label silence]
Alice: ...
[pause 2.0]
Alice: I understand.

# Transitions
[slide left 1.0]
[scene hallway]
[bg hallway_afternoon]

# Sound effects
[sfx door_open.wav]

[flash 0.3 #FFFFFF]

# Scene change with fade
[fade 2.0]
[scene ending]
[bg sunset]
[fade 2.0 #000000]

# Variables
[set friendship 10]
[if friendship > 5]
Alice: You are a good friend.
[else]
Alice: I don't know you very well.
[endif]

[wait 3.0]

[stopmusic]
'''


if __name__ == "__main__":
    # Parser test
    try:
        nodes = parse_dialogue_script(EXAMPLE_SCRIPT)
        print(f"Parse successful: {len(nodes)} nodes")
        for i, node in enumerate(nodes[:20]):  # Show first 20
            print(f"{i}: {node.type} -> {node.data}")
    except SyntaxError as e:
        print(f"Error: {e}")
