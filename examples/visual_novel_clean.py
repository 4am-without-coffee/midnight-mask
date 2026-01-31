"""
Visual Novel Example - Clean Entry Point
Minimal example showing how to create a visual novel with arepy.
"""

from arepy import ArepyEngine, SystemPipeline
from arepy.engine.input import MouseButton, Key
from arepy.engine.renderer.renderer_2d import Renderer2D

from game.visual_novel import WINDOW_WIDTH, WINDOW_HEIGHT
from game.visual_novel.game_state import VisualNovelState
from game.visual_novel.render_simple import render_visual_novel
from game.visual_novel import config
from game.asset_registry import register_assets


# Global state for systems
_vn_state: VisualNovelState | None = None


def update_system(renderer: Renderer2D) -> None:
    """Update system"""
    global _vn_state
    if _vn_state is None:
        return
    
    dt = renderer.get_delta_time()
    
    # Check for numeric key presses for choices (NUM_1, NUM_2, NUM_3)
    if _vn_state.dialogue_system and _vn_state.dialogue_system.state.is_waiting_for_choice:
        if _vn_state.game.input.is_key_pressed(Key.NUM_1):
            _vn_state.select_choice_by_index(0)
        elif _vn_state.game.input.is_key_pressed(Key.NUM_2):
            _vn_state.select_choice_by_index(1)
        elif _vn_state.game.input.is_key_pressed(Key.NUM_3):
            _vn_state.select_choice_by_index(2)
    
    # Check input
    if _vn_state.game.input.is_mouse_button_pressed(MouseButton.LEFT) or \
       _vn_state.game.input.is_key_pressed(Key.SPACE):
        _vn_state.on_input()
    
    _vn_state.update(dt)


def render_system(renderer: Renderer2D) -> None:
    """Render system"""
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
    """Main entry point for the visual novel."""
    global _vn_state
    
    # Create game engine
    game = ArepyEngine(
        title="Visual Novel Example",
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
    )
    
    # Create world first (needed for asset registration)
    world = game.create_world("visual_novel")
    
    # Register assets
    register_assets(game)
    
    # Create game state (includes UI, dialogue, and effects)
    _vn_state = VisualNovelState(game)
    _vn_state.load_script(config.SAMPLE_SCRIPT)
    
    # Register systems
    world.add_system(SystemPipeline.UPDATE, update_system)
    world.add_system(SystemPipeline.RENDER, render_system)
    
    # Set the current world and run
    game.set_current_world("visual_novel")
    game.run()


if __name__ == "__main__":
    main()
