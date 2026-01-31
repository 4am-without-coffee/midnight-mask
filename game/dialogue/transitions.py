from dataclasses import dataclass
from typing import Optional, Callable, List, Tuple
from enum import Enum, auto
import math


class TransitionType(Enum):
    FADE = auto()
    FADE_IN = auto()
    FADE_OUT = auto()
    SLIDE_LEFT = auto()
    SLIDE_RIGHT = auto()
    SLIDE_UP = auto()
    SLIDE_DOWN = auto()
    FLASH = auto()
    WIPE_LEFT = auto()
    WIPE_RIGHT = auto()
    CIRCLE_OPEN = auto()
    CIRCLE_CLOSE = auto()
    PIXELATE = auto()
    BLUR = auto()
    WAIT = auto()  # Simple wait without visual effects


@dataclass
class Transition:
    """Represents a scene transition"""
    type: TransitionType
    duration: float
    color: Tuple[int, int, int, int] = (0, 0, 0, 255)
    progress: float = 0.0
    is_active: bool = False
    on_complete: Optional[Callable[[], None]] = None
    
    def start(self):
        """Starts the transition"""
        self.is_active = True
        self.progress = 0.0
    
    def update(self, dt: float) -> bool:
        """Updates the transition. Returns True if finished."""
        if not self.is_active:
            return False
        
        self.progress += dt / self.duration
        
        if self.progress >= 1.0:
            self.progress = 1.0
            self.is_active = False
            if self.on_complete:
                self.on_complete()
            return True
        
        return False
    
    def get_alpha(self) -> int:
        """Gets the current alpha value for fade transitions"""
        if self.type in (TransitionType.FADE, TransitionType.FADE_IN):
            return int(self.progress * self.color[3])
        elif self.type == TransitionType.FADE_OUT:
            return int((1.0 - self.progress) * self.color[3])
        return self.color[3]
    
    def get_offset(self, screen_width: float, screen_height: float) -> Tuple[float, float]:
        """Gets the offset for slide transitions"""
        eased = self._ease_in_out_cubic(self.progress)
        
        if self.type == TransitionType.SLIDE_LEFT:
            return (-screen_width * eased, 0)
        elif self.type == TransitionType.SLIDE_RIGHT:
            return (screen_width * eased, 0)
        elif self.type == TransitionType.SLIDE_UP:
            return (0, -screen_height * eased)
        elif self.type == TransitionType.SLIDE_DOWN:
            return (0, screen_height * eased)
        
        return (0, 0)
    
    def get_circle_radius(self, screen_width: float, screen_height: float) -> float:
        """Gets the radius for circle transitions"""
        max_radius = math.sqrt(screen_width**2 + screen_height**2) / 2
        eased = self._ease_in_out_cubic(self.progress)
        
        if self.type == TransitionType.CIRCLE_OPEN:
            return max_radius * eased
        elif self.type == TransitionType.CIRCLE_CLOSE:
            return max_radius * (1.0 - eased)
        
        return 0.0
    
    def get_wipe_position(self, screen_width: float, screen_height: float) -> float:
        """Gets the position for wipe transitions"""
        eased = self._ease_in_out_cubic(self.progress)
        
        if self.type == TransitionType.WIPE_LEFT:
            return screen_width * (1.0 - eased)
        elif self.type == TransitionType.WIPE_RIGHT:
            return screen_width * eased
        
        return 0.0
    
    def get_pixelate_factor(self) -> float:
        """Gets the pixelation factor (0.0 = sharp, 1.0 = very pixelated)"""
        return self._ease_in_out_cubic(self.progress)
    
    @staticmethod
    def _ease_in_out_cubic(t: float) -> float:
        """Easing function: ease-in-out cubic"""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    @staticmethod
    def from_string(type_str: str, duration: float, color_str: Optional[str] = None) -> 'Transition':
        """Creates a transition from a string"""
        # Parse color
        color = (0, 0, 0, 255)  # Default black
        if color_str:
            if color_str.startswith('#'):
                hex_color = color_str.lstrip('#')
                if len(hex_color) == 6:
                    color = (
                        int(hex_color[0:2], 16),
                        int(hex_color[2:4], 16),
                        int(hex_color[4:6], 16),
                        255
                    )
            elif color_str.lower() == 'white':
                color = (255, 255, 255, 255)
            elif color_str.lower() == 'black':
                color = (0, 0, 0, 255)
            elif color_str.lower() == 'red':
                color = (255, 0, 0, 255)
        
        # Map type
        type_map = {
            'fade': TransitionType.FADE,
            'fadein': TransitionType.FADE_IN,
            'fadeout': TransitionType.FADE_OUT,
            'slideleft': TransitionType.SLIDE_LEFT,
            'slideright': TransitionType.SLIDE_RIGHT,
            'slideup': TransitionType.SLIDE_UP,
            'slidedown': TransitionType.SLIDE_DOWN,
            'flash': TransitionType.FLASH,
            'wipeleft': TransitionType.WIPE_LEFT,
            'wiperight': TransitionType.WIPE_RIGHT,
            'circleopen': TransitionType.CIRCLE_OPEN,
            'circleclose': TransitionType.CIRCLE_CLOSE,
            'pixelate': TransitionType.PIXELATE,
            'blur': TransitionType.BLUR,
        }
        
        trans_type = type_map.get(type_str.lower(), TransitionType.FADE)
        return Transition(trans_type, duration, color)


