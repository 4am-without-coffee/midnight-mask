"""
ECS Systems for Dialogue System
These systems process entities with dialogue components.
"""

from arepy.ecs import Entities, Query, With
from arepy.engine.renderer.renderer_2d import Renderer2D

from game.components.dialogue import (
    Dialogue, DialogueLine, Choice,
    Character, Transition
)


def dialogue_update_system(
    query: Query[Entities, With[Dialogue]],
    renderer: Renderer2D
):
    """
    Update system for dialogue entities.
    Processes dialogue state and advances through nodes.
    """
    dt = renderer.get_delta_time()
    
    for entity in query.get_entities():
        dialogue = entity.get_component(Dialogue)
        
        if not dialogue.is_active:
            continue
        
        # Update dialogue logic here
        # This would integrate with the DialogueSystem


def dialogue_render_system(
    query: Query[Entities, With[Dialogue, DialogueLine]],
    renderer: Renderer2D
):
    """
    Render system for dialogue entities.
    Renders dialogue text and UI.
    """
    for entity in query.get_entities():
        dialogue = entity.get_component(Dialogue)
        line = entity.get_component(DialogueLine)
        
        if not dialogue.is_active:
            continue
        
        # Render dialogue text here
        # This would integrate with the text renderer


def character_render_system(
    query: Query[Entities, With[Character]],
    renderer: Renderer2D
):
    """
    Render system for character entities.
    Renders characters in the scene.
    """
    for entity in query.get_entities():
        char = entity.get_component(Character)
        
        # Render character sprite here
        # Position based on char.position_x, position_y
        # Apply opacity and scale


def transition_update_system(
    query: Query[Entities, With[Transition]],
    renderer: Renderer2D
):
    """
    Update system for transition effects.
    Updates transition progress.
    """
    dt = renderer.get_delta_time()
    
    for entity in query.get_entities():
        transition = entity.get_component(Transition)
        
        if not transition.is_active:
            continue
        
        # Update transition progress
        transition.progress += dt / transition.duration
        
        if transition.progress >= 1.0:
            transition.progress = 1.0
            transition.is_active = False


def transition_render_system(
    query: Query[Entities, With[Transition]],
    renderer: Renderer2D
):
    """
    Render system for transition effects.
    Renders fade/slide/flash effects.
    """
    for entity in query.get_entities():
        transition = entity.get_component(Transition)
        
        if not transition.is_active:
            continue
        
        # Render transition overlay here
        # Based on transition_type and progress
