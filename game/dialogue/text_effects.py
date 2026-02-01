from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable, Tuple
from enum import Enum, auto
import re
import math


class TextEffectType(Enum):
    """Text effect types"""
    NONE = auto()
    TYPEWRITER = auto()      # Character by character reveal
    SHAKE = auto()           # Vibration
    WAVE = auto()            # Sinusoidal wave
    RAINBOW = auto()         # Rainbow color change
    PULSE = auto()           # Scale pulse
    FADE_IN = auto()         # Gradual appearance
    GLITCH = auto()          # Glitch effect
    BLUR_IN = auto()         # Blur to sharp


@dataclass
class TextEffect:
    """Effect applicable to a text range"""
    type: TextEffectType
    start_index: int = 0
    end_index: int = 0
    params: Dict = field(default_factory=dict)
    
    # For animations
    is_active: bool = False
    progress: float = 0.0
    duration: float = 1.0


@dataclass
class TextPause:
    """Pause event at a specific character position"""
    char_position: int
    duration: float
    triggered: bool = False


@dataclass
class TextSegment:
    """Text segment with uniform style"""
    text: str
    color: Tuple[int, int, int, int] = (255, 255, 255, 255)
    bold: bool = False
    italic: bool = False
    size: float = 16.0
    effects: List[TextEffect] = field(default_factory=list)


