"""
Conversation System
Emotional regulation minigame systems
"""

import math
import random
from typing import Optional

import pyray as pr

from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy import Color

from game.visual_novel import config as vn_config
from game.render_context import begin_game_render, end_game_render, get_game_texture
from game.shaders import get_global_shaders

from .components import (
    ConversationState,
    ConversationUI,
    CallPhase,
    CallDifficulty,
)


# ============================================
# GLOBAL STATE
# ============================================

_conv_state: Optional[ConversationState] = None
_conv_ui: Optional[ConversationUI] = None
_game_ref = None
_time_accumulator: float = 0.0


def get_conv_state() -> ConversationState:
    global _conv_state
    if _conv_state is None:
        _conv_state = ConversationState()
    return _conv_state


def get_conv_ui() -> ConversationUI:
    global _conv_ui
    if _conv_ui is None:
        _conv_ui = ConversationUI()
    return _conv_ui


def init_conversation_minigame(game):
    global _game_ref
    _game_ref = game
    state = get_conv_state()
    state.phase = CallPhase.IDLE
    print("✓ Conversation minigame initialized")


def start_conversation(difficulty: CallDifficulty = CallDifficulty.TENSE):
    state = get_conv_state()
    state.start_call(difficulty)
    print(
        f"📱 Dialing... Topic: {state.current_topic.name if state.current_topic else 'Unknown'}"
    )


# ============================================
# UPDATE SYSTEM
# ============================================


def conversation_update_system(renderer: Renderer2D) -> None:
    global _time_accumulator
    state = get_conv_state()
    dt = renderer.get_delta_time()
    _time_accumulator += dt

    is_pressing = pr.is_key_down(pr.KeyboardKey.KEY_SPACE) or pr.is_mouse_button_down(
        pr.MouseButton.MOUSE_BUTTON_LEFT
    )

    if state.phase == CallPhase.IDLE:
        if is_pressing:
            start_conversation()

    elif state.phase == CallPhase.DIALING:
        state.time_elapsed += dt
        if state.time_elapsed > 1.0:
            state.phase = CallPhase.WAITING
            state.wait_time = 0.0

    elif state.phase == CallPhase.WAITING:
        state.wait_time += dt
        if state._pickup_target == 0.0:
            state._pickup_target = 1.5 + random.random() * 2.0

        if state.wait_time >= state._pickup_target:
            state.phase = CallPhase.PICKUP
            state.pickup_timer = 1.0
            state.shake_amount = 0.05
            state._pickup_target = 0.0  # reset for next time

    elif state.phase == CallPhase.PICKUP:
        state.pickup_timer -= dt
        state.shake_amount = 0.03 + math.sin(_time_accumulator * 30) * 0.02
        if is_pressing:
            state.phase = CallPhase.CONVERSATION
            state.shake_amount = 0.0
            state.honesty = 0.4
        elif state.pickup_timer <= 0:
            state.phase = CallPhase.FAILURE

    elif state.phase == CallPhase.CONVERSATION:
        _update_conversation_logic(state, dt, is_pressing)

    elif state.phase == CallPhase.SUCCESS:
        if is_pressing and state.on_success:
            state.on_success(state.time_elapsed)

    elif state.phase == CallPhase.FAILURE:
        if is_pressing and state.on_failure:
            state.on_failure()

    if pr.is_key_pressed(pr.KeyboardKey.KEY_ESCAPE) and state.on_exit:
        state.on_exit()


