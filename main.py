"""
Visual Novel Game - Main Entry Point

This is the main entry point for the visual novel game.
It composes all systems and starts the game.

Usage:
    python main.py                          # Run with default demo script
    python main.py --script path/to/story.dial  # Run with custom script
"""

import argparse
from pathlib import Path

from arepy import ArepyEngine, SystemPipeline
from arepy.engine.input import MouseButton, Key
from arepy.engine.renderer.renderer_2d import Renderer2D
from arepy.arepy_imgui.imgui_repository import Imgui

from game.visual_novel import WINDOW_WIDTH, WINDOW_HEIGHT
from game.visual_novel.game_state import VisualNovelState
from game.visual_novel.render_simple import render_visual_novel
from game.visual_novel import config
from game.asset_registry import register_assets
from game.systems.debug_ui import (
    debug_ui_system,
    set_debug_state,
    toggle_debug_ui,
)


# Global state for systems
_vn_state: VisualNovelState | None = None


def update_system(renderer: Renderer2D) -> None:
    """Update system - handles input and updates game state"""
    global _vn_state
    if _vn_state is None:
        return

    dt = renderer.get_delta_time()

    # Toggle debug UI with F3
    if _vn_state.game.input.is_key_pressed(Key.F3):
        toggle_debug_ui()

    # Check for numeric key presses for choices (NUM_1, NUM_2, NUM_3)
    if (
        _vn_state.dialogue_system
        and _vn_state.dialogue_system.state.is_waiting_for_choice
    ):
        if _vn_state.game.input.is_key_pressed(Key.NUM_1):
            _vn_state.select_choice_by_index(0)
        elif _vn_state.game.input.is_key_pressed(Key.NUM_2):
            _vn_state.select_choice_by_index(1)
        elif _vn_state.game.input.is_key_pressed(Key.NUM_3):
            _vn_state.select_choice_by_index(2)

    # Check input (mouse click or spacebar)
    if _vn_state.game.input.is_mouse_button_pressed(
        MouseButton.LEFT
    ) or _vn_state.game.input.is_key_pressed(Key.SPACE):
        _vn_state.on_input()

    _vn_state.update(dt)


def render_system(renderer: Renderer2D) -> None:
    """Render system - handles rendering characters and UI"""
    global _vn_state
    if _vn_state is None:
        return

    dt = renderer.get_delta_time()
    asset_store = _vn_state.game.get_asset_store()

    # Render characters with effects
    if _vn_state.dialogue_system:
        render_visual_novel(
            renderer,
            asset_store,
            _vn_state.dialogue_system.scene_manager,
            _vn_state.effects,
            dt,
        )

    # Render UI on top
    _vn_state.render_ui()


def main():
    """Main entry point for the visual novel game."""
    global _vn_state

    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="Visual Novel Game",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Run with default demo script
  python main.py --script story.dial       # Run with custom script
  python main.py --list-scripts            # List available scripts
        """,
    )
    parser.add_argument(
        "--script", type=str, help="Path to a custom dialogue script file (.dial)"
    )
    parser.add_argument(
        "--list-scripts",
        action="store_true",
        help="List all available scripts in assets/scripts/",
    )

    args = parser.parse_args()

    # List available scripts if requested
    if args.list_scripts:
        scripts_dir = Path("assets/scripts")
        if scripts_dir.exists():
            print("Available scripts:")
            for script in sorted(scripts_dir.glob("*.dial")):
                print(f"  - {script.name}")
        else:
            print("No scripts directory found.")
        return

    # Create game engine
    game = ArepyEngine(
        title="Visual Novel Game",
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
    )

    # Create world first (needed for asset registration)
    world = game.create_world("visual_novel")

    # Register assets
    register_assets(game)

    # Create game state (includes UI, dialogue, and effects)
    _vn_state = VisualNovelState(game)

    # Set debug state
    set_debug_state(_vn_state)

    # Load script - either custom or default
    if args.script:
        script_path = Path(args.script)
        if not script_path.exists():
            print(f"Error: Script file not found: {args.script}")
            return

        print(f"Loading script: {args.script}")
        with open(script_path, "r", encoding="utf-8") as f:
            script_content = f.read()
        _vn_state.load_script(script_content)
    else:
        # Use default demo script
        default_script = Path("assets/scripts/demo_full.dial")
        print(f"Loading default script: {default_script}")
        with open(default_script, "r", encoding="utf-8") as f:
            script_content = f.read()
        _vn_state.load_script(script_content)

    # Register systems
    world.add_system(SystemPipeline.UPDATE, update_system)
    world.add_system(SystemPipeline.RENDER_UI, debug_ui_system)
    world.add_system(SystemPipeline.RENDER, render_system)

    # Set the current world and run
    game.set_current_world("visual_novel")

    print("Starting Visual Novel Game...")
    print("Controls:")
    print("  - Click or SPACE: Advance dialogue")
    print("  - 1, 2, 3: Select choice options")
    print("  - F3: Toggle debug UI")
    print("  - ESC: Close game")

    game.run()


if __name__ == "__main__":
    main()
