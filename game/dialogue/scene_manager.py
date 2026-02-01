from dataclasses import dataclass, field
from typing import Optional, List, Dict, Callable, Any, Tuple
from enum import Enum, auto


class SceneLayer(Enum):
    """Scene layers ordered by depth"""
    BACKGROUND = 0      # Static background
    PARALLAX_BACK = 1   # Parallax background
    CHARACTERS_BACK = 2 # Background characters
    CHARACTERS_MAIN = 3 # Main characters
    CHARACTERS_FRONT = 4 # Foreground characters
    FOREGROUND = 5      # Foreground elements
    UI = 6              # User interface
    OVERLAY = 7         # Overlay effects (vignette, etc)


@dataclass
class CharacterPosition:
    """Character position in the scene"""
    x: float = 0.5  # 0.0 to 1.0 (screen percentage)
    y: float = 0.5
    scale: float = 1.0
    opacity: float = 1.0
    
    # For animations
    target_x: Optional[float] = None
    target_y: Optional[float] = None
    target_scale: Optional[float] = None
    target_opacity: Optional[float] = None
    animation_speed: float = 5.0


@dataclass
class SceneCharacter:
    """Character present in the scene"""
    name: str
    sprite: str  # File/image name
    emotion: str = "neutral"
    position: CharacterPosition = field(default_factory=lambda: CharacterPosition())
    is_visible: bool = True
    layer: SceneLayer = SceneLayer.CHARACTERS_MAIN
    flip_h: bool = False  # Horizontal flip
    flip_w: bool = False  # Vertical flip
    
    # Sprite animation state (optional)
    frame_width: int = 0           # Width of a single frame (0 = use full texture)
    frame_height: int = 0          # Height of a single frame (0 = use full texture)
    current_frame: int = 0         # Current animation frame
    total_frames: int = 1          # Total number of frames
    animation_timer: float = 0.0   # Time accumulator for animation
    frame_duration: float = 0.1    # Seconds per frame
    is_animating: bool = False     # Whether animation is playing
    loop_animation: bool = True    # Whether to loop the animation
    
    def set_emotion(self, emotion: str):
        """Changes the character's emotion"""
        self.emotion = emotion
        # Here the sprite could be changed based on emotion
    
    def move_to(self, x: float, y: float, duration: float = 1.0):
        """Moves the character to a new position"""
        self.position.target_x = x
        self.position.target_y = y
        self.position.animation_speed = 1.0 / duration if duration > 0 else 100.0
    
    def fade_to(self, opacity: float, duration: float = 1.0):
        """Changes the character's opacity"""
        self.position.target_opacity = opacity
        self.position.animation_speed = 1.0 / duration if duration > 0 else 100.0
    
    def scale_to(self, scale: float, duration: float = 1.0):
        """Changes the character's scale"""
        self.position.target_scale = scale
        self.position.animation_speed = 1.0 / duration if duration > 0 else 100.0

    def set_flip_h(self, flip: bool = True):
        """Sets horizontal flip"""
        self.flip_h = flip

    def set_flip_w(self, flip: bool = True):
        """Sets vertical flip"""
        self.flip_w = flip

    def update(self, dt: float):
        """Updates character animations"""
        pos = self.position
        speed = pos.animation_speed * dt
        
        # Interpolate X position
        if pos.target_x is not None:
            diff = pos.target_x - pos.x
            if abs(diff) < 0.001:
                pos.x = pos.target_x
                pos.target_x = None
            else:
                pos.x += diff * speed
        
        # Interpolate Y position
        if pos.target_y is not None:
            diff = pos.target_y - pos.y
            if abs(diff) < 0.001:
                pos.y = pos.target_y
                pos.target_y = None
            else:
                pos.y += diff * speed
        
        # Interpolate scale
        if pos.target_scale is not None:
            diff = pos.target_scale - pos.scale
            if abs(diff) < 0.001:
                pos.scale = pos.target_scale
                pos.target_scale = None
            else:
                pos.scale += diff * speed
        
        # Interpolate opacity
        if pos.target_opacity is not None:
            diff = pos.target_opacity - pos.opacity
            if abs(diff) < 0.001:
                pos.opacity = pos.target_opacity
                pos.target_opacity = None
            else:
                pos.opacity += diff * speed
        
        # Update sprite animation
        if self.is_animating and self.total_frames > 1:
            self.animation_timer += dt
            if self.animation_timer >= self.frame_duration:
                frames_to_advance = int(self.animation_timer / self.frame_duration)
                self.animation_timer -= self.frame_duration * frames_to_advance
                
                self.current_frame += frames_to_advance
                
                if self.current_frame >= self.total_frames:
                    if self.loop_animation:
                        self.current_frame = self.current_frame % self.total_frames
                    else:
                        self.current_frame = self.total_frames - 1
                        self.is_animating = False
    
    def start_animation(self):
        """Start sprite animation"""
        self.is_animating = True
    
    def stop_animation(self):
        """Stop sprite animation"""
        self.is_animating = False
        self.current_frame = 0
        self.animation_timer = 0.0
    
    def set_animation(self, frame_width: int, frame_height: int, total_frames: int, 
                     frame_duration: float = 0.1, loop: bool = True):
        """Configure sprite animation"""
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.total_frames = total_frames
        self.frame_duration = frame_duration
        self.loop_animation = loop
        self.current_frame = 0
        self.animation_timer = 0.0
    
    def get_source_rect(self) -> Optional[Tuple[int, int, int, int]]:
        """Get source rectangle for current animation frame"""
        if self.frame_width > 0 and self.frame_height > 0 and self.total_frames > 1:
            x = self.current_frame * self.frame_width
            return (x, 0, self.frame_width, self.frame_height)
        return None


