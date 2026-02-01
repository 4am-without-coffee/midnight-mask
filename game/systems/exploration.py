"""
Exploration Systems - Simple Version
Handles player movement (A/D only) and interaction.
"""

from arepy.ecs import Query, With, Entities
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.engine.input import Key, MouseButton
from arepy.asset_store import AssetStore
from arepy import Color

from game.components.exploration import Player, Interactable, ExplorationMode, NPC
from game.visual_novel import config


# Global input state (set from main.py)
_input_state = {
    "left": False,
    "right": False,
    "interact": False,
    "mouse_x": 0,
    "mouse_y": 0,
}


def set_input_state(
    left: bool = False,
    right: bool = False,
    interact: bool = False,
    mouse_x: int = 0,
    mouse_y: int = 0,
):
    """Set input state from main.py"""
    _input_state["left"] = left
    _input_state["right"] = right
    _input_state["interact"] = interact
    _input_state["mouse_x"] = mouse_x
    _input_state["mouse_y"] = mouse_y


def player_movement_system(
    renderer: Renderer2D,
    player_query: Query[Entities, With[Player]],
    mode_query: Query[Entities, With[ExplorationMode]],
) -> None:
    """
    Handle player movement input (A and D keys only).
    """
    # Check if we're in exploration mode
    mode_entity = next(iter(mode_query.get_entities()), None)
    if mode_entity:
        mode = mode_entity.get_component(ExplorationMode)
        if not mode.active:
            return

    dt = renderer.get_delta_time()

    for entity in player_query.get_entities():
        player = entity.get_component(Player)

        # Get input - only left/right (A/D)
        dx = 0.0

        if _input_state["left"]:
            dx -= 1.0
        if _input_state["right"]:
            dx += 1.0

        # Apply movement (only horizontal)
        if dx != 0:
            player.move(dx, 0, dt)
        else:
            player.is_moving = False

        # Clamp to screen bounds
        player.x = max(20, min(player.x, config.GAME_WIDTH - 20))


def interaction_detection_system(
    renderer: Renderer2D,
    player_query: Query[Entities, With[Player]],
    interactable_query: Query[Entities, With[Interactable]],
    mode_query: Query[Entities, With[ExplorationMode]],
) -> None:
    """
    Detect when player clicks on interactable NPCs.
    Requires player to be close to the NPC to interact.
    """
    # Check if we're in exploration mode
    mode_entity = next(iter(mode_query.get_entities()), None)
    if not mode_entity:
        return

    mode = mode_entity.get_component(ExplorationMode)
    if not mode.active:
        return

    # Check for interaction input
    if not _input_state["interact"]:
        return

    # Get player position
    player_entity = next(iter(player_query.get_entities()), None)
    if not player_entity:
        return

    player = player_entity.get_component(Player)
    player_x = player.x
    player_y = player.y

    # Get mouse position in game coordinates
    mouse_x = _input_state["mouse_x"]
    mouse_y = _input_state["mouse_y"]

    # Convert screen to game coordinates
    import pyray as pr

    window_width = pr.get_screen_width()
    window_height = pr.get_screen_height()
    scale_x = config.GAME_WIDTH / window_width
    scale_y = config.GAME_HEIGHT / window_height

    game_mouse_x = mouse_x * scale_x
    game_mouse_y = mouse_y * scale_y

    # Check each interactable entity
    for entity in interactable_query.get_entities():
        interactable = entity.get_component(Interactable)

        if not interactable.is_interactable:
            continue

        # Get entity position
        if entity.has_component(NPC):
            npc = entity.get_component(NPC)
            entity_x = npc.x
            entity_y = npc.y
        else:
            entity_x = config.GAME_WIDTH / 2
            entity_y = config.GAME_HEIGHT / 2

        # Check if click is on the NPC (within click radius)
        import math

        click_distance = math.sqrt(
            (game_mouse_x - entity_x) ** 2 + (game_mouse_y - entity_y) ** 2
        )
        click_radius = 80.0  # Generous click area

        if click_distance > click_radius:
            continue

        # Check if player is close enough to interact
        player_distance = math.sqrt(
            (player_x - entity_x) ** 2 + (player_y - entity_y) ** 2
        )

        if player_distance <= interactable.interaction_radius:
            # Trigger interaction
            if interactable.on_interact:
                interactable.on_interact()
            break


def exploration_render_system(
    renderer: Renderer2D,
    asset_store: AssetStore,
    player_query: Query[Entities, With[Player]],
    npc_query: Query[Entities, With[NPC]],
    mode_query: Query[Entities, With[ExplorationMode]],
) -> None:
    """
    Render exploration mode (player, NPCs, background with blur effect).
    """
    # Get mode settings
    mode_entity = next(iter(mode_query.get_entities()), None)
    bg_opacity = 1.0

    if mode_entity:
        mode = mode_entity.get_component(ExplorationMode)
        bg_opacity = mode.background_opacity

    # Render background with opacity
    bg_color = Color(50, 50, 70, int(255 * bg_opacity))
    renderer.clear(bg_color)

    # Render NPCs
    for entity in npc_query.get_entities():
        npc = entity.get_component(NPC)

        try:
            sprite_texture = asset_store.get_texture(f"sprite::{npc.sprite_id}")
            tex_width, tex_height = sprite_texture.get_size()

            # Apply idle animation bounce
            if npc.idle_animation:
                import math
                import time

                bounce = math.sin(time.time() * npc.bounce_speed) * npc.bounce_amplitude
            else:
                bounce = 0

            x = npc.x
            y = npc.y + bounce

            size_w = int(tex_width * npc.scale)
            size_h = int(tex_height * npc.scale)

            # Flip
            src_w = -tex_width if npc.flip_h else tex_width

            renderer.draw_texture_ex(
                sprite_texture,
                Rect(0, 0, src_w, tex_height),
                Rect(x - size_w // 2, y - size_h, size_w, size_h),
                (0, 0),
                0.0,
                Color(255, 255, 255, int(255 * bg_opacity)),
            )
        except Exception:
            # Fallback rectangle
            renderer.draw_rectangle(
                Rect(npc.x - 32, npc.y - 64, 64, 64),
                color=Color(200, 150, 150, int(255 * bg_opacity)),
            )

    # Render player
    for entity in player_query.get_entities():
        player = entity.get_component(Player)

        try:
            sprite_texture = asset_store.get_texture("sprite::player")
            tex_width, tex_height = sprite_texture.get_size()

            # Flip based on facing direction
            src_w = -tex_width if not player.facing_right else tex_width

            renderer.draw_texture_ex(
                sprite_texture,
                Rect(0, 0, src_w, tex_height),
                Rect(
                    player.x - tex_width // 2,
                    player.y - tex_height,
                    tex_width,
                    tex_height,
                ),
                (0, 0),
                0.0,
                Color(255, 255, 255, 255),
            )
        except Exception:
            # Fallback rectangle (green for player)
            renderer.draw_rectangle(
                Rect(player.x - 16, player.y - 32, 32, 32),
                color=Color(100, 200, 100, 255),
            )
