"""
Visual Novel World Setup
Handles world creation and system registration for the visual novel.

NOTE: This file is kept for compatibility but the main game uses 
VisualNovelState from game.visual_novel.game_state instead.
"""

from arepy import ArepyEngine, SystemPipeline
from arepy.ecs import World

from game.components.visual_novel import VNCamera, VNDialogue
from game.systems.visual_novel import (
    vn_render_system,
    vn_dialogue_update_system,
    vn_camera_update_system,
)
from game.visual_novel.dialogue_integration import (
    DialogueECSBridge,
    dialogue_integration_system,
)
from game.dialogue import DialogueSystem
from game.visual_novel import config
from game.asset_registry import register_assets


def create_visual_novel_world(
    game: ArepyEngine, script_path: str | None = None
) -> tuple[World, DialogueSystem]:
    """
    Create and configure the visual novel world.

    Args:
        game: The ArepyEngine instance
        script_path: Optional path to a dialogue script file.
                    If None, uses the demo script.

    Returns:
        Tuple of (World, DialogueSystem)
    """
    world = game.create_world("visual_novel")

    # Register assets
    register_assets(game)

    # Create camera entity
    world.create_entity().with_component(
        VNCamera(
            zoom=config.CAMERA_ZOOM,
            target_x=0.5,
            target_y=0.5,
        )
    ).build()

    # Create dialogue system
    dialogue_system = DialogueSystem(config.GAME_WIDTH, config.GAME_HEIGHT)

    # Load script from file or use default
    if script_path:
        with open(script_path, "r", encoding="utf-8") as f:
            script_content = f.read()
        dialogue_system.load_script(script_content)
    else:
        # Load default demo script
        default_script_path = f"{config.ASSET_PATH}/scripts/demo_full.dial"
        try:
            with open(default_script_path, "r", encoding="utf-8") as f:
                script_content = f.read()
            dialogue_system.load_script(script_content)
        except FileNotFoundError:
            raise RuntimeError(
                f"No script provided and default script not found at {default_script_path}"
            )

    # Create dialogue entity with bridge
    dialogue_entity = (
        world.create_entity()
        .with_component(
            VNDialogue(
                is_active=True,
            )
        )
        .build()
    )

    # Create bridge and attach to dialogue component
    bridge = DialogueECSBridge(world, dialogue_system)
    dialogue = dialogue_entity.get_component(VNDialogue)
    dialogue.bridge = bridge

    # Start dialogue
    dialogue_system.start()

    # Register systems
    world.add_system(SystemPipeline.UPDATE, dialogue_integration_system)
    world.add_system(SystemPipeline.UPDATE, vn_camera_update_system)
    world.add_system(SystemPipeline.RENDER, vn_render_system)

    return world, dialogue_system
