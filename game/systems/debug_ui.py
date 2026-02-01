"""
Debug UI System for Visual Novel
Provides ImGui interface for debugging the visual novel.
"""

from arepy import Renderer2D

from typing import Optional
from arepy.arepy_imgui.imgui_repository import Imgui
from arepy.engine.engine import ArepyEngine

from game.visual_novel.game_state import VisualNovelState
from game.visual_novel import config

# Global reference to the game state for debugging
_debug_vn_state: Optional[VisualNovelState] = None
_show_debug_ui: bool = False


def set_debug_state(vn_state: VisualNovelState):
    """Sets the visual novel state for debugging"""
    global _debug_vn_state
    _debug_vn_state = vn_state


def toggle_debug_ui():
    global _show_debug_ui
    _show_debug_ui = not _show_debug_ui
    print(f"DEBUG UI: {'ON' if _show_debug_ui else 'OFF'}")


def is_debug_ui_visible() -> bool:
    """Returns True if debug UI is visible"""
    return _show_debug_ui


def debug_ui_system(
    engine: ArepyEngine,
    renderer: Renderer2D,
    imgui: Imgui,
) -> None:
    """
    Debug UI system for visual novel.
    Press F3 to toggle debug overlay.
    """
    global _debug_vn_state, _show_debug_ui

    if not _show_debug_ui or _debug_vn_state is None:
        return

    if _debug_vn_state.dialogue_system is None:
        return

    ds = _debug_vn_state.dialogue_system
    renderer.clear(config.CLEAR_COLOR)

    imgui.new_frame()

    # Main Debug Window
    if imgui.begin("Visual Novel Debug", True):
        # State Info
        imgui.text("=== STATE ===")
        imgui.text(f"Active: {ds.state.is_active}")
        imgui.text(f"Waiting choice: {ds.state.is_waiting_for_choice}")
        imgui.text(f"Waiting input: {ds.state.is_waiting_for_input}")
        imgui.text(f"Node: {ds.state.current_node_index}/{len(ds.state.nodes)}")

        # Current Text
        imgui.text("")
        imgui.text("=== CURRENT TEXT ===")
        speaker = ds.state.current_speaker or "(None)"
        imgui.text(f"Speaker: {speaker}")
        text = (
            ds.state.current_text[:50] + "..."
            if len(ds.state.current_text) > 50
            else ds.state.current_text
        )
        imgui.text(f"Text: {text}")

        # Text Renderer Info
        transformer = ds.text_renderer.transformer
        imgui.text(f"Visible chars: {transformer.visible_chars}")
        imgui.text(f"Is typing: {transformer.is_typing}")
        if transformer.current_pause:
            imgui.text(f"Pause: {transformer.current_pause.duration:.2f}s")

        # Scene Info
        imgui.text("")
        imgui.text("=== SCENE ===")
        if ds.scene_manager.current_scene:
            scene = ds.scene_manager.current_scene
            imgui.text(f"Scene: {scene.name}")
            imgui.text(f"Background: {scene.background or 'None'}")
            imgui.text(f"Characters: {len(scene.characters)}")
        else:
            imgui.text("No scene active")

        # Transitions
        imgui.text("")
        imgui.text("=== TRANSITIONS ===")
        imgui.text(f"Transitioning: {ds.transition_manager.is_transitioning()}")

        # Effects
        imgui.text("")
        imgui.text("=== EFFECTS ===")
        effects = _debug_vn_state.effects
        imgui.text(f"Shake: {effects.shake.is_active}")
        imgui.text(f"Bouncing: {len(effects.character_bounce)}")

        # Variables
        imgui.text("")
        imgui.text("=== VARIABLES ===")
        if ds.state.variables:
            for name, value in ds.state.variables.items():
                imgui.text(f"  {name}: {value}")
        else:
            imgui.text("No variables")

        # Actions
        imgui.text("")
        imgui.text("=== ACTIONS ===")
        if imgui.button("Skip Text"):
            ds.text_renderer.transformer.skip_typewriter()

        imgui.same_line()

        if imgui.button("Advance"):
            ds.advance()

        if ds.state.is_waiting_for_choice and ds.state.current_choices:
            imgui.text("")
            imgui.text("Select choice:")
            for i, choice in enumerate(ds.state.current_choices):
                if imgui.button(f"[{i+1}] {choice.text[:20]}..."):
                    ds.select_choice(i)

        imgui.end()

    imgui.render()
