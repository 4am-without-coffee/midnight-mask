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
    "primary": (100, 120, 200, 255),  # Soft blue-purple
    "primary_hover": (130, 150, 230, 255),  # Lighter on hover
    "primary_active": (80, 100, 180, 255),  # Darker when pressed
    # Background colors
    "bg_dark": (20, 20, 30, 240),  # Semi-transparent dark
    "bg_dialogue": (15, 15, 25, 220),  # Dialogue box background
    "bg_choice": (30, 30, 45, 200),  # Choice button background
    "bg_choice_hover": (45, 45, 65, 220),  # Choice button hover
    # Text colors
    "text_primary": (255, 255, 255, 255),  # White
    "text_secondary": (200, 200, 220, 255),  # Light gray
    "text_accent": (255, 200, 100, 255),  # Gold/Yellow for names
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

# Default script path
DEFAULT_SCRIPT_PATH = f"{ASSET_PATH}/scripts/demo_full.dial"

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
