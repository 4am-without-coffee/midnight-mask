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
CLEAR_COLOR = Color(0, 0, 0, 255)

# Asset paths
ASSET_PATH = "assets"
SPRITE_PATH = f"{ASSET_PATH}/sprites"
BACKGROUND_PATH = f"{ASSET_PATH}/backgrounds"
AUDIO_PATH = f"{ASSET_PATH}/audio"

# Camera settings
CAMERA_ZOOM = 1.0

# Dialogue settings
DIALOGUE_TEXT_SPEED = 0.03
DIALOGUE_BOX_HEIGHT = 60
DIALOGUE_PADDING = 8
DIALOGUE_MARGIN = 8
DIALOGUE_BORDER_RADIUS = 25
DIALOGUE_LINE_SPACING = 12  # Extra spacing between lines

# Font sizes (smaller for pixel font)
SPEAKER_NAME_SIZE = 14
DIALOGUE_TEXT_SIZE = 10
CHOICE_TEXT_SIZE = 8

# Choice button settings
CHOICE_BUTTON_WIDTH = 200
CHOICE_BUTTON_HEIGHT = 28
CHOICE_BUTTON_MARGIN = 24
CHOICE_BUTTON_BORDER_RADIUS = 4

# Color Palette - Modern Visual Novel Style
COLORS = {
    # Primary colors
    "primary": (90, 100, 160, 255),  # Muted blue-purple
    "primary_hover": (110, 120, 180, 255),  # Lighter on hover
    "primary_active": (70, 80, 140, 255),  # Darker when pressed
    # Background colors - more transparent, elegant
    "bg_dark": (10, 10, 18, 230),  # Very dark, semi-transparent
    "bg_dialogue": (12, 12, 20, 210),  # Dialogue box - dark with transparency
    "bg_choice": (25, 28, 40, 240),  # Choice button - slightly lighter
    "bg_choice_hover": (40, 45, 65, 250),  # Choice button hover - brighter
    # Text colors
    "text_primary": (240, 240, 245, 255),  # Soft white (less harsh)
    "text_secondary": (180, 180, 200, 255),  # Muted gray
    "text_accent": (255, 210, 120, 255),  # Warm gold for speaker names
    "text_shortcut": (130, 170, 220, 255),  # Soft blue for shortcuts
    # Accent colors
    "accent_gold": (255, 200, 100, 255),
    "accent_purple": (160, 120, 200, 255),
    "accent_blue": (100, 140, 220, 255),
    # Border colors
    "border_dialogue": (60, 65, 90, 180),  # Subtle border for dialogue box
    "border_choice": (80, 90, 130, 200),  # Border for choice buttons
    "border_choice_hover": (120, 140, 200, 255),  # Highlighted border on hover
    # Effects
    "shadow": (0, 0, 0, 120),
    "glow": (100, 150, 255, 40),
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
        "abby": f"{SPRITE_PATH}/abby_running_sheet.png",
        "bob": f"{SPRITE_PATH}/female_character_test.png",
        "chofer": f"{SPRITE_PATH}/male_conductor.png",
        "abby_walk": f"{SPRITE_PATH}/abby_walk.png",  # Player sprite (42x99, 4 frames)
        "abby_idle": f"{SPRITE_PATH}/abby_idle.png",  # Abby idle sprite (42x99, 4 frames)
        "abby_dialogue": f"{SPRITE_PATH}/abby_dialogue.png",  # Abby dialogue sprite (80x132, 2 frames, mask on frame 0)
        "abby_front": f"{SPRITE_PATH}/abby_front.png",  # Abby front idle (80x132)
        "homeless": f"{SPRITE_PATH}/homeless_sheet.png",  # NPC sprite (75x75, 4 frames)
        "homeless_dialogue": f"{SPRITE_PATH}/homeless_dialogue_sheet.png",  # Dialogue sprite (86x120, 2 frames, mask on frame 0)
        "tomas": f"{SPRITE_PATH}/homeless_dialogue_sheet.png",  # Tomas uses homeless dialogue sprite (with mask - frame 0)
    },
    "backgrounds": {
        "classroom_morning": f"{BACKGROUND_PATH}/train.png",
        "main-ui": f"{BACKGROUND_PATH}/hand-with-letter.png",
        "hallway_afternoon": "hallway_afternoon",
        "sunset": "sunset",
        "train": f"{BACKGROUND_PATH}/barcelona-street.png",
        "airport_day": f"{BACKGROUND_PATH}/airport.png",
    },
    "audio": {
        # Music
        "arabesque": f"{ASSET_PATH}/sounds/music/debussy-arabesque-no-1.ogg",
        # Environment/Ambience
        "rain": f"{ASSET_PATH}/sounds/enviroment/rain.wav",
        "city": f"{ASSET_PATH}/sounds/enviroment/city.mp3",
        "city_busy": f"{ASSET_PATH}/sounds/enviroment/city_busy.mp3",
        "space_ambience": f"{ASSET_PATH}/sounds/enviroment/space_ambience.mp3",
        # Character sounds
        "breathing_slow": f"{ASSET_PATH}/sounds/enviroment/breathing_slow.mp3",
        "breathing_fast": f"{ASSET_PATH}/sounds/enviroment/breathing_fast.mp3",
        "breathing_deep": f"{ASSET_PATH}/sounds/enviroment/breathing_deep.mp3",
        "crying": f"{ASSET_PATH}/sounds/enviroment/crying.mp3",
        "crying_soft": f"{ASSET_PATH}/sounds/enviroment/crying_soft.mp3",
        "heartbeat": f"{ASSET_PATH}/sounds/enviroment/heartbeat.mp3",
        "heartbeat_fast": f"{ASSET_PATH}/sounds/enviroment/heartbeat_fast.mp3",
        # Phone sounds
        "phone_vibrate": f"{ASSET_PATH}/sounds/enviroment/phone_vibrate.mp3",
        "phone_call": f"{ASSET_PATH}/sounds/enviroment/phone_call.mp3",
        "notification": f"{ASSET_PATH}/sounds/enviroment/notification.mp3",
        # Object/Action sounds
        "clock_tick": f"{ASSET_PATH}/sounds/enviroment/clock_tick.mp3",
        "footsteps": f"{ASSET_PATH}/sounds/enviroment/footsteps.mp3",
        "airplane": f"{ASSET_PATH}/sounds/enviroment/airplane.mp3",
    },
}
