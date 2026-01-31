"""
Visual Novel Configuration
Centralized configuration for the visual novel game.
"""

from arepy import Color

# Game resolution (internal rendering resolution)
GAME_WIDTH = 320
GAME_HEIGHT = 180

# Window resolution (display resolution)
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

# Clear color
CLEAR_COLOR = Color(25, 25, 35, 255)

# Asset paths
ASSET_PATH = "assets"
SPRITE_PATH = f"{ASSET_PATH}/sprites"
BACKGROUND_PATH = f"{ASSET_PATH}/backgrounds"
AUDIO_PATH = f"{ASSET_PATH}/audio"

# Camera settings
CAMERA_ZOOM = 1.0

# Dialogue settings
DIALOGUE_TEXT_SPEED = 0.03
DIALOGUE_BOX_HEIGHT = 160
DIALOGUE_PADDING = 16
DIALOGUE_MARGIN = 16
DIALOGUE_BORDER_RADIUS = 8

# Font sizes
SPEAKER_NAME_SIZE = 24
DIALOGUE_TEXT_SIZE = 20

# Choice button settings
CHOICE_BUTTON_WIDTH = 280
CHOICE_BUTTON_HEIGHT = 45
CHOICE_BUTTON_MARGIN = 8
CHOICE_BUTTON_BORDER_RADIUS = 12

# Color Palette - Visual Novel Style
COLORS = {
    # Primary colors
    "primary": (100, 120, 200, 255),      # Soft blue-purple
    "primary_hover": (130, 150, 230, 255), # Lighter on hover
    "primary_active": (80, 100, 180, 255), # Darker when pressed
    
    # Background colors
    "bg_dark": (20, 20, 30, 240),         # Semi-transparent dark
    "bg_dialogue": (15, 15, 25, 220),     # Dialogue box background
    "bg_choice": (30, 30, 45, 200),       # Choice button background
    "bg_choice_hover": (45, 45, 65, 220), # Choice button hover
    
    # Text colors
    "text_primary": (255, 255, 255, 255),   # White
    "text_secondary": (200, 200, 220, 255), # Light gray
    "text_accent": (255, 200, 100, 255),    # Gold/Yellow for names
    "text_shortcut": (150, 200, 255, 255),  # Light blue for shortcuts
    
    # Accent colors
    "accent_gold": (255, 200, 80, 255),
    "accent_purple": (180, 100, 200, 255),
    "accent_blue": (100, 150, 255, 255),
    
    # Effects
    "shadow": (0, 0, 0, 100),
    "glow": (100, 150, 255, 50),
}

# Character positions (normalized 0.0-1.0)
CHARACTER_POSITIONS = {
    "far_left": (0.1, 0.6),
    "left": (0.25, 0.6),
    "center_left": (0.35, 0.6),
    "center": (0.5, 0.6),
    "center_right": (0.65, 0.6),
    "right": (0.75, 0.6),
    "far_right": (0.9, 0.6),
}

# Animation settings
ANIMATION_FADE_DURATION = 0.5
ANIMATION_SLIDE_DISTANCE = 0.2

# Sample dialogue script with ALL effects
SAMPLE_SCRIPT = """
[cinematic]

Hace mucho tiempo, en una escuela muy lejana...

[pause 2.0]

Dos estudiantes descubrirían un secreto que cambiaría todo.

[pause 2.0]

[fade 2.0]

[endcinematic]

[scene classroom]
[bg classroom_morning]
[fade 1.5 #000000]

[music ambient.mp3 true]

[enter alice left]
[enter bob right]

# FLIP EFFECTS - Bob mira hacia el otro lado
[flip_h bob]

[bounce_start alice]
Alice (happy): Good morning Bob! How are you doing today?
[bounce_stop alice]

[bounce_start bob]
Bob (neutral): I'm doing well, thanks for asking! 
[bounce_stop bob]

# FLIP - Alice se da vuelta para pensar
[flip_h alice]
[narrate]
Alice turns around, thinking about something important...
[flip_h alice]

[think]
I hope today will be a good day...

[speed 0.03]
Alice (serious): I need [pause 0.5] to tell you something important.

[bounce_start alice]
Alice (nervous): I saw something strange last night...
[bounce_stop alice]

# SHAKE EFFECT - Vibración suave de cámara
[shake 3.0 0.5]
Alice (scared): Someone was in the school after hours!
[shake_stop]

# COLOR y STYLE - Texto rojo y shake
[color #FF0000]
[style shake]
Alice: AND THEY STOLE THE EXAM ANSWERS!
[clear]

# FLASH EFFECT - Pantalla roja
[flash 0.5 #FF0000]

# BOUNCE simultáneo - Ambos saltan de sorpresa
[bounce_start alice]
[bounce_start bob]
Bob (shocked): WHAT?!
[bounce_stop bob]
[bounce_stop alice]

[choice]
- We need to tell the principal!
  [jump tell_principal]
- Let's investigate ourselves
  [jump investigate]
- Keep it a secret
  [jump secret]
[endchoice]

[label tell_principal]
# SHAKE intenso pero corto
[shake 2.0 0.3]
Alice: You're right! Let's go right now!
[shake_stop]
[bounce_start alice]
[bounce_start bob]
[exit alice]
[exit bob]
[jump ending]

[label investigate]
[bounce_start alice]
Alice: Okay, but we need to be careful...
[bounce_stop alice]

# PULSE EFFECT - Alice pulsa mientras da instrucciones
[pulse_start alice]
Alice: Meet me after school near the library.
[pulse_stop alice]

# FLIP - Bob se da vuelta para irse
[flip_h bob]
[exit alice]
[exit bob]
[jump ending]

[label secret]
# SHAKE muy intenso - Alice se enoja mucho
[shake 5.0 1.0]
Alice: Are you crazy?! This is serious!
[shake_stop]

[bounce_start alice]
Alice: I can't believe you said that!
[bounce_stop alice]

# FLIP - Alice se da vuelta enfadada y se va
[flip_h alice]
[exit alice]
[jump ending]

[label ending]
# TRANSICIONES
[slide left 1.0]
[scene hallway]
[bg hallway_afternoon]

[sfx door_open.wav]

# FLASH blanco al cambiar de escena
[flash 0.3 #FFFFFF]

[fade 2.0]
[scene ending]
[bg sunset]

[narrate]
And so, the mystery of the stolen exam answers began...

# FLASH dorado para el final
[flash 1.0 #FFD700]

[fade 3.0 #000000]

[wait 3.0]

[stopmusic]
"""

# Asset manifest
ASSET_MANIFEST = {
    "sprites": {
        "alice": f"{SPRITE_PATH}/female_character_test.png",
        "bob": f"{SPRITE_PATH}/female_character_test.png",  # Using same for now
    },
    "backgrounds": {
        "classroom_morning": "classroom_morning",
        "hallway_afternoon": "hallway_afternoon",
        "sunset": "sunset",
    },
    "audio": {
        "ambient": "ambient.mp3",
        "door_open": "door_open.wav",
    },
}