class TransitionManager:
    """Manages scene transitions"""
    
    def __init__(self):
        self.active_transitions: List[Transition] = []
        self.pending_callbacks: List[Callable[[], None]] = []
    
    def add_transition(self, transition: Transition, auto_start: bool = True):
        """Adds a transition to the queue"""
        self.active_transitions.append(transition)
        if auto_start:
            transition.start()
    
    def fade_in(self, duration: float = 1.0, color: Tuple[int, int, int, int] = (0, 0, 0, 255), 
                on_complete: Optional[Callable[[], None]] = None):
        """Creates a fade in (from dark to light)"""
        trans = Transition(TransitionType.FADE_IN, duration, color, on_complete=on_complete)
        self.add_transition(trans)
    
    def fade_out(self, duration: float = 1.0, color: Tuple[int, int, int, int] = (0, 0, 0, 255),
                 on_complete: Optional[Callable[[], None]] = None):
        """Creates a fade out (from light to dark)"""
        trans = Transition(TransitionType.FADE_OUT, duration, color, on_complete=on_complete)
        self.add_transition(trans)
    
    def fade(self, duration: float = 1.0, color: Tuple[int, int, int, int] = (0, 0, 0, 255),
             on_complete: Optional[Callable[[], None]] = None):
        """Creates a complete fade (out + in)"""
        def on_fade_out_complete():
            if on_complete:
                on_complete()
            # Start fade in immediately after
            fade_in_trans = Transition(TransitionType.FADE_IN, duration, color)
            fade_in_trans.start()
            self.active_transitions.append(fade_in_trans)
        
        trans = Transition(TransitionType.FADE_OUT, duration, color, on_complete=on_fade_out_complete)
        self.add_transition(trans)
    
    def slide(self, direction: str, duration: float = 1.0,
              on_complete: Optional[Callable[[], None]] = None):
        """Creates a slide transition"""
        type_map = {
            'left': TransitionType.SLIDE_LEFT,
            'right': TransitionType.SLIDE_RIGHT,
            'up': TransitionType.SLIDE_UP,
            'down': TransitionType.SLIDE_DOWN,
        }
        trans_type = type_map.get(direction.lower(), TransitionType.SLIDE_LEFT)
        trans = Transition(trans_type, duration, on_complete=on_complete)
        self.add_transition(trans)
    
    def flash(self, duration: float = 0.3, color: Tuple[int, int, int, int] = (255, 255, 255, 255),
              on_complete: Optional[Callable[[], None]] = None):
        """Creates a flash (useful for impacts or abrupt changes)"""
        trans = Transition(TransitionType.FLASH, duration, color, on_complete=on_complete)
        self.add_transition(trans)
    
    def circle_open(self, duration: float = 1.0, on_complete: Optional[Callable[[], None]] = None):
        """Opens with a growing circle"""
        trans = Transition(TransitionType.CIRCLE_OPEN, duration, on_complete=on_complete)
        self.add_transition(trans)
    
    def circle_close(self, duration: float = 1.0, on_complete: Optional[Callable[[], None]] = None):
        """Closes with a shrinking circle"""
        trans = Transition(TransitionType.CIRCLE_CLOSE, duration, on_complete=on_complete)
        self.add_transition(trans)
    
    def update(self, dt: float):
        """Updates all active transitions"""
        completed = []
        for transition in self.active_transitions:
            if transition.update(dt):
                completed.append(transition)
        
        # Remove completed transitions
        for transition in completed:
            self.active_transitions.remove(transition)
    
    def is_transitioning(self) -> bool:
        """Returns True if there is any active transition"""
        return len(self.active_transitions) > 0
    
    def get_active_transitions(self) -> List[Transition]:
        """Gets all active transitions"""
        return self.active_transitions.copy()
    
    def clear(self):
        """Clears all transitions"""
        self.active_transitions.clear()


# Utility functions for colors
def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Converts a hex color to RGB"""
    hex_color = hex_color.lstrip('#')
    return (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16)
    )


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Converts RGB to hex"""
    return f"#{r:02x}{g:02x}{b:02x}"