class TextTransformer:
    """Transforms and animates text with various effects"""
    
    def __init__(self, text: str = ""):
        self.original_text = text
        self.segments: List[TextSegment] = []
        self.current_text = ""
        self.visible_chars = 0
        self.typewriter_speed = 0.05  # seconds per character
        self.typewriter_timer = 0.0
        self.is_typing = False
        self.on_complete: Optional[Callable[[], None]] = None
        
        # Global effects
        self.global_effects: List[TextEffect] = []
        self.time = 0.0
        
        # Pause events
        self.pauses: List[TextPause] = []
        self.current_pause: Optional[TextPause] = None
        self.pause_timer = 0.0
        
        # Parse initial text
        if text:
            self.parse_text(text)
    
    def parse_text(self, text: str) -> List[TextSegment]:
        """Parses text with formatting tags [color #hex], [bold], [italic], [pause], etc."""
        self.original_text = text
        self.segments = []
        self.pauses = []
        
        # Patterns for inline tags
        patterns = [
            (r'\[color\s+(#[0-9a-fA-F]{6})\]', 'color'),
            (r'\[bold\]', 'bold'),
            (r'\[/bold\]', '/bold'),
            (r'\[italic\]', 'italic'),
            (r'\[/italic\]', '/italic'),
            (r'\[size\s+(\d+)\]', 'size'),
            (r'\[shake\]', 'shake'),
            (r'\[/shake\]', '/shake'),
            (r'\[wave\]', 'wave'),
            (r'\[/wave\]', '/wave'),
            (r'\[rainbow\]', 'rainbow'),
            (r'\[/rainbow\]', '/rainbow'),
            (r'\[pause\s+(\d+(?:\.\d+)?)\]', 'pause'),
        ]
        
        current_segment = TextSegment("")
        current_pos = 0
        visible_char_count = 0
        
        while current_pos < len(text):
            matched = False
            
            for pattern, tag_type in patterns:
                match = re.match(pattern, text[current_pos:])
                if match:
                    # Save current segment if it has content
                    if current_segment.text:
                        visible_char_count += len(current_segment.text)
                        self.segments.append(current_segment)
                    
                    if tag_type == 'color':
                        current_segment = TextSegment("", color=self._hex_to_rgba(match.group(1)))
                    elif tag_type == 'bold':
                        current_segment = TextSegment("", bold=True)
                    elif tag_type == '/bold':
                        current_segment = TextSegment("", bold=False)
                    elif tag_type == 'italic':
                        current_segment = TextSegment("", italic=True)
                    elif tag_type == '/italic':
                        current_segment = TextSegment("", italic=False)
                    elif tag_type == 'size':
                        current_segment = TextSegment("", size=float(match.group(1)))
                    elif tag_type == 'shake':
                        effect = TextEffect(TextEffectType.SHAKE)
                        current_segment.effects.append(effect)
                    elif tag_type == 'wave':
                        effect = TextEffect(TextEffectType.WAVE)
                        current_segment.effects.append(effect)
                    elif tag_type == 'rainbow':
                        effect = TextEffect(TextEffectType.RAINBOW)
                        current_segment.effects.append(effect)
                    elif tag_type == 'pause':
                        # Add pause at current visible character position
                        pause_duration = float(match.group(1))
                        self.pauses.append(TextPause(
                            char_position=visible_char_count,
                            duration=pause_duration
                        ))
                        # Don't create a new segment, just skip the tag
                        current_segment = TextSegment("", 
                            color=current_segment.color,
                            bold=current_segment.bold,
                            italic=current_segment.italic,
                            size=current_segment.size
                        )
                    
                    current_pos += len(match.group(0))
                    matched = True
                    break
            
            if not matched:
                current_segment.text += text[current_pos]
                current_pos += 1
        
        # Add last segment
        if current_segment.text:
            self.segments.append(current_segment)
        
        # Sort pauses by position
        self.pauses.sort(key=lambda p: p.char_position)
        
        return self.segments
    
    def start_typewriter(self, speed: Optional[float] = None, on_complete: Optional[Callable[[], None]] = None):
        """Starts the typewriter effect"""
        if speed is not None:
            self.typewriter_speed = speed
        self.visible_chars = 0
        self.typewriter_timer = 0.0
        self.is_typing = True
        self.on_complete = on_complete
    
    def skip_typewriter(self):
        """Skips the typewriter effect and shows all text"""
        total_chars = sum(len(seg.text) for seg in self.segments)
        self.visible_chars = total_chars
        self.is_typing = False
        if self.on_complete:
            self.on_complete()
    
    def update(self, dt: float):
        """Updates text animations"""
        self.time += dt
        
        # Update typewriter
        if self.is_typing:
            # Check if we're in a pause
            if self.current_pause is not None:
                self.pause_timer += dt
                if self.pause_timer >= self.current_pause.duration:
                    # Pause finished, resume typing
                    self.current_pause.triggered = True
                    self.current_pause = None
                    self.pause_timer = 0.0
                else:
                    # Still pausing, don't advance
                    return
            
            # Check if we need to start a pause
            for pause in self.pauses:
                if not pause.triggered and pause.char_position == self.visible_chars:
                    self.current_pause = pause
                    return
            
            self.typewriter_timer += dt
            
            while self.typewriter_timer >= self.typewriter_speed:
                self.typewriter_timer -= self.typewriter_speed
                self.visible_chars += 1
                
                # Check if we hit a pause at this new position
                for pause in self.pauses:
                    if not pause.triggered and pause.char_position == self.visible_chars:
                        self.current_pause = pause
                        return
                
                # Check if finished
                total_chars = sum(len(seg.text) for seg in self.segments)
                if self.visible_chars >= total_chars:
                    self.visible_chars = total_chars
                    self.is_typing = False
                    if self.on_complete:
                        self.on_complete()
                    break
        
        # Update effects
        for segment in self.segments:
            for effect in segment.effects:
                if effect.is_active:
                    effect.progress += dt / effect.duration
                    if effect.progress >= 1.0:
                        effect.progress = 1.0
                        effect.is_active = False
    
    def get_visible_text(self) -> str:
        """Gets the visible text according to typewriter progress (without tags)"""
        if not self.is_typing:
            # Return full text without tags when complete
            result = ""
            for segment in self.segments:
                result += segment.text
            return result
        
        result = ""
        chars_remaining = self.visible_chars
        
        for segment in self.segments:
            if chars_remaining <= 0:
                break
            
            segment_text = segment.text[:chars_remaining]
            result += segment_text
            chars_remaining -= len(segment_text)
        
        return result
    
    def get_render_segments(self) -> List[Tuple[str, TextSegment, int]]:
        """
        Gets segments ready for rendering.
        Returns: [(visible_text, segment, offset), ...]
        """
        segments = []
        chars_remaining = self.visible_chars if self.is_typing else float('inf')
        total_offset = 0
        
        for segment in self.segments:
            if chars_remaining <= 0:
                break
            
            visible_len = min(len(segment.text), int(chars_remaining))
            visible_text = segment.text[:visible_len]
            
            if visible_text:
                segments.append((visible_text, segment, total_offset))
            
            chars_remaining -= visible_len
            total_offset += len(segment.text)
        
        return segments
    
    def apply_shake(self, char_index: int, base_x: float, base_y: float, intensity: float = 2.0) -> Tuple[float, float]:
        """Applies shake effect to a character"""
        import random
        seed = int(self.time * 20) + char_index
        random.seed(seed)
        offset_x = random.uniform(-intensity, intensity)
        offset_y = random.uniform(-intensity, intensity)
        return base_x + offset_x, base_y + offset_y
    
    def apply_wave(self, char_index: int, base_x: float, base_y: float, 
                   amplitude: float = 3.0, frequency: float = 0.1) -> Tuple[float, float]:
        """Applies wave effect to a character"""
        offset_y = math.sin(self.time * 5 + char_index * frequency) * amplitude
        return base_x, base_y + offset_y
    
    def apply_rainbow(self, char_index: int, time_offset: float = 0.0) -> Tuple[int, int, int, int]:
        """Generates rainbow color for a character"""
        hue = (self.time * 0.5 + char_index * 0.1 + time_offset) % 1.0
        r, g, b = self._hsv_to_rgb(hue, 1.0, 1.0)
        return (int(r * 255), int(g * 255), int(b * 255), 255)
    
    def apply_pulse(self, time_offset: float = 0.0) -> float:
        """Generates scale factor for pulse effect"""
        return 1.0 + math.sin(self.time * 3 + time_offset) * 0.1
    
    @staticmethod
    def _hex_to_rgba(hex_color: str) -> Tuple[int, int, int, int]:
        """Converts hex to RGBA"""
        hex_color = hex_color.lstrip('#')
        return (
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16),
            255
        )
    
    @staticmethod
    def _hsv_to_rgb(h: float, s: float, v: float) -> Tuple[float, float, float]:
        """Converts HSV to RGB"""
        if s == 0.0:
            return (v, v, v)
        
        i = int(h * 6)
        f = (h * 6) - i
        p = v * (1.0 - s)
        q = v * (1.0 - s * f)
        t = v * (1.0 - s * (1.0 - f))
        
        i = i % 6
        
        if i == 0:
            return (v, t, p)
        elif i == 1:
            return (q, v, p)
        elif i == 2:
            return (p, v, t)
        elif i == 3:
            return (p, q, v)
        elif i == 4:
            return (t, p, v)
        else:
            return (v, p, q)


