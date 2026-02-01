"""
Animation System
Updates sprite animations frame by frame.
"""

from arepy.ecs import Query, With, Entities
from arepy.engine.renderer.renderer_2d import Renderer2D

from game.components.animation import SpriteAnimation


def animation_system(
    renderer: Renderer2D,
    query: Query[Entities, With[SpriteAnimation]],
) -> None:
    """
    Updates all sprite animations.
    
    For each entity with SpriteAnimation:
    - Accumulates delta time
    - Advances frame when timer exceeds frame_duration
    - Loops animation if enabled
    """
    dt = renderer.get_delta_time()
    
    for entity in query.get_entities():
        anim = entity.get_component(SpriteAnimation)
        
        # Skip if not playing
        if not anim.is_playing:
            continue
        
        # Accumulate time
        anim.timer += dt
        
        # Check if it's time to advance frame
        if anim.timer >= anim.frame_duration:
            # Calculate how many frames to advance
            frames_to_advance = int(anim.timer / anim.frame_duration)
            anim.timer -= anim.frame_duration * frames_to_advance
            
            # Advance frame
            anim.current_frame += frames_to_advance
            
            # Handle looping or stopping
            if anim.current_frame >= anim.total_frames:
                if anim.loop:
                    anim.current_frame = anim.current_frame % anim.total_frames
                else:
                    anim.current_frame = anim.total_frames - 1
                    anim.is_playing = False
