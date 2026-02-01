from arepy import ArepyEngine, SystemPipeline

from game.visual_novel import WINDOW_WIDTH, WINDOW_HEIGHT
from game.visual_novel.game_state import VisualNovelState
from game.asset_registry import register_assets
from game.audio_manager import init_audio_manager, get_audio_manager
from game.worlds.scene_1 import (
    create_scene_1_world,
    scene_1_update_system,
    scene_1_render_system,
    set_scene_vn_state,
    set_scene_entities,
    start_dialogue,
    start_tomas_dialogue,
    load_vibrant_shader,
)
from game.worlds.main_menu import (
    create_main_menu_world,
    main_menu_update_system,
    main_menu_render_system,
    set_menu_callback,
    get_menu_state,
)
from game.worlds.main_menu.systems import setup_menu_ui, load_menu_shader
from game.shaders import init_global_shaders, get_global_shaders
from game.worlds.conversation_minigame.world import create_conversation_world
from game.worlds.map_minigame.world import create_map_world
from typing import Optional


# Global game reference for world switching
_game: Optional[ArepyEngine] = None
_game_started: bool = False


def start_game():
    """Callback when player clicks START - switch to game world"""
    global _game, _game_started

    if _game_started or _game is None:
        return

    _game_started = True

    # Disable menu
    menu_state = get_menu_state()
    menu_state.is_active = False

    # Switch to scene 1
    _game.set_current_world("scene_1")

    # Start intro dialogue
    start_dialogue("intro.dial")

    print("Game Started! Switching to Scene 1...")


def main():
    """Main entry point"""
    global _game

    game = ArepyEngine(
        title="Before I Leave",
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        max_frame_rate=60,
        fullscreen=False,
    )
    _game = game

    # Register assets
    register_assets(game)

    # Initialize global shaders (CRT effect, etc.)
    init_global_shaders()

    # Initialize audio manager
    audio_mgr = init_audio_manager(game)

    # Load music tracks
    audio_mgr.load_music("arabesque", "assets/sounds/music/debussy-arabesque-no-1.ogg")

    # Start playing music immediately with fade in (volumen bajo 40%)
    audio_mgr.play_music(
        "arabesque", loop=True, fade_in=True, fade_duration=3.0, target_volume=0.4
    )

    menu_world = create_main_menu_world(game)

    setup_menu_ui(game)

    load_menu_shader()

    set_menu_callback(start_game)

    menu_world.add_system(SystemPipeline.UPDATE, main_menu_update_system)
    menu_world.add_system(SystemPipeline.RENDER, main_menu_render_system)

    # Pre-create the minigame world so it's ready to be switched to
    from game.worlds.conversation_minigame.systems import init_conversation_minigame

    create_conversation_world(game)
    init_conversation_minigame(game)

    # Pre-create the map world
    from game.worlds.map_minigame.systems import init_map_minigame

    create_map_world(game)
    init_map_minigame(game)

    world, bg_entity, player_entity, camera_entity, npc_entity = create_scene_1_world(
        game, start_tomas_dialogue
    )

    # Store entities in  state
    set_scene_entities(bg_entity, player_entity, camera_entity, npc_entity)

    vn_state = VisualNovelState(game, None)
    set_scene_vn_state(vn_state)

    load_vibrant_shader()

    # Register systems
    world.add_system(SystemPipeline.UPDATE, scene_1_update_system)
    world.add_system(SystemPipeline.RENDER, scene_1_render_system)

    game.set_current_world("main_menu")

    game.run()


if __name__ == "__main__":
    main()
