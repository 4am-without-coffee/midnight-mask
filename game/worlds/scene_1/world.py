from typing import Callable
from arepy import ArepyEngine
from arepy.bundle.components import Camera2D
from arepy.math import Vec2
from arepy.ecs import World
from arepy.ecs.entities import Entity

from game.components.sprite_animation import AnimatedSprite, SpritePosition
from game.components.tiled_background import TiledBackground
from game.components.highlight import Highlightable, Clickable, Player
from game.components.shadow import Shadow
from game.visual_novel import config as vn_config


def create_scene_1_world(
    game: ArepyEngine, on_interact_callback: Callable[[], None]
) -> tuple[World, Entity, Entity, Entity, Entity]:
    """
    Create Scene 1 world with all entities.

    Args:
        game: The ArepyEngine instance
        on_interact_callback: Function to call when player interacts with NPC

    Returns:
        Tuple of (world, bg_entity, player_entity, camera_entity, npc_entity)
    """
    world = game.create_world("scene_1")

    # Tiled Background - repeats 3 times
    bg_entity = (
        world.create_entity()
        .with_component(
            TiledBackground(
                image_id="train",
                repeat_count=3,
                parallax=1.0,
            )
        )
        .build()
    )

    # Player (Abby)
    player_entity = (
        world.create_entity()
        .with_component(Player())
        .with_component(
            AnimatedSprite(
                sprite_id="abby",
                frame_width=80,
                frame_height=132,
                total_frames=5,
                frame_duration=0.15,
                scale=0.45,
            )
        )
        .with_component(
            SpritePosition(x=vn_config.GAME_WIDTH / 2, y=vn_config.GAME_HEIGHT / 1.45)
        )
        .with_component(
            Shadow(
                scale_x=1.0,
                scale_y=0.45,  # Flattened
                alpha=50,
                offset_x=20,  # Projected to the right (sun from left)
                offset_y=-20,
            )
        )
        .build()
    )

    # Camera
    camera_entity = (
        world.create_entity()
        .with_component(
            Camera2D(
                target=Vec2(vn_config.GAME_WIDTH / 2, vn_config.GAME_HEIGHT / 2),
                offset=Vec2(vn_config.GAME_WIDTH / 2, vn_config.GAME_HEIGHT / 2),
                zoom=1.0,
            )
        )
        .build()
    )

    # NPC (Homeless - Tomás) - interactable with highlight and shadow
    # Uses original homeless_sheet.png with 4 frames
    npc_entity = (
        world.create_entity()
        .with_component(
            AnimatedSprite(
                sprite_id="homeless",  # homeless_sheet.png (75x75, 4 frames)
                frame_width=75,
                frame_height=75,
                total_frames=4,
                frame_duration=0.2,
                scale=0.7,
            )
        )
        .with_component(SpritePosition(x=220 * 4, y=vn_config.GAME_HEIGHT / 1.5))
        .with_component(
            Shadow(
                scale_x=1.0,
                scale_y=0.35,  # Flattened
                alpha=50,
                offset_x=20,  # Projected to the right (sun from left)
                offset_y=0,
            )
        )
        .with_component(
            Highlightable(
                normal_color=(255, 255, 255, 255),
                hover_color=(255, 255, 255, 255),  # Pure white
                normal_scale=1.0,
                hover_scale=1.0,
                glow_enabled=True,
                glow_layers=4,  # More layers for bigger aura
                glow_alpha=90,  # More visible
                glow_offset=2.0,  # Wider spread
            )
        )
        .with_component(
            Clickable(
                click_radius=40.0,
                on_click=on_interact_callback,
            )
        )
        .build()
    )

    return world, bg_entity, player_entity, camera_entity, npc_entity