@dataclass
class SceneBackground:
    """Scene background"""
    image: str
    parallax_factor: float = 0.0  # 0.0 = static, 1.0 = follows camera
    scroll_x: float = 0.0
    scroll_y: float = 0.0
    flip_h: bool = False  # Horizontal flip
    flip_w: bool = False  # Vertical flip
    
    def set_flip_h(self, flip: bool = True):
        """Sets horizontal flip"""
        self.flip_h = flip
    
    def set_flip_w(self, flip: bool = True):
        """Sets vertical flip"""
        self.flip_w = flip


@dataclass
class SceneState:
    """Complete state of a scene"""
    name: str
    background: Optional[SceneBackground] = None
    characters: Dict[str, SceneCharacter] = field(default_factory=dict)
    lighting: str = "day"  # day, night, sunset, etc.
    overlay_effect: Optional[str] = None  # rain, snow, vignette, etc.
    
    def add_character(self, name: str, sprite: str, position: str = "center") -> SceneCharacter:
        """Adds a character to the scene"""
        # Map predefined positions
        position_map = {
            "left": (0.2, 0.6),
            "center": (0.5, 0.6),
            "right": (0.8, 0.6),
            "far_left": (0.1, 0.6),
            "far_right": (0.9, 0.6),
        }
        
        x, y = position_map.get(position, (0.5, 0.6))
        
        char = SceneCharacter(
            name=name,
            sprite=sprite,
            position=CharacterPosition(x=x, y=y)
        )
        
        self.characters[name] = char
        return char
    
    def remove_character(self, name: str):
        """Removes a character from the scene"""
        if name in self.characters:
            del self.characters[name]
    
    def get_character(self, name: str) -> Optional[SceneCharacter]:
        """Gets a character by name"""
        return self.characters.get(name)
    
    def set_background(self, image: str, parallax: float = 0.0):
        """Sets the scene background"""
        self.background = SceneBackground(image, parallax)
    
    def update(self, dt: float):
        """Updates all scene elements"""
        for character in self.characters.values():
            character.update(dt)


