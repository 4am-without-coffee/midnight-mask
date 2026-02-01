"""
Dialogue Script Parser - Converts tokens into executable nodes.
Follows Single Responsibility Principle (SRP) - only handles parsing logic.
"""

from typing import List, Dict, Optional

from game.dialogue.core.models import (
    Token,
    TokenType,
    ParsedNode,
    DialogueLine,
    ChoiceOption,
)


class DialogueParser:
    """
    Parser that converts tokens into executable nodes.

    Responsible for:
    - Interpreting token sequences
    - Building the AST (Abstract Syntax Tree)
    - Resolving labels and jumps
    """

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

    def parse(self) -> tuple[List[ParsedNode], Dict[str, int]]:
        """Main parsing loop - returns (nodes, labels)"""
        while self.current().type != TokenType.EOF:
            self.parse_statement()
        
        # Resolve label references after all nodes are parsed
        self._resolve_labels()
        
        return self.nodes, self.labels

    def parse_statement(self):
        """Parse a single statement based on current token"""
        token = self.current()

        # Scene commands
        if token.type == TokenType.SCENE_CHANGE:
            self._parse_scene_change(token)
        elif token.type == TokenType.BACKGROUND:
            self._parse_background(token)

        # Character commands
        elif token.type == TokenType.CHARACTER_ENTER:
            self._parse_character_enter(token)
        elif token.type == TokenType.CHARACTER_EXIT:
            self._parse_character_exit(token)
        elif token.type == TokenType.CHARACTER_MOVE:
            self._parse_character_move(token)
        elif token.type == TokenType.CHARACTER_FLIP_H:
            self._parse_character_flip_h(token)
        elif token.type == TokenType.CHARACTER_FLIP_W:
            self._parse_character_flip_w(token)
        elif token.type == TokenType.CHARACTER_BOUNCE_START:
            self._parse_character_bounce_start(token)
        elif token.type == TokenType.CHARACTER_BOUNCE_STOP:
            self._parse_character_bounce_stop(token)

        # Effects
        elif token.type == TokenType.SHAKE_CAMERA:
            self._parse_shake_camera(token)
        elif token.type == TokenType.SHAKE_STOP:
            self._parse_shake_stop(token)
        elif token.type == TokenType.PULSE_START:
            self._parse_pulse_start(token)
        elif token.type == TokenType.PULSE_STOP:
            self._parse_pulse_stop(token)
        elif token.type == TokenType.ANIMATE:
            self._parse_animate(token)
        elif token.type == TokenType.STOP_ANIMATE:
            self._parse_stop_animate(token)
        elif token.type == TokenType.FLASH_SCREEN:
            self._parse_flash_screen(token)

        # Dialogue
        elif token.type == TokenType.DIALOGUE:
            self._parse_dialogue(token)
        elif token.type == TokenType.NARRATION:
            self._parse_narration()
        elif token.type == TokenType.THOUGHT:
            self._parse_thought()

        # Text effects
        elif token.type == TokenType.TEXT_SPEED:
            self._parse_text_speed(token)
        elif token.type == TokenType.TEXT_PAUSE:
            # FIX: [pause] should create a wait node, not a text_effect node
            self._parse_pause(token)
        elif token.type == TokenType.TEXT_COLOR:
            self._parse_text_color(token)
        elif token.type == TokenType.TEXT_STYLE:
            self._parse_text_style(token)
        elif token.type == TokenType.TEXT_CLEAR:
            self._parse_text_clear(token)

        # Transitions
        elif token.type == TokenType.TRANSITION_FADE:
            self._parse_fade(token)
        elif token.type == TokenType.TRANSITION_SLIDE:
            self._parse_slide(token)
        elif token.type == TokenType.TRANSITION_FLASH:
            self._parse_flash(token)
        elif token.type == TokenType.TRANSITION_WAIT:
            self._parse_wait(token)

        # Choices
        elif token.type == TokenType.CHOICE_START:
            # Extract optional timer from token
            timer = float(token.value[0]) if token.value and token.value[0] else None
            self.advance()
            self._parse_choice_block(timer)

        # Audio
        elif token.type == TokenType.MUSIC_PLAY:
            self._parse_music_play(token)
        elif token.type == TokenType.MUSIC_STOP:
            self._parse_music_stop(token)
        elif token.type == TokenType.SOUND_PLAY:
            self._parse_sound_play(token)

        # Background
        elif token.type == TokenType.BG_FLIP_H:
            self._parse_bg_flip_h(token)
        elif token.type == TokenType.BG_FLIP_W:
            self._parse_bg_flip_w(token)

        # Variables
        elif token.type == TokenType.VARIABLE_SET:
            self._parse_variable_set(token)
        elif token.type == TokenType.VARIABLE_GET:
            self._parse_variable_get(token)
        elif token.type == TokenType.VARIABLE_IF:
            self._parse_variable_if(token)
        elif token.type == TokenType.VARIABLE_ELSE:
            self._parse_variable_else(token)
        elif token.type == TokenType.VARIABLE_ENDIF:
            self._parse_variable_endif(token)

        # Labels and jumps
        elif token.type == TokenType.LABEL:
            self._parse_label(token)
        elif token.type == TokenType.JUMP:
            self._parse_jump(token)

        # Cinematic text
        elif token.type == TokenType.CINEMATIC_START:
            self._parse_cinematic_start(token)
        elif token.type == TokenType.CINEMATIC_END:
            self._parse_cinematic_end(token)

        # Camera
        elif token.type == TokenType.CAMERA_MOVE:
            self._parse_camera_move(token)
        elif token.type == TokenType.CAMERA_ZOOM:
            self._parse_camera_zoom(token)
        elif token.type == TokenType.CAMERA_RESET:
            self._parse_camera_reset(token)

        # Shaders
        elif token.type == TokenType.SHADER_LOAD:
            self._parse_shader_load(token)
        elif token.type == TokenType.SHADER_OFF:
            self._parse_shader_off(token)
        elif token.type == TokenType.SHADER_SET:
            self._parse_shader_set(token)
        elif token.type == TokenType.MINIGAME:
            self._parse_minigame(token)

        # Text
        elif token.type == TokenType.TEXT:
            self._parse_implicit_narration(token)
        elif token.type == TokenType.NEWLINE:
            self.advance()
        else:
            self.advance()

    # Scene commands
    def _parse_scene_change(self, token: Token):
        self.nodes.append(
            ParsedNode("scene_change", {"scene_name": token.value[0]}, token.line)
        )
        self.advance()

    def _parse_background(self, token: Token):
        self.nodes.append(
            ParsedNode("background", {"image": token.value[0]}, token.line)
        )
        self.advance()

    def _parse_minigame(self, token: Token):
        """Parse [minigame ...] command"""
        name, difficulty, success, failure = token.value
        self.nodes.append(
            ParsedNode(
                "minigame",
                {
                    "name": name,
                    "difficulty": difficulty or "TENSE",
                    "success": success,
                    "failure": failure,
                },
                token.line,
            )
        )
        self.advance()

    # Character commands
    def _parse_character_enter(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "character",
                {
                    "action": "enter",
                    "name": token.value[0],
                    "position": (
                        token.value[1]
                        if len(token.value) > 1 and token.value[1]
                        else "center"
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_character_exit(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "character", {"action": "exit", "name": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_character_move(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "character",
                {"action": "move", "name": token.value[0], "position": token.value[1]},
                token.line,
            )
        )
        self.advance()

    def _parse_character_flip_h(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "character", {"action": "flip_h", "name": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_character_flip_w(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "character", {"action": "flip_w", "name": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_character_bounce_start(self, token: Token):
        # token.value[0] is the character name
        # token.value[1] is the optional duration (float)
        duration = (
            float(token.value[1]) if len(token.value) > 1 and token.value[1] else None
        )
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "bounce_start",
                    "target": token.value[0],
                    "duration": duration,  # None means infinite/until bounce_stop
                },
                token.line,
            )
        )
        self.advance()

    def _parse_character_bounce_stop(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "effect",
                {"action": "bounce_stop", "target": token.value[0]},
                token.line,
            )
        )
        self.advance()

    def _parse_shake_camera(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "shake",
                    "intensity": float(token.value[0]),
                    "duration": (
                        float(token.value[1])
                        if len(token.value) > 1 and token.value[1]
                        else 0.5
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_shake_stop(self, token: Token):
        self.nodes.append(ParsedNode("effect", {"action": "shake_stop"}, token.line))
        self.advance()

    def _parse_pulse_start(self, token: Token):
        # token.value[0] is the character name
        # token.value[1] is the optional duration (float)
        duration = (
            float(token.value[1]) if len(token.value) > 1 and token.value[1] else None
        )
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "pulse_start",
                    "target": token.value[0],
                    "duration": duration,  # None means use default
                },
                token.line,
            )
        )
        self.advance()

    def _parse_pulse_stop(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "effect", {"action": "pulse_stop", "target": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_animate(self, token: Token):
        """Parse [animate name frame_width frame_height total_frames [frame_duration] [loop]]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "animate",
                    "target": values[0],
                    "frame_width": int(values[1]),
                    "frame_height": int(values[2]),
                    "total_frames": int(values[3]),
                    "frame_duration": (
                        float(values[4]) if len(values) > 4 and values[4] else 0.1
                    ),
                    "loop": (
                        values[5].lower() == "true"
                        if len(values) > 5 and values[5]
                        else True
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_stop_animate(self, token: Token):
        """Parse [stop_animate name]"""
        self.nodes.append(
            ParsedNode(
                "effect",
                {"action": "stop_animate", "target": token.value[0]},
                token.line,
            )
        )
        self.advance()

    def _parse_flash_screen(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "flash",
                    "duration": float(token.value[0]),
                    "color": (
                        token.value[1]
                        if len(token.value) > 1 and token.value[1]
                        else "#FFFFFF"
                    ),
                },
                token.line,
            )
        )
        self.advance()

    # Dialogue
    def _parse_dialogue(self, token: Token):
        data = token.value
        self.nodes.append(
            ParsedNode(
                "dialogue",
                DialogueLine(
                    character=data["character"],
                    text=data["text"],
                    emotion=data["emotion"],
                    is_narration=False,
                    is_thought=False,
                ),
                token.line,
            )
        )
        self.advance()

    def _parse_narration(self):
        self.advance()
        if self.current().type in (TokenType.TEXT, TokenType.DIALOGUE):
            text = (
                self.current().value
                if self.current().type == TokenType.TEXT
                else self.current().value["text"]
            )
            self.nodes.append(
                ParsedNode(
                    "dialogue",
                    DialogueLine(character=None, text=text, is_narration=True),
                    self.current().line,
                )
            )
            self.advance()

    def _parse_thought(self):
        self.advance()
        if self.current().type in (TokenType.TEXT, TokenType.DIALOGUE):
            text = (
                self.current().value
                if self.current().type == TokenType.TEXT
                else self.current().value["text"]
            )
            self.nodes.append(
                ParsedNode(
                    "dialogue",
                    DialogueLine(character=None, text=text, is_thought=True),
                    self.current().line,
                )
            )
            self.advance()

    # Text effects
    def _parse_text_speed(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "text_effect",
                {"type": "speed", "value": float(token.value[0])},
                token.line,
            )
        )
        self.advance()

    def _parse_pause(self, token: Token):
        """Parse [pause] command - creates a wait node"""
        self.nodes.append(
            ParsedNode("wait", {"duration": float(token.value[0])}, token.line)
        )
        self.advance()

    def _parse_text_color(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "text_effect", {"type": "color", "value": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_text_style(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "text_effect", {"type": "style", "value": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_text_clear(self, token: Token):
        self.nodes.append(ParsedNode("text_effect", {"type": "clear"}, token.line))
        self.advance()

    # Transitions
    def _parse_fade(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "transition",
                {
                    "type": "fade",
                    "duration": float(token.value[0]),
                    "color": (
                        token.value[1]
                        if len(token.value) > 1 and token.value[1]
                        else "#000000"
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_slide(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "transition",
                {
                    "type": "slide",
                    "direction": token.value[0],
                    "duration": float(token.value[1]),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_flash(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "transition",
                {
                    "type": "flash",
                    "duration": float(token.value[0]),
                    "color": (
                        token.value[1]
                        if len(token.value) > 1 and token.value[1]
                        else "#FFFFFF"
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_wait(self, token: Token):
        self.nodes.append(
            ParsedNode("wait", {"duration": float(token.value[0])}, token.line)
        )
        self.advance()

    # Choices
    def _parse_choice_block(self, timer: Optional[float] = None):
        """Parse a choice block"""
        options = []
        # Store timer for this choice (None = no timer)
        choice_data = {"options": options, "timer": timer}

        while (
            self.current().type != TokenType.CHOICE_END
            and self.current().type != TokenType.EOF
        ):
            if self.current().type == TokenType.CHOICE_OPTION:
                option_text = self.current().value
                self.advance()

                # Collect actions associated with this option
                actions = []
                while self.current().type not in (
                    TokenType.CHOICE_OPTION,
                    TokenType.CHOICE_END,
                    TokenType.EOF,
                ):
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

        self.nodes.append(ParsedNode("choice", choice_data, self.current().line))

        if self.current().type == TokenType.CHOICE_END:
            self.advance()

    # Audio
    def _parse_music_play(self, token: Token):
        loop = (
            token.value[1].lower() == "true"
            if len(token.value) > 1 and token.value[1]
            else False
        )
        self.nodes.append(
            ParsedNode(
                "audio",
                {"type": "music", "file": token.value[0], "loop": loop},
                token.line,
            )
        )
        self.advance()

    def _parse_music_stop(self, token: Token):
        self.nodes.append(ParsedNode("audio", {"type": "stop_music"}, token.line))
        self.advance()

    def _parse_sound_play(self, token: Token):
        self.nodes.append(
            ParsedNode("audio", {"type": "sfx", "file": token.value[0]}, token.line)
        )
        self.advance()

    # Background
    def _parse_bg_flip_h(self, token: Token):
        self.nodes.append(ParsedNode("effect", {"action": "bg_flip_h"}, token.line))
        self.advance()

    def _parse_bg_flip_w(self, token: Token):
        self.nodes.append(ParsedNode("effect", {"action": "bg_flip_w"}, token.line))
        self.advance()

    # Variables
    def _parse_variable_set(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "variable",
                {"action": "set", "name": token.value[0], "value": token.value[1]},
                token.line,
            )
        )
        self.advance()

    def _parse_variable_get(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "variable", {"action": "get", "name": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_variable_if(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "condition", {"type": "if", "condition": token.value[0]}, token.line
            )
        )
        self.advance()

    def _parse_variable_else(self, token: Token):
        self.nodes.append(ParsedNode("condition", {"type": "else"}, token.line))
        self.advance()

    def _parse_variable_endif(self, token: Token):
        self.nodes.append(ParsedNode("condition", {"type": "endif"}, token.line))
        self.advance()

    # Labels and jumps
    def _parse_label(self, token: Token):
        label_name = token.value[0]
        self.labels[label_name] = len(self.nodes)
        self.nodes.append(ParsedNode("label", {"name": label_name}, token.line))
        self.advance()

    def _parse_jump(self, token: Token):
        self.nodes.append(ParsedNode("jump", {"target": token.value[0]}, token.line))
        self.advance()

    # Implicit narration
    def _parse_implicit_narration(self, token: Token):
        self.nodes.append(
            ParsedNode(
                "dialogue",
                DialogueLine(character=None, text=token.value, is_narration=True),
                token.line,
            )
        )
        self.advance()

    # Cinematic text
    def _parse_cinematic_start(self, token: Token):
        self.nodes.append(ParsedNode("cinematic", {"action": "start"}, token.line))
        self.advance()

    def _parse_cinematic_end(self, token: Token):
        self.nodes.append(ParsedNode("cinematic", {"action": "end"}, token.line))
        self.advance()

    # Camera commands
    def _parse_camera_move(self, token: Token):
        """Parse [camera_move x y [duration]]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "camera_move",
                    "x": float(values[0]),
                    "y": float(values[1]),
                    "duration": (
                        float(values[2]) if len(values) > 2 and values[2] else 1.0
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_camera_zoom(self, token: Token):
        """Parse [camera_zoom zoom [duration]]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "camera_zoom",
                    "zoom": float(values[0]),
                    "duration": (
                        float(values[1]) if len(values) > 1 and values[1] else 1.0
                    ),
                },
                token.line,
            )
        )
        self.advance()

    def _parse_camera_reset(self, token: Token):
        """Parse [camera_reset [duration]]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "camera_reset",
                    "duration": (
                        float(values[0]) if len(values) > 0 and values[0] else 1.0
                    ),
                },
                token.line,
            )
        )
        self.advance()

    # Shader commands
    def _parse_shader_load(self, token: Token):
        """Parse [shader <type> <name> [extra_params]]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "shader_load",
                    "shader_type": values[0],  # blur, grayscale, sepia, etc.
                    "name": values[1],
                    "params": values[2] if len(values) > 2 and values[2] else "",
                },
                token.line,
            )
        )
        self.advance()

    def _parse_shader_off(self, token: Token):
        """Parse [shader_off <type>]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect", {"action": "shader_off", "shader_type": values[0]}, token.line
            )
        )
        self.advance()

    def _parse_shader_set(self, token: Token):
        """Parse [shader_set <type> <uniform> <value>]"""
        values = token.value
        self.nodes.append(
            ParsedNode(
                "effect",
                {
                    "action": "shader_set",
                    "shader_type": values[0],
                    "uniform": values[1],
                    "value": values[2],
                },
                token.line,
            )
        )
        self.advance()

    def _resolve_labels(self):
        """Resolve jumps to labels"""
        # Resolve jumps in main nodes
        for node in self.nodes:
            if node.type == "jump":
                self._resolve_jump(node)
            elif node.type == "choice":
                # Resolve jumps in choice actions
                # Handle both old format (list) and new format (dict with 'options')
                if isinstance(node.data, dict):
                    options = node.data.get("options", [])
                else:
                    options = node.data

                for option in options:
                    for action in option.actions:
                        if action.type == "jump":
                            self._resolve_jump(action)

    def _resolve_jump(self, node: ParsedNode):
        """Resolve a single jump node"""
        target = node.data["target"]
        if target in self.labels:
            node.data["target_index"] = self.labels[target]
        else:
            raise SyntaxError(f"Label not found: {target}")
