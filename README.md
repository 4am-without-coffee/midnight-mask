# Midnight Mask

A visual novel game engine built with Python and ECS architecture.

## Overview

Midnight Mask is a visual novel framework built on top of [arepy](https://github.com/Scr44gr/arepy) (ECS game engine) and [arepy-ui](https://github.com/Scr44gr/arepy-ui) (UI framework). It features a custom dialogue scripting language, visual effects (shake, flash, bounce, pulse), character management, and scene transitions.

## Features

- **Custom Dialogue Scripting**: Write stories using a simple `.dial` script format
- **Visual Effects**: Shake, flash, bounce, pulse, and fade transitions
- **Character System**: Enter, exit, move, and animate characters
- **Scene Management**: Background changes and scene transitions
- **Choice System**: Branching narratives with player choices
- **Debug UI**: ImGui-based debug interface (press F3)
- **ECS Architecture**: Built on Entity-Component-System pattern

## Project Structure

```
.
├── assets/
│   └── scripts/          # Dialogue scripts (.dial files)
├── game/
│   ├── components/       # ECS Components
│   ├── dialogue/         # Dialogue system (lexer, parser, commands)
│   ├── systems/          # ECS Systems
│   ├── visual_novel/     # Visual novel specific logic
│   └── worlds/           # World configurations
├── main.py              # Entry point
└── pyproject.toml       # Dependencies and project config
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

For more installation options, visit: https://github.com/astral-sh/uv

### Setup Project

1. Clone the repository:
```bash
git clone https://github.com/4am-without-coffee/midnight-mask.git
cd midnight-mask
```

2. Sync dependencies (includes all optional extras):
```bash
uv sync --all-extras
```

This will install:
- `arepy` - ECS game engine (from GitHub)
- `arepy-ui` - UI framework (from GitHub)
- `imgui-bundle` - ImGui bindings for debug UI
- `moderngl` - Modern OpenGL

## Running the Game

### Default Script
```bash
uv run main.py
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
- **F3** - Toggle debug UI
- **ESC** - Close game

## Dialogue Scripting

Scripts use the `.dial` extension and support the following commands:

### Basic Dialogue
```
[enter alice left]
Alice (happy): Hello there!
Bob (neutral): Hi Alice, how are you?
```

### Character Commands
- `[enter <name> <position>]` - Enter character (left, center, right)
- `[exit <name>]` - Exit character
- `[move <name> <position>]` - Move character
- `[flip_h <name>]` - Flip horizontally
- `[flip_w <name>]` - Flip vertically

### Visual Effects
- `[shake <duration> <intensity>]` - Camera shake
- `[shake_stop]` - Stop shake
- `[flash <duration> <color>]` - Screen flash (e.g., `[flash 0.5 #FF0000]`)
- `[bounce_start <name>]` - Start bouncing character
- `[bounce_stop <name>]` - Stop bouncing
- `[pulse_start <name>]` - Start pulsing character
- `[pulse_stop <name>]` - Stop pulsing

### Scene Management
- `[scene <name>]` - Change scene
- `[bg <image>]` - Change background
- `[fade <duration> <color>]` - Fade transition
- `[slide <direction> <duration>]` - Slide transition (left, right, up, down)

### Choices
```
[choice]
- Option 1
  [jump label_one]
- Option 2
  [jump label_two]
[endchoice]
```

### Labels and Jumps
```
[label my_label]
Some dialogue here...
[jump another_label]
```

### Special Modes
- `[cinematic]` - Start cinematic mode (centered text, black background)
- `[endcinematic]` - End cinematic mode
- `[narrate]` - Narration (no speaker)
- `[think]` - Internal monologue

### Timing
- `[pause <seconds>]` - Pause in dialogue
- `[wait <seconds>]` - Wait before continuing
- `[speed <seconds>]` - Typewriter speed (seconds per character)

### Styling
- `[color #RRGGBB]` - Text color
- `[style shake]` - Shake text effect
- `[clear]` - Clear text effects

### Audio
- `[music <file> <loop>]` - Play music
- `[sfx <file>]` - Play sound effect
- `[stopmusic]` - Stop music

### Variables
- `[set <name> <value>]` - Set variable
- `[if <condition>]` / `[endif]` - Conditional blocks

## Example Script

See `assets/scripts/demo_full.dial` for a complete example featuring all effects.

```
[cinematic]

Long ago, in a school far, far away...

[pause 2.0]

Two students would discover a secret that would change everything.

[pause 2.0]

[fade 2.0]

[endcinematic]

[scene classroom]
[bg classroom_morning]
[fade 1.5 #000000]

[enter alice left]
[enter bob right]

[bounce_start alice]
Alice (happy): Good morning Bob! How are you doing today?
[bounce_stop alice]

[shake 3.0 0.5]
Alice (scared): Someone was in the school after hours!
[shake_stop]

[flash 0.5 #FF0000]

[choice]
- We need to tell the principal!
  [jump tell_principal]
- Let's investigate ourselves
  [jump investigate]
[endchoice]
```

## Development

### Running Tests
```bash
uv run python tests/test_dialogue.py
```

### Debug UI

Press **F3** during gameplay to open the debug interface showing:
- Current dialogue state
- Scene information
- Active transitions
- Visual effects status
- Variables
- Quick actions (skip text, advance, select choices)

### Creating Custom Scripts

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
