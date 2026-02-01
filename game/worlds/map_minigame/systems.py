"""
Map Minigame Systems
Logic for connecting points on a map.
"""

import math
import random
from typing import Optional

import pyray as pr
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy import Color
from arepy.math import Vec2

from game.visual_novel import config as vn_config
from game.render_context import begin_game_render, end_game_render, get_game_texture
from game.shaders import get_global_shaders
from .components import MapState, MapPoint

_map_state: Optional[MapState] = None
_game_ref = None


def init_map_minigame(game) -> None:
    global _game_ref
    _game_ref = game
    # Pre-initialize the state
    _ = get_map_state()
    print("✓ Map minigame initialized")


def get_map_state() -> MapState:
    global _map_state
    if _map_state is None:
        _map_state = MapState()
    return _map_state


def map_update_system(renderer: Renderer2D) -> None:
    state = get_map_state()
    if not state.is_active or state.is_completed or state.is_failed:
        return

    dt = renderer.get_delta_time()
    state.time_left -= dt

    if state.time_left <= 0:
        state.is_failed = True
        if state.on_failure:
            state.on_failure()
        return

    # Mouse interaction (Normalized to game resolution)
    m_pos = pr.get_mouse_position()
    win_w = pr.get_screen_width()
    win_h = pr.get_screen_height()

    # Calculate screen to game coords
    scale = min(win_w / vn_config.GAME_WIDTH, win_h / vn_config.GAME_HEIGHT)
    ox = (win_w - vn_config.GAME_WIDTH * scale) / 2
    oy = (win_h - vn_config.GAME_HEIGHT * scale) / 2

    gx = (m_pos.x - ox) / scale
    gy = (m_pos.y - oy) / scale
    game_m_pos = Vec2(gx, gy)

    if pr.is_mouse_button_pressed(pr.MouseButton.MOUSE_BUTTON_LEFT):
        # Start connecting if near the first point or continuation
        target_point = state.points[state.current_point_index]
        tp_px = Vec2(
            target_point.position.x * vn_config.GAME_WIDTH,
            target_point.position.y * vn_config.GAME_HEIGHT,
        )

        if game_m_pos.distance_to(tp_px) < 20:
            state.is_dragging = True
            state.path = [tp_px]

    if state.is_dragging:
        state.path.append(game_m_pos)

        # Check if reached next point
        if state.current_point_index < len(state.points):
            target_point = state.points[state.current_point_index]
            tp_px = Vec2(
                target_point.position.x * vn_config.GAME_WIDTH,
                target_point.position.y * vn_config.GAME_HEIGHT,
            )

            if game_m_pos.distance_to(tp_px) < 15:
                target_point.is_reached = True
                state.current_point_index += 1

                if state.current_point_index >= len(state.points):
                    state.is_completed = True
                    state.is_dragging = False
                    if state.on_success:
                        state.on_success()

        if pr.is_mouse_button_released(pr.MouseButton.MOUSE_BUTTON_LEFT):
            state.is_dragging = False
            if not state.is_completed:
                # Reset progress if let go too early?
                # For easier gameplay, let's just stop drawing but keep points
                pass


def map_render_system(renderer: Renderer2D) -> None:
    global _game_ref
    if _game_ref is None:
        return

    state = get_map_state()
    asset_store = _game_ref.get_asset_store()
    begin_game_render(renderer, asset_store)
    renderer.clear(Color(30, 30, 45, 255))

    # Draw Map Background (Conceptual)
    renderer.draw_rectangle(
        Rect(10, 10, vn_config.GAME_WIDTH - 20, vn_config.GAME_HEIGHT - 20),
        Color(50, 50, 70, 255),
    )

    # Draw Connections
    if len(state.path) > 1:
        for i in range(len(state.path) - 1):
            p1 = state.path[i]
            p2 = state.path[i + 1]
            # arepy doesn't have draw_line yet in Renderer2D reliably? Or maybe it has draw_rectangle as workaround
            # Let's use drawing logic
            pr.draw_line_v(
                pr.Vector2(p1.x, p1.y),
                pr.Vector2(p2.x, p2.y),
                pr.Color(200, 200, 100, 255),
            )

    # Draw Points
    for i, p in enumerate(state.points):
        px = p.position.x * vn_config.GAME_WIDTH
        py = p.position.y * vn_config.GAME_HEIGHT
        color = Color(100, 255, 100, 255) if p.is_reached else Color(255, 255, 255, 255)
        renderer.draw_circle((int(px), int(py)), 5, color)
        renderer.draw_text(
            str(i + 1), (int(px) - 3, int(py) - 15), 10, Color(255, 255, 255, 200)
        )

    # Draw Timer
    timer_w = (state.time_left / state.time_limit) * 100
    renderer.draw_rectangle(
        Rect(vn_config.GAME_WIDTH // 2 - 50, 20, 100, 5), Color(50, 0, 0, 255)
    )
    renderer.draw_rectangle(
        Rect(vn_config.GAME_WIDTH // 2 - 50, 20, int(timer_w), 5),
        Color(255, 50, 50, 255),
    )

    renderer.draw_text(
        "DRAW TO STATION",
        (vn_config.GAME_WIDTH // 2 - 40, 5),
        8,
        Color(255, 255, 255, 255),
    )

    end_game_render(renderer)
    _draw_to_screen(renderer, state, asset_store)


def _draw_to_screen(renderer: Renderer2D, state: MapState, asset_store):
    game_texture = get_game_texture(renderer, asset_store)
    win_w = pr.get_screen_width()
    win_h = pr.get_screen_height()
    scale = max(1, min(win_w // vn_config.GAME_WIDTH, win_h // vn_config.GAME_HEIGHT))

    sw = vn_config.GAME_WIDTH * scale
    sh = vn_config.GAME_HEIGHT * scale
    ox = (win_w - sw) // 2
    oy = (win_h - sh) // 2

    gs = get_global_shaders()
    gs.update(renderer.get_delta_time())
    gs.begin_crt(sw, sh)

    renderer.draw_texture_ex(
        game_texture,
        Rect(0, 0, vn_config.GAME_WIDTH, -vn_config.GAME_HEIGHT),
        Rect(ox, oy, sw, sh),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )
    gs.end_crt()
