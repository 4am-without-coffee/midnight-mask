"""
Main Menu World - Telltale Games Style
"""

from game.worlds.main_menu.world import create_main_menu_world
from game.worlds.main_menu.systems import (
    main_menu_update_system,
    main_menu_render_system,
    set_menu_callback,
    get_menu_state,
)

__all__ = [
    "create_main_menu_world",
    "main_menu_update_system",
    "main_menu_render_system",
    "set_menu_callback",
    "get_menu_state",
]
