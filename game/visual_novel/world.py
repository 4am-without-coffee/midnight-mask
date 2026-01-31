"""
Visual Novel World Setup
Handles world creation and system registration.
"""

from arepy import ArepyEngine, SystemPipeline
from arepy.ecs import World

from game.visual_novel.components import VNCamera, VNCharacter, VNBackground, VNDialogue
from game.visual_novel.systems import (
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


# Sample dialogue script
SAMPLE_SCRIPT = """

[scene classroom]
[bg classroom_morning]
[fade 1.5 #000000]

[music ambient.mp3 true]

[enter alice left]
[enter bob right]

[flip_h bob]
Alice (happy): Good morning! How are you doing today?

Bob (neutral): I'm doing well, thanks for asking.

[narrate]
The sun was shining through the classroom windows.

[think]
I hope today will be a good day...

[speed 0.03]
Alice (serious): I need [pause 0.5] to tell you something important.

[color #FF0000]
[style shake]
Alice: SOMETHING TERRIBLE HAS HAPPENED!
[clear]

[choice]
- What happened?
  [jump explain]
- I don't want to know
  [jump ignore]
- *Stay silent*
  [jump silence]
[endchoice]

[label explain]
Alice: Someone stole the exam...

[label ignore]
Alice: I understand.
[exit alice]

[label silence]
Alice: ...
[pause 2.0]
Alice: I see.

[slide left 1.0]
[scene hallway]
[bg hallway_afternoon]

[sfx door_open.wav]

[flash 0.3 #FFFFFF]

[fade 2.0]
[scene ending]
[bg sunset]
[fade 2.0 #000000]

[set friendship 10]
[if friendship > 5]
Alice: You're a good friend.
[else]
Alice: I don't know you very well.
[endif]

[wait 3.0]

[stopmusic]
"""


def create_visual_novel_world(game: ArepyEngine) -> World:
    """
    Create and configure the visual novel world.

    Args:
        game: The ArepyEngine instance

    Returns:
        The configured World instance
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

    # Create dialogue system and load script
    dialogue_system = DialogueSystem(config.GAME_WIDTH, config.GAME_HEIGHT)
    dialogue_system.load_script(SAMPLE_SCRIPT)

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

    return world