class MultilineTextFormatter:
    """Formats multiline text with word wrap"""
    
    def __init__(self, max_width: float = 800, font_size: float = 16.0, line_height: float = 1.5):
        self.max_width = max_width
        self.font_size = font_size
        self.line_height = line_height
        self.lines: List[str] = []
    
    def format_text(self, text: str, char_width: Optional[float] = None) -> List[str]:
        """
        Formats text into multiple lines.
        If char_width is None, uses an approximation.
        """
        if char_width is None:
            char_width = self.font_size * 0.6  # Approximation
        
        max_chars_per_line = int(self.max_width / char_width)
        
        self.lines = []
        words = text.split(' ')
        current_line = ""
        
        for word in words:
            # Handle explicit line breaks
            if '\n' in word:
                parts = word.split('\n')
                for i, part in enumerate(parts):
                    if i > 0:
                        # Explicit line break
                        self.lines.append(current_line)
                        current_line = part
                    else:
                        test_line = current_line + " " + part if current_line else part
                        if len(test_line) <= max_chars_per_line:
                            current_line = test_line
                        else:
                            self.lines.append(current_line)
                            current_line = part
            else:
                test_line = current_line + " " + word if current_line else word
                if len(test_line) <= max_chars_per_line:
                    current_line = test_line
                else:
                    self.lines.append(current_line)
                    current_line = word
        
        if current_line:
            self.lines.append(current_line)
        
        return self.lines
    
    def get_line_count(self) -> int:
        """Gets the number of lines"""
        return len(self.lines)
    
    def get_total_height(self) -> float:
        """Gets the total height of the formatted text"""
        return len(self.lines) * self.font_size * self.line_height


class DialogueTextRenderer:
    """Dialogue text renderer with support for effects"""
    
    def __init__(self, x: float, y: float, width: float, height: float):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        self.transformer = TextTransformer()
        self.formatter = MultilineTextFormatter(max_width=width - 40)
        
        # State
        self.current_speaker: Optional[str] = None
        self.is_waiting_for_input = False
        self.can_skip = True
    
    def set_text(self, text: str, speaker: Optional[str] = None, 
                 typewriter: bool = True, speed: float = 0.05):
        """Sets new text to display"""
        self.current_speaker = speaker
        self.transformer.parse_text(text)
        self.formatter.format_text(text)
        
        if typewriter:
            self.transformer.start_typewriter(speed)
        else:
            self.transformer.skip_typewriter()
    
    def update(self, dt: float):
        """Updates the text state"""
        self.transformer.update(dt)
        
        # Check if finished typing (but not during a pause)
        if not self.transformer.is_typing and self.transformer.current_pause is None:
            self.is_waiting_for_input = True
    
    def on_input(self) -> bool:
        """Handles user input (click/space). Returns True if advanced."""
        if self.transformer.is_typing:
            # If typing, skip animation
            self.transformer.skip_typewriter()
            return True
        elif self.is_waiting_for_input:
            # If waiting, signal to continue
            self.is_waiting_for_input = False
            return True
        
        return False
    
    def is_complete(self) -> bool:
        """Returns True if the text is completely displayed"""
        return not self.transformer.is_typing and not self.is_waiting_for_input
