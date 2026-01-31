"""
Dialogue System Parsers - Lexer and Parser for dialogue scripts
"""

from game.dialogue.parsers.lexer import DialogueLexer
from game.dialogue.parsers.parser import DialogueParser


def parse_dialogue_script(script: str):
    """Parse a dialogue script into nodes"""
    from game.dialogue.core.models import ParsedNode
    lexer = DialogueLexer(script)
    tokens = lexer.tokenize()
    parser = DialogueParser(tokens)
    return parser.parse()


__all__ = [
    'DialogueLexer',
    'DialogueParser',
    'parse_dialogue_script',
]