def _update_conversation_logic(state: ConversationState, dt: float, is_pressing: bool):
    ui = get_conv_ui()

    # Composure Bar (Player)
    if is_pressing:
        state.composure_velocity += state.focus_force * dt * 2
    else:
        state.composure_velocity -= state.gravity * dt

    state.composure_position += state.composure_velocity * dt
    state.composure_position = max(0, min(1, state.composure_position))
    if state.composure_position <= 0 or state.composure_position >= 1:
        state.composure_velocity *= 0.3

    # Emotional Tension (Erratic movement)
    if state.current_topic:
        topic = state.current_topic
        state.tension_timer -= dt
        if state.tension_timer <= 0:
            state.tension_target = 0.2 + random.random() * 0.6
            state.tension_timer = 0.5 + random.random() * 0.8

        # Smoothly move towards target
        diff = state.tension_target - state.tension_position
        state.tension_velocity += diff * topic.volatility * dt * 10
        state.tension_velocity *= 0.9  # Friction
        state.tension_position += state.tension_velocity * dt
        state.tension_position = max(0.1, min(0.9, state.tension_position))

    # Honesty Progress
    in_focus = state.is_in_focus()
    if in_focus:
        state.honesty += state.gain_rate * dt
        ui.pulse = min(1.0, ui.pulse + dt * 5)
    else:
        state.honesty -= state.drain_rate * dt
        ui.pulse = max(0.0, ui.pulse - dt * 3)

    state.honesty = max(0, min(1, state.honesty))

    if state.honesty >= 1.0:
        state.phase = CallPhase.SUCCESS
        # Auto-trigger success callback after a short delay
        if state.on_success:
            state.on_success(state.time_elapsed)
    elif state.honesty <= 0:
        state.phase = CallPhase.FAILURE
        # Auto-trigger failure callback after a short delay
        if state.on_failure:
            state.on_failure()


# ============================================
# RENDER SYSTEM
# ============================================


def conversation_render_system(renderer: Renderer2D) -> None:
    global _game_ref
    if _game_ref is None:
        return

    state = get_conv_state()
    ui = get_conv_ui()
    asset_store = _game_ref.get_asset_store()

    begin_game_render(renderer, asset_store)
    renderer.clear(Color(25, 20, 35, 255))  # Dark plum

    # Background Grid / City Lights
    _draw_bg_effect(renderer)

    if state.phase == CallPhase.IDLE:
        _draw_centered_text(renderer, "THE CALL", 50, 20, Color(255, 255, 255, 255))
        _draw_centered_text(
            renderer, "Abby, you need to say it.", 80, 8, Color(180, 180, 200, 255)
        )
        pulse = int(128 + math.sin(_time_accumulator * 3) * 127)
        _draw_centered_text(
            renderer, "Touch to dial Mom", 120, 10, Color(200, 200, 255, pulse)
        )

    elif state.phase == CallPhase.DIALING:
        _draw_centered_text(renderer, "DIALING...", 80, 12, Color(255, 255, 255, 255))

    elif state.phase == CallPhase.WAITING:
        _draw_centered_text(
            renderer,
            "RINGING" + "." * (int(_time_accumulator * 2) % 4),
            80,
            12,
            Color(200, 200, 250, 200),
        )

    elif state.phase == CallPhase.PICKUP:
        pulse = int(255 * abs(math.sin(_time_accumulator * 10)))
        _draw_centered_text(
            renderer, "INCOMING VOICE!", 70, 14, Color(255, 255, 150, pulse)
        )
        _draw_centered_text(
            renderer, "Stay calm and answer.", 95, 8, Color(255, 255, 255, 255)
        )

    elif state.phase == CallPhase.CONVERSATION:
        _draw_convo_ui(renderer, state, ui)

    elif state.phase == CallPhase.SUCCESS:
        _draw_centered_text(renderer, "SINCERITY", 60, 20, Color(150, 255, 150, 255))
        _draw_centered_text(
            renderer, "You told the truth.", 90, 10, Color(255, 255, 255, 255)
        )
        _draw_centered_text(
            renderer, "The mask feels lighter.", 110, 8, Color(200, 200, 200, 200)
        )

    elif state.phase == CallPhase.FAILURE:
        _draw_centered_text(renderer, "SILENCE", 60, 20, Color(255, 100, 100, 255))
        _draw_centered_text(renderer, "You hung up.", 90, 10, Color(255, 255, 255, 255))
        _draw_centered_text(
            renderer, "The mask stays on.", 110, 8, Color(200, 200, 200, 200)
        )

    end_game_render(renderer)
    _draw_to_screen(renderer, state, asset_store)


