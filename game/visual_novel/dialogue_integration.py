"""
Dialogue Integration System
Integrates the dialogue system with ECS entities.
"""

from arepy.ecs import Query, With, Entities
from arepy.engine.renderer.renderer_2d import Renderer2D

from game.visual_novel.components import VNDialogue, VNCharacter
from game.dialogue import DialogueSystem
from game.visual_novel import config


class DialogueECSBridge:
    """Bridge between DialogueSystem and ECS entities"""
    
    def __init__(self, world, dialogue_system: DialogueSystem):
        self.world = world
        self.dialogue_system = dialogue_system
        self.character_entities = {}  # Map character name -> entity
        
        # Set up callbacks on scene_manager
        self.dialogue_system.scene_manager.on_scene_change = self._on_scene_change
        self.dialogue_system.scene_manager.on_character_enter = self._on_character_enter
        self.dialogue_system.scene_manager.on_character_exit = self._on_character_exit
    
    def _on_scene_change(self, old_scene: str, new_scene: str):
        """Handle scene change - clear characters"""
        # Remove all character entities
        for name, entity in self.character_entities.items():
            # TODO: Remove entity from world
            pass
        self.character_entities.clear()
    
    def _on_character_enter(self, name: str):
        """Handle character enter - create ECS entity"""
        char = self.dialogue_system.scene_manager.get_character(name)
        if char:
            # Use the character's actual position
            pos_x = char.position.x
            pos_y = char.position.y
            
            # Create entity
            entity = self.world.create_entity().with_component(VNCharacter(
                name=name,
                sprite_id=f"sprite::{name}",
                position_x=pos_x,
                position_y=pos_y,
                scale=char.position.scale,
                opacity=char.position.opacity,
            )).build()
            
            self.character_entities[name] = entity
    
    def _on_character_exit(self, name: str):
        """Handle character exit - remove ECS entity"""
        if name in self.character_entities:
            # TODO: Remove entity from world
            del self.character_entities[name]
    
    def update(self, dt: float):
        """Update - sync character states from dialogue system to ECS"""
        # Update dialogue system
        self.dialogue_system.update(dt)
        
        # Sync character states
        if self.dialogue_system.scene_manager.current_scene:
            for name, char in self.dialogue_system.scene_manager.current_scene.characters.items():
                if name in self.character_entities:
                    entity = self.character_entities[name]
                    vn_char = entity.get_component(VNCharacter)
                    
                    # Sync properties
                    vn_char.position_x = char.position.x
                    vn_char.position_y = char.position.y
                    vn_char.scale = char.position.scale
                    vn_char.opacity = char.position.opacity
                    vn_char.flip_h = char.flip_h
                    vn_char.flip_w = char.flip_w


def dialogue_integration_system(
    renderer: Renderer2D,
    dialogue_query: Query[Entities, With[VNDialogue]],
) -> None:
    """
    System that updates the dialogue bridge.
    The bridge should be stored in the VNDialogue component.
    """
    dt = renderer.get_delta_time()
    
    for entity in dialogue_query.get_entities():
        dialogue = entity.get_component(VNDialogue)
        if dialogue.is_active and hasattr(dialogue, 'bridge'):
            dialogue.bridge.update(dt)