class SceneManager:
    """Manages scenes and transitions between them"""
    
    def __init__(self):
        self.scenes: Dict[str, SceneState] = {}
        self.current_scene: Optional[SceneState] = None
        self.previous_scene: Optional[SceneState] = None
        
        # Callbacks
        self.on_scene_change: Optional[Callable[[str, str], None]] = None  # (old, new)
        self.on_character_enter: Optional[Callable[[str], None]] = None
        self.on_character_exit: Optional[Callable[[str], None]] = None
        
        # History for debugging
        self.scene_history: List[str] = []
    
    def register_scene(self, name: str, scene: SceneState):
        """Registers a predefined scene"""
        self.scenes[name] = scene
    
    def create_scene(self, name: str, background: Optional[str] = None) -> SceneState:
        """Creates and registers a new scene"""
        scene = SceneState(name=name)
        if background:
            scene.set_background(background)
        self.register_scene(name, scene)
        return scene
    
    def change_scene(self, scene_name: str, transition: Optional[Any] = None):
        """Changes to a different scene"""
        if scene_name not in self.scenes:
            raise ValueError(f"Scene not found: {scene_name}")
        
        old_scene = self.current_scene.name if self.current_scene else None
        
        self.previous_scene = self.current_scene
        self.current_scene = self.scenes[scene_name]
        self.scene_history.append(scene_name)
        
        if self.on_scene_change:
            self.on_scene_change(old_scene or "", scene_name)
    
    def enter_character(self, name: str, sprite: str, position: str = "center",
                       animation: str = "fade") -> SceneCharacter:
        """Makes a character enter the current scene"""
        if not self.current_scene:
            raise RuntimeError("No active scene")
        
        char = self.current_scene.add_character(name, sprite, position)
        
        # Entry animation
        if animation == "fade":
            char.position.opacity = 0.0
            char.fade_to(1.0, 0.5)
        elif animation == "slide_left":
            char.position.x -= 0.2
            char.move_to(char.position.x + 0.2, char.position.y, 0.5)
        elif animation == "slide_right":
            char.position.x += 0.2
            char.move_to(char.position.x - 0.2, char.position.y, 0.5)
        
        if self.on_character_enter:
            self.on_character_enter(name)
        
        return char
    
    def exit_character(self, name: str, animation: str = "fade"):
        """Makes a character exit the current scene"""
        if not self.current_scene:
            return
        
        char = self.current_scene.get_character(name)
        if not char:
            return
        
        # Exit animation
        if animation == "fade":
            char.fade_to(0.0, 0.5)
            # TODO: Remove character when animation finishes
        elif animation == "slide_left":
            char.move_to(char.position.x - 0.2, char.position.y, 0.5)
        elif animation == "slide_right":
            char.move_to(char.position.x + 0.2, char.position.y, 0.5)
        
        if self.on_character_exit:
            self.on_character_exit(name)
    
    def move_character(self, name: str, position: str, duration: float = 1.0):
        """Moves a character to a new position"""
        if not self.current_scene:
            return
        
        char = self.current_scene.get_character(name)
        if not char:
            return
        
        position_map = {
            "left": (0.2, 0.6),
            "center": (0.5, 0.6),
            "right": (0.8, 0.6),
            "far_left": (0.1, 0.6),
            "far_right": (0.9, 0.6),
        }
        
        x, y = position_map.get(position, (0.5, 0.6))
        char.move_to(x, y, duration)

    def flip_character_h(self, name: str, flip: bool = True):
        """Flip character horizontally"""
        if not self.current_scene:
            return

        char = self.current_scene.get_character(name)
        if char:
            char.set_flip_h(flip)

    def flip_character_w(self, name: str, flip: bool = True):
        """Flip character vertically"""
        if not self.current_scene:
            return

        char = self.current_scene.get_character(name)
        if char:
            char.set_flip_w(flip)

    def flip_background_h(self, flip: bool = True):
        """Flip background horizontally"""
        if self.current_scene and self.current_scene.background:
            self.current_scene.background.set_flip_h(flip)

    def flip_background_w(self, flip: bool = True):
        """Flip background vertically"""
        if self.current_scene and self.current_scene.background:
            self.current_scene.background.set_flip_w(flip)

    def update(self, dt: float):
        """Updates the current scene"""
        if self.current_scene:
            self.current_scene.update(dt)
    
    def get_current_scene(self) -> Optional[SceneState]:
        """Gets the current scene"""
        return self.current_scene
    
    def get_character(self, name: str) -> Optional[SceneCharacter]:
        """Gets a character from the current scene"""
        if self.current_scene:
            return self.current_scene.get_character(name)
        return None


# Predefined positions for characters
CHARACTER_POSITIONS = {
    "far_left": (0.1, 0.6),
    "left": (0.25, 0.6),
    "center_left": (0.35, 0.6),
    "center": (0.5, 0.6),
    "center_right": (0.65, 0.6),
    "right": (0.75, 0.6),
    "far_right": (0.9, 0.6),
}

# Common emotions
CHARACTER_EMOTIONS = [
    "neutral",
    "happy",
    "sad",
    "angry",
    "surprised",
    "embarrassed",
    "thinking",
    "worried",
    "excited",
]