def _draw_bg_effect(renderer: Renderer2D):
    for i in range(5):
        y = int(_time_accumulator * 20 + i * 40) % vn_config.GAME_HEIGHT
        renderer.draw_rectangle(
            Rect(0, y, vn_config.GAME_WIDTH, 1), Color(255, 255, 255, 20)
        )


def _draw_convo_ui(renderer: Renderer2D, state: ConversationState, ui: ConversationUI):
    # Bar container (Phone frame)
    bx, by, bw, bh = ui.bar_x, ui.bar_y, ui.bar_width, ui.bar_total_height
    renderer.draw_rectangle(
        Rect(bx - 4, by - 4, bw + 8, bh + 8), Color(40, 40, 50, 255)
    )
    renderer.draw_rectangle(Rect(bx, by, bw, bh), Color(10, 10, 15, 255))

    # Composure Bar (Player)
    ch = int(state.composure_height * bh)
    cy = by + bh - int(state.composure_position * bh) - ch // 2

    if ui.pulse > 0:
        glow_a = int(ui.pulse * 100)
        renderer.draw_rectangle(
            Rect(bx - 2, cy - 2, bw + 4, ch + 4), Color(255, 255, 255, glow_a)
        )

    comp_color = (
        Color(100, 255, 150, 255) if state.is_in_focus() else Color(80, 150, 100, 200)
    )
    renderer.draw_rectangle(Rect(bx, cy, bw, ch), comp_color)

    # Tension Pointer
    ty = by + bh - int(state.tension_position * bh)
    renderer.draw_rectangle(Rect(bx + 2, ty - 2, bw - 4, 4), Color(255, 50, 50, 255))

    # Honesty Meter
    mx, my, mw, mh = 20, by, 10, bh
    renderer.draw_rectangle(
        Rect(mx - 2, my - 2, mw + 4, mh + 4), Color(40, 40, 50, 255)
    )
    renderer.draw_rectangle(Rect(mx, my, mw, mh), Color(10, 10, 15, 255))

    h_fill = int(state.honesty * mh)
    h_color = (
        Color(255, 200, 50, 255) if state.honesty > 0.3 else Color(255, 50, 50, 255)
    )
    renderer.draw_rectangle(Rect(mx, my + mh - h_fill, mw, h_fill), h_color)

    # Text
    topic_name = state.current_topic.name if state.current_topic else "..."
    renderer.draw_text(f"TOPIC: {topic_name}", (20, 20), 10, Color(255, 255, 255, 255))
    _draw_centered_text(renderer, "HOLD FOCUS", 155, 8, Color(150, 150, 180, 150))


def _draw_to_screen(renderer: Renderer2D, state: ConversationState, asset_store):
    game_texture = get_game_texture(renderer, asset_store)

    window_width = pr.get_screen_width()
    window_height = pr.get_screen_height()

    # Calculate integer scale factor (pixel-perfect)
    scale_x = window_width // vn_config.GAME_WIDTH
    scale_y = window_height // vn_config.GAME_HEIGHT
    scale = max(1, min(scale_x, scale_y))

    scaled_width = vn_config.GAME_WIDTH * scale
    scaled_height = vn_config.GAME_HEIGHT * scale
    offset_x = (window_width - scaled_width) // 2
    offset_y = (window_height - scaled_height) // 2

    if state.shake_amount > 0:
        offset_x += int(random.uniform(-1, 1) * state.shake_amount * 20)
        offset_y += int(random.uniform(-1, 1) * state.shake_amount * 20)

    # Shaders
    gs = get_global_shaders()
    gs.update(renderer.get_delta_time())
    gs.begin_crt(scaled_width, scaled_height)

    renderer.draw_texture_ex(
        game_texture,
        Rect(0, 0, vn_config.GAME_WIDTH, -vn_config.GAME_HEIGHT),
        Rect(offset_x, offset_y, scaled_width, scaled_height),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )

    gs.end_crt()


def _draw_centered_text(
    renderer: Renderer2D, text: str, y: int, size: int, color: Color
):
    tw = renderer.measure_text(text, size)
    renderer.draw_text(text, ((vn_config.GAME_WIDTH - tw) // 2, y), size, color)
