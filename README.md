# Before I Leave

A visual novel game engine built with Python and ECS architecture.

## Overview

Before I Leave is a visual novel framework built on top of [arepy](https://github.com/Scr44gr/arepy) (ECS game engine) and [arepy-ui](https://github.com/Scr44gr/arepy-ui) (UI framework). It features a custom dialogue scripting language with extensive visual effects, camera controls, shaders, character management, and scene transitions.

## Features

- **Custom Dialogue Scripting**: Write stories using `.dial` script format with 50+ commands
- **Visual Effects**: Shake, flash, bounce, pulse, fade, slide transitions
- **Camera System**: Move, zoom, reset with smooth animations
- **Shader Support**: Load custom GLSL shaders (blur, grayscale, sepia, bloom, vignette)
- **Character System**: Enter, exit, move, flip, animate characters
- **Scene Management**: Background changes, scene jumps, transitions
- **Choice System**: Branching narratives with player decisions
- **Variables**: Set and check variables for conditional dialogue
- **Audio**: Music and sound effects with looping support
- **Debug UI**: ImGui-based debug interface (press F3)
- **ECS Architecture**: Built on Entity-Component-System pattern

## Project Structure

```
.
├── assets/
│   ├── scripts/          # Dialogue scripts (.dial files)
│   ├── shaders/          # GLSL shader files (.frag)
│   ├── sprites/          # Character sprites
│   └── backgrounds/      # Background images
├── game/
│   ├── components/       # ECS Components
│   ├── dialogue/         # Dialogue system (lexer, parser, commands)
│   ├── systems/          # ECS Systems
│   ├── visual_novel/     # Visual novel specific logic
│   └── worlds/           # World configurations
│       └── scene_1/      # Scene 1 (Exploration mode)
├── main.py               # Visual Novel entry point
├── main_game.py          # Visual Novel + Exploration entry point
└── pyproject.toml        # Dependencies and project config
```

## Installation

### Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager

### Install uv

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**With pip:**
```bash
pip install uv
```

### Setup Project

1. Clone the repository:
```bash
git clone https://github.com/4am-without-coffee/midnight-mask.git
cd midnight-mask
```

2. Sync dependencies:
```bash
uv sync --all-extras
```

## Running the Game

### Visual Novel Mode (Dialogue Only)
```bash
uv run main.py
```

### Visual Novel + Exploration Mode
```bash
uv run main_game.py
```

### With Custom Script
```bash
uv run main.py --script path/to/your/story.dial
```

### List Available Scripts
```bash
uv run main.py --list-scripts
```

## Controls

- **Click** or **SPACE** - Advance dialogue
- **1, 2, 3** - Select choice options
- **A / D** or **Arrow Keys** - Move character (exploration mode)
- **Click NPC** - Interact with characters
- **F3** - Toggle debug UI
- **ESC** - Close game

---

# Dialogue Scripting Reference

Scripts use the `.dial` extension and support the following commands:

## Table of Contents
1. [Scene & Background](#scene--background)
2. [Character Commands](#character-commands)
3. [Camera Controls](#camera-controls)
4. [Visual Effects](#visual-effects)
5. [Transitions](#transitions)
6. [Text & Dialogue](#text--dialogue)
7. [Choices & Branching](#choices--branching)
8. [Variables & Conditions](#variables--conditions)
9. [Audio](#audio)
10. [Shaders](#shaders)
11. [Timing](#timing)

---

## Scene & Background

### Change Scene
```dial
[scene classroom]
[scene hallway]
[scene ending]
```
Changes the current scene. Used for organizing different parts of the story.

### Set Background
```dial
[bg classroom_morning]
[bg sunset]
[bg hallway_afternoon]
```
Changes the background image. The image should be in `assets/backgrounds/`.

### Background Flip (Horizontal)
```dial
[flip_h_bg]
```
Flips the background horizontally (mirror effect).

### Background Flip (Vertical)
```dial
[flip_w_bg]
```
Flips the background vertically (upside down).

---

## Character Commands

### Enter Character
```dial
[enter alice left]
[enter bob right]
[enter charlie center]
```
Makes a character enter the scene at a position: `left`, `center`, or `right`.

### Exit Character
```dial
[exit alice]
[exit bob]
```
Makes a character exit the scene.

### Move Character
```dial
[move alice right]
[move bob center]
```
Moves a character to a new position smoothly.

### Flip Character (Horizontal)
```dial
[flip_h alice]
```
Flips the character sprite horizontally (useful for turning around).

### Flip Character (Vertical)
```dial
[flip_w alice]
```
Flips the character sprite vertically.

### Character Animation
```dial
[animate alice idle]
[animate bob walk]
[stop_animate alice]
```
Starts or stops a character animation. Animation names depend on your sprite sheets.

---

## Camera Controls

### Move Camera
```dial
[camera_move 0.5 0.5 1.0]
```
Moves the camera to a position. Parameters:
- `x`: X position (0.0 to 1.0, where 0.5 is center)
- `y`: Y position (0.0 to 1.0)
- `duration`: Time in seconds for the movement

**Examples:**
```dial
[camera_move 0.3 0.5 0.5]  # Move to left side
[camera_move 0.7 0.5 0.5]  # Move to right side
```

### Zoom Camera
```dial
[camera_zoom 2.0 1.0]
```
Zooms the camera in or out. Parameters:
- `zoom`: Zoom level (1.0 = normal, 2.0 = 2x zoom in, 0.5 = zoom out)
- `duration`: Time in seconds for the zoom

**Examples:**
```dial
[camera_zoom 2.0 0.5]   # Zoom in 2x quickly
[camera_zoom 1.5 1.0]   # Slow zoom in
[camera_zoom 1.0 0.5]   # Return to normal
```

### Reset Camera
```dial
[camera_reset 1.0]
```
Resets camera to default position (center) and zoom (1.0). Parameter is duration.

---

## Visual Effects

### Camera Shake
```dial
[shake 3.0 0.5]
[shake 2.0 1.0]
```
Shakes the camera to create impact or tension. Parameters:
- `duration`: Time in seconds
- `intensity`: Shake strength (0.0 to 1.0)

```dial
[shake_stop]
```
Stops the camera shake immediately.

### Character Bounce
```dial
[bounce_start alice]
Alice: I'm so excited!
[bounce_stop alice]
```
Makes a character bounce up and down continuously. Useful for showing excitement or happiness.

```dial
[bounce_stop alice]
```
Stops the bouncing effect.

### Character Pulse
```dial
[pulse_start alice]
Alice: Pay attention to me!
[pulse_stop alice]
```
Makes a character pulse (grow and shrink). Useful for emphasizing importance.

```dial
[pulse_stop alice]
```
Stops the pulsing effect.

### Screen Flash
```dial
[flash 0.5 #FF0000]
[flash 1.0 #FFFFFF]
[flash 0.3 #FFD700]
```
Flashes the screen with a color. Parameters:
- `duration`: Time in seconds
- `color`: Hex color code (e.g., `#FF0000` for red, `#FFFFFF` for white, `#FFD700` for gold)

**Common colors:**
- `#FF0000` - Red (danger, impact)
- `#FFFFFF` - White (transition, surprise)
- `#FFD700` - Gold (treasure, ending)
- `#000000` - Black (fade to black)

---

## Transitions

### Fade Transition
```dial
[fade 2.0]
[fade 1.5 #000000]
[fade 3.0 #FFFFFF]
```
Fades to a color. Parameters:
- `duration`: Time in seconds
- `color`: Optional hex color (default is black)

**Examples:**
```dial
[fade 2.0 #000000]     # Fade to black
[fade 1.0 #FFFFFF]     # Fade to white
[fade 2.0]             # Fade to black (default)
```

### Slide Transition
```dial
[slide left 1.0]
[slide right 1.0]
[slide up 1.0]
[slide down 1.0]
```
Slides the scene in a direction. Parameters:
- `direction`: `left`, `right`, `up`, or `down`
- `duration`: Time in seconds

---

## Text & Dialogue

### Basic Dialogue
```dial
Alice (happy): Hello there!
Bob (neutral): Hi Alice!
```
Format: `Character (emotion): Text`

### Narration (No Speaker)
```dial
[narrate]
It was a dark and stormy night...
```
Text without a character name, used for narration.

### Internal Monologue
```dial
[think]
I wonder what they meant by that...
```
Text shown as internal thoughts (usually in italics).

### Cinematic Mode
```dial
[cinematic]

Long ago, in a school far, far away...

[pause 2.0]

A mystery was about to unfold.

[pause 2.0]

[endcinematic]
```
Cinematic mode centers text on a black background for dramatic openings or cutscenes.

### Text Color
```dial
[color #FF0000]
Alice: This text is red!
[clear]
```
Changes text color using hex codes. Use `[clear]` to reset.

### Text Style
```dial
[style shake]
Alice: This text shakes!
[clear]
```
Applies text effects. Currently supports `shake`.

### Text Speed
```dial
[speed 0.05]
Alice: This types slowly...
[speed 0.02]
Alice: This types quickly!
```
Changes the typewriter speed in seconds per character. Default is 0.03.

### Pause in Text
```dial
Alice: I need[pause 0.5] to tell you something.
```
Pauses mid-sentence. Parameter is time in seconds.

---

## Choices & Branching

### Basic Choice
```dial
[choice]
- We should tell the teacher!
  [jump tell_teacher]
- Let's keep it a secret.
  [jump keep_secret]
- I don't know what to do...
  [jump confused]
[endchoice]
```
Creates a choice menu. Each option can have multiple commands before the jump.

### Labels and Jumps
```dial
[label my_label]
Some dialogue here...

[jump another_label]

[label another_label]
More dialogue here...
```
- `[label name]` - Defines a point in the script
- `[jump name]` - Jumps to a label

**Important:** Labels must be unique within a script!

### Complex Choice Example
```dial
[choice]
- Confront him
  [bounce_start alice]
  Alice: Hey! What do you think you're doing?!
  [bounce_stop alice]
  [jump confrontation]
- Sneak away quietly
  [narrate]
  You slowly back away, hoping not to be noticed...
  [jump sneaking]
[endchoice]
```

---

## Variables & Conditions

### Set Variable
```dial
[set player_name Alex]
[set has_key true]
[set score 100]
```
Stores a value in a variable. Can be strings, booleans, or numbers.

### Conditional Dialogue
```dial
[if has_key]
Alice: You have the key! Let's open the door.
[else]
Alice: We need to find the key first.
[endif]
```
Shows different text based on variable conditions.

### Variable in Text
Variables can be used in dialogue (implementation depends on your specific setup):
```dial
[set player_name Alex]
Alice: Hello, [player_name]! Nice to meet you!
```

---

## Audio

### Play Music
```dial
[music ambient.mp3 true]
[music tension.mp3 false]
```
Plays background music. Parameters:
- `filename`: Music file in `assets/audio/`
- `loop`: `true` to loop, `false` to play once

### Stop Music
```dial
[stopmusic]
```
Stops the current background music.

### Play Sound Effect
```dial
[sfx door_open.wav]
[sfx explosion.mp3]
```
Plays a one-time sound effect from `assets/audio/`.

---

## Shaders

### Load Shader
```dial
[shader blur my_blur]
[shader grayscale my_gray]
[shader sepia old_time]
[shader bloom glow]
[shader vignette dark_edges]
```
Loads and activates a shader. Built-in types:
- `blur` - Blur effect
- `grayscale` - Black and white
- `sepia` - Old photo look
- `bloom` - Glow effect
- `vignette` - Darkened edges

### Set Shader Uniform
```dial
[shader_set blur blurAmount 0.8]
[shader_set bloom intensity 1.5]
```
Changes shader parameters after loading.

### Turn Off Shader
```dial
[shader_off blur]
```
Deactivates a specific shader.

### Custom Shaders
You can create custom GLSL fragment shaders in `assets/shaders/`:
```dial
[shader custom my_effect]
```
Name the file `custom.frag` and place it in `assets/shaders/`.

**Example shader structure:**
```glsl
#version 330 core
in vec2 fragTexCoord;
in vec4 fragColor;
out vec4 finalColor;
uniform sampler2D texture0;
uniform float time;
uniform vec2 resolution;
void main() {
    vec4 color = texture(texture0, fragTexCoord) * fragColor;
    // Your effect here
    finalColor = color;
}
```

---

## Timing

### Wait
```dial
[wait 2.0]
```
Pauses execution for X seconds. Used for dramatic timing.

### Pause (within dialogue)
```dial
Alice: Wait[pause 0.5] for it...
```
Pauses mid-sentence (different from `[wait]` which pauses between lines).

---

# Complete Example Script

```dial
# ============================================
# Before I Leave - Complete Script Example
# ============================================

[cinematic]

Long ago, in a school far, far away...

[pause 2.0]

Two students would discover a secret that would change everything.

[pause 2.0]

[fade 2.0 #000000]

[endcinematic]

# ============================================
# Scene 1: Classroom
# ============================================
[scene classroom]
[bg classroom_morning]
[fade 1.5 #000000]

[music ambient.mp3 true]

[enter alice left]
[enter bob right]

# Bob is facing away initially
[flip_h bob]

[bounce_start alice]
Alice (happy): Good morning Bob! How are you doing today?
[bounce_stop alice]

[bounce_start bob]
Bob (neutral): I'm doing well, thanks for asking! 
[bounce_stop bob]

# Alice turns to think
[flip_h alice]
[narrate]
Alice turns around, thinking about something important...
[flip_h alice]

[think]
I hope today will be a good day...

# Slow down for dramatic effect
[speed 0.05]
Alice (serious): I need [pause 0.5] to tell you something important.
[speed 0.03]

[bounce_start alice]
Alice (nervous): I saw something strange last night...
[bounce_stop alice]

# ============================================
# Dramatic Reveal
# ============================================

# Shake effect for tension
[shake 3.0 0.5]
Alice (scared): Someone was in the school after hours!
[shake_stop]

# Red text for impact
[color #FF0000]
[style shake]
Alice: AND THEY STOLE THE EXAM ANSWERS!
[clear]

# Flash effect
[flash 0.5 #FF0000]

# Both characters bounce in surprise
[bounce_start alice]
[bounce_start bob]
Bob (shocked): WHAT?!
[bounce_stop bob]
[bounce_stop alice]

# ============================================
# Player Choice
# ============================================

[choice]
- We need to tell the principal!
  [jump tell_principal]
- Let's investigate ourselves
  [jump investigate]
- Keep it a secret
  [jump secret]
[endchoice]

# ============================================
# Branch 1: Tell Principal
# ============================================
[label tell_principal]

[shake 2.0 0.3]
Alice: You're right! Let's go right now!
[shake_stop]

[bounce_start alice]
[bounce_start bob]
[exit alice]
[exit bob]

[jump ending]

# ============================================
# Branch 2: Investigate
# ============================================
[label investigate]

[bounce_start alice]
Alice: Okay, but we need to be careful...
[bounce_stop alice]

# Pulse effect for emphasis
[pulse_start alice]
Alice: Meet me after school near the library.
[pulse_stop alice]

[flip_h bob]
[exit alice]
[exit bob]

[jump ending]

# ============================================
# Branch 3: Keep Secret
# ============================================
[label secret]

[set kept_secret true]

[shake 5.0 1.0]
Alice: Are you crazy?! This is serious!
[shake_stop]

[bounce_start alice]
Alice: I can't believe you said that!
[bounce_stop alice]

[flip_h alice]
[exit alice]

[jump ending]

# ============================================
# Ending
# ============================================
[label ending]

# Transition with slide
[slide left 1.0]
[scene hallway]
[bg hallway_afternoon]

[sfx door_open.wav]
[flash 0.3 #FFFFFF]

[fade 2.0]
[scene ending]
[bg sunset]

[narrate]
And so, the mystery of the stolen exam answers began...

# Gold flash for ending
[flash 1.0 #FFD700]

[fade 3.0 #000000]

[wait 3.0]

[stopmusic]

# THE END
```

---

# Development

## Running Tests
```bash
uv run python tests/test_dialogue.py
```

## Debug UI

Press **F3** during gameplay to open the debug interface showing:
- Current dialogue state
- Scene information
- Active transitions
- Visual effects status
- Variables
- Quick actions (skip text, advance, select choices)

## Creating Custom Scripts

1. Create a `.dial` file in `assets/scripts/`
2. Run with `uv run main.py --script your_script.dial`
3. Or modify `main.py` to load your script by default

## Architecture

The project follows **ECS (Entity-Component-System)** architecture:

- **Components** (`game/components/`): Data containers (VNCamera, VNCharacter, etc.)
- **Systems** (`game/systems/`): Logic that processes entities with specific components
- **Worlds** (`game/worlds/`): Configuration of systems and initial entities
- **Dialogue** (`game/dialogue/`): Complete dialogue system with lexer, parser, and commands

## License

MIT License - See LICENSE file for details

## Credits

Built with:
- [arepy](https://github.com/Scr44gr/arepy) - ECS game engine
- [arepy-ui](https://github.com/Scr44gr/arepy-ui) - UI framework
- [raylib](https://www.raylib.com/) - Graphics library
- [imgui-bundle](https://github.com/pthom/imgui_bundle) - ImGui bindings
