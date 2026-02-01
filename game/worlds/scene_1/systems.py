"""
Scene 1 Systems
Systems specific to Scene 1 (Exploration with Abby and Homeless)
"""

from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

import pyray as pr

from arepy import ArepyEngine, SystemPipeline
from arepy.engine.renderer.renderer_2d import Renderer2D, Rect
from arepy.bundle.components import Camera2D
from arepy import Color

from game.visual_novel import config as vn_config
from game.visual_novel.game_state import VisualNovelState
from game.audio_manager import get_audio_manager
from game.components.sprite_animation import AnimatedSprite, SpritePosition
from game.components.tiled_background import TiledBackground
from game.components.highlight import Highlightable, Clickable
from game.components.shadow import draw_shadow
from game.systems.tiled_background_render import render_tiled_background
from game.systems.highlight_render import draw_highlighted_entity
from game.shaders import get_global_shaders


@dataclass
class ShaderUniform:
    """Shader uniform data"""

    name: str
    location: int


@dataclass
class Shader:
    """Simple shader wrapper"""

    handle: pr.Shader
    uniforms: Dict[str, ShaderUniform] = field(default_factory=dict)

    def set_float(self, name: str, value: float) -> None:
        """Set float uniform"""
        uniform = self.uniforms.get(name)
        if uniform is None:
            return
        float_ptr = pr.ffi.new("float *", value)
        pr.set_shader_value(
            self.handle,
            uniform.location,
            float_ptr,
            pr.ShaderUniformDataType.SHADER_UNIFORM_FLOAT,
        )

    def set_vec2(self, name: str, value: Tuple[float, float]) -> None:
        """Set vec2 uniform"""
        uniform = self.uniforms.get(name)
        if uniform is None:
            return
        vec2_ptr = pr.ffi.new("float[2]", [value[0], value[1]])
        pr.set_shader_value(
            self.handle,
            uniform.location,
            vec2_ptr,
            pr.ShaderUniformDataType.SHADER_UNIFORM_VEC2,
        )


# Scene state (managed by Scene1World)
_scene_state = {
    "vn_state": None,
    "in_dialogue": False,
    "entities": {},
    "total_time": 0.0,
    "vibrant_shader": None,
}


def load_vibrant_shader():
    """Load the bloom and particles shader for a living world effect"""
    frag_path = "assets/shaders/bloom_particles.frag"

    try:
        handle = pr.load_shader("", frag_path)

        uniforms = {}
        for name in [
            "time",
            "resolution",
            "bloomIntensity",
            "particleIntensity",
            "cameraX",
        ]:
            location = pr.get_shader_location(handle, name)
            if location >= 0:
                uniforms[name] = ShaderUniform(name=name, location=location)

        shader = Shader(handle=handle, uniforms=uniforms)
        _scene_state["vibrant_shader"] = shader
        print("✓ Bloom/particles shader loaded")
        return shader
    except Exception as e:
        print(f"⚠ Failed to load bloom shader: {e}")
        return None


def get_scene_state():
    """Get the current scene state"""
    return _scene_state


def set_scene_vn_state(vn_state):
    """Set the visual novel state"""
    _scene_state["vn_state"] = vn_state


def set_scene_entities(bg_entity, player_entity, camera_entity, npc_entity):
    """Set the scene entities"""
    _scene_state["entities"] = {
        "bg": bg_entity,
        "player": player_entity,
        "camera": camera_entity,
        "npc": npc_entity,
    }


def start_dialogue(script_name="intro.dial"):
    """
    Switch to dialogue mode and load a specific script.

    Args:
        script_name: Name of the script file to load (default: intro.dial)
    """
    _scene_state["in_dialogue"] = True
    vn_state = _scene_state.get("vn_state")
    if vn_state:
        script_path = Path(f"assets/scripts/{script_name}")
        if script_path.exists():
            with open(script_path, "r", encoding="utf-8") as f:
                vn_state.load_script(f.read())
            print(f"✓ Loaded script: {script_name}")
        else:
            print(f"⚠ Script not found: {script_name}")


def end_dialogue(next_script=None):
    """
    Return to exploration mode.

    Args:
        next_script: If provided, will load this script immediately after ending
                    (for chaining scripts)
    """
    # Fade out music before ending dialogue
    audio_mgr = get_audio_manager()
    if audio_mgr and audio_mgr.current_music:
        audio_mgr.stop_music(fade_out=True, fade_duration=1.5)
    
    _scene_state["in_dialogue"] = False
    if next_script:
        start_dialogue(next_script)


def start_tomas_dialogue():
    """Start dialogue with Tomás (the homeless) - called when clicking on him"""
    # Load the complete story: tomas dialogue + choices + ending
    start_dialogue("tomas_complete.dial")


def on_dialogue_end():
    """Called when a dialogue script ends - determines what to do next"""
    vn_state = _scene_state.get("vn_state")
    if not vn_state or not vn_state.dialogue_system:
        end_dialogue()
        return

    # Check what script just ended by checking what was loaded
    # For now, simple logic: if tomas_dialogue ended, continue with choices_city
    # This can be enhanced by tracking which script was loaded
    end_dialogue()  # Return to exploration by default


def scene_1_update_system(renderer: Renderer2D) -> None:
    """Update system for Scene 1"""
    state = _scene_state
    vn_state = state.get("vn_state")
    entities = state.get("entities", {})

    if not vn_state:
        return

    player_entity = entities.get("player")
    camera_entity = entities.get("camera")
    npc_entity = entities.get("npc")
    bg_entity = entities.get("bg")

    game = vn_state.game
    dt = renderer.get_delta_time()
    state["total_time"] += dt

    # Update global shaders time
    get_global_shaders().update(dt)

    if state.get("in_dialogue", False):
        # Dialogue mode
        if vn_state.dialogue_system:
            from arepy.engine.input import Key, MouseButton

            if vn_state.dialogue_system.state.is_waiting_for_choice:
                if game.input.is_key_pressed(Key.NUM_1):
                    vn_state.select_choice_by_index(0)
                elif (
                    vn_state.dialogue_system.state.is_waiting_for_choice
                    and game.input.is_key_pressed(Key.NUM_2)
                ):
                    vn_state.select_choice_by_index(1)

            if game.input.is_mouse_button_pressed(
                MouseButton.LEFT
            ) or game.input.is_key_pressed(Key.SPACE):
                vn_state.on_input()

            # Only end dialogue if it's truly finished (not paused for minigame)
            if not vn_state.dialogue_system.is_active() and not vn_state.dialogue_system.state.is_paused:
                end_dialogue()

            vn_state.update(dt)
        return

    # Exploration mode
    if not player_entity or not camera_entity:
        return

    asset_store = game.get_asset_store()

    # Input
    from arepy.engine.input import Key

    left = game.input.is_key_down(Key.A) or game.input.is_key_down(Key.LEFT)
    right = game.input.is_key_down(Key.D) or game.input.is_key_down(Key.RIGHT)

    # Update player
    player_sprite = player_entity.get_component(AnimatedSprite)
    player_pos = player_entity.get_component(SpritePosition)

    is_moving = left or right

    if left:
        player_pos.x -= 100 * dt
        player_sprite.flip_h = True
    elif right:
        player_pos.x += 100 * dt
        player_sprite.flip_h = False

    # Update animation
    player_sprite.is_playing = is_moving
    if not is_moving:
        player_sprite.set_frame(0)
    else:
        player_sprite.update(dt)

    # Clamp player to level bounds
    if bg_entity:
        tiled_bg = bg_entity.get_component(TiledBackground)
        try:
            bg_tex = asset_store.get_texture(f"bg::{tiled_bg.image_id}")
            bg_w, _ = bg_tex.get_size()
            max_x = (bg_w * tiled_bg.repeat_count) - 40
            player_pos.x = max(40, min(player_pos.x, max_x))
        except:
            player_pos.x = max(40, min(player_pos.x, 280))
    else:
        player_pos.x = max(40, min(player_pos.x, 280))

    # Update camera
    camera = camera_entity.get_component(Camera2D)
    camera.target.x += (player_pos.x - camera.target.x) * 5.0 * dt
    camera.target.y = vn_config.GAME_HEIGHT / 2

    # Update NPC
    if npc_entity:
        npc_sprite = npc_entity.get_component(AnimatedSprite)
        npc_sprite.update(dt)

    # Check hover and clicks on NPC
    from arepy.engine.input import MouseButton
    import pyray as pr

    if npc_entity:
        npc_pos = npc_entity.get_component(SpritePosition)
        npc_sprite = npc_entity.get_component(AnimatedSprite)
        highlight = npc_entity.get_component(Highlightable)
        clickable = npc_entity.get_component(Clickable)

        # Get mouse position with pixel-perfect scaling
        mouse_x, mouse_y = game.input.get_mouse_position()
        screen_w = pr.get_screen_width()
        screen_h = pr.get_screen_height()

        # Calculate same scale factor as rendering
        scale_x_int = screen_w // vn_config.GAME_WIDTH
        scale_y_int = screen_h // vn_config.GAME_HEIGHT
        scale = min(scale_x_int, scale_y_int)
        if scale < 1:
            scale = 1

        scaled_w = vn_config.GAME_WIDTH * scale
        scaled_h = vn_config.GAME_HEIGHT * scale
        offset_x = (screen_w - scaled_w) // 2
        offset_y = (screen_h - scaled_h) // 2

        # Convert screen mouse to game coordinates
        game_mouse_x = (mouse_x - offset_x) / scale
        game_mouse_y = (mouse_y - offset_y) / scale

        cam_x = camera.target.x - vn_config.GAME_WIDTH / 2
        world_mouse_x = game_mouse_x + cam_x

        # Check if mouse is over NPC (using sprite bounds)
        # The sprite is drawn at: screen_y = pos.y + pos.offset_y - render_h
        render_w, render_h = npc_sprite.get_render_size()
        npc_screen_y = npc_pos.y + npc_pos.offset_y - render_h

        is_hovering = (
            world_mouse_x > npc_pos.x - render_w / 2 - 10
            and world_mouse_x < npc_pos.x + render_w / 2 + 10
            and game_mouse_y > npc_screen_y - 10
            and game_mouse_y < npc_screen_y + render_h + 10
        )

        # Update highlight
        if highlight:
            highlight.update(dt, is_hovering)

        # Check clicks (only if hovering and clickable)
        if is_hovering and game.input.is_mouse_button_pressed(MouseButton.LEFT):
            if clickable and clickable.on_click:
                clickable.on_click()


def scene_1_render_system(renderer: Renderer2D) -> None:
    """Render system for Scene 1"""
    state = _scene_state
    vn_state = state.get("vn_state")
    entities = state.get("entities", {})
    total_time = state.get("total_time", 0.0)
    vibrant_shader = state.get("vibrant_shader")

    if not vn_state:
        return

    camera_entity = entities.get("camera")
    npc_entity = entities.get("npc")
    player_entity = entities.get("player")
    bg_entity = entities.get("bg")

    game = vn_state.game
    asset_store = game.get_asset_store()

    if state.get("in_dialogue", False):
        # Dialogue mode
        from game.visual_novel.render_simple import render_visual_novel

        if vn_state.dialogue_system:
            render_visual_novel(
                renderer,
                asset_store,
                vn_state.dialogue_system.scene_manager,
                vn_state.effects,
                renderer.get_delta_time(),
                None,
            )
        vn_state.render_ui()
        return

    if not camera_entity:
        return

    from game.render_context import begin_game_render, end_game_render, get_game_texture
    import pyray as pr

    camera = camera_entity.get_component(Camera2D)
    cam_x = camera.target.x - vn_config.GAME_WIDTH / 2

    # Calculate max camera position based on tiled background
    if bg_entity:
        tiled_bg = bg_entity.get_component(TiledBackground)
        try:
            bg_tex = asset_store.get_texture(f"bg::{tiled_bg.image_id}")
            bg_w, _ = bg_tex.get_size()
            max_scroll = (bg_w * tiled_bg.repeat_count) - vn_config.GAME_WIDTH
            cam_x = max(0, min(cam_x, max_scroll))
        except:
            cam_x = max(0, min(cam_x, vn_config.GAME_WIDTH / 2))
    else:
        cam_x = max(0, min(cam_x, vn_config.GAME_WIDTH / 2))

    begin_game_render(renderer, asset_store)
    renderer.clear(Color(40, 40, 50, 255))

    # Render tiled background
    if bg_entity:
        tiled_bg = bg_entity.get_component(TiledBackground)
        render_tiled_background(renderer, asset_store, tiled_bg, cam_x)

    # Draw shadows first (so they appear under characters)
    if npc_entity:
        draw_shadow(renderer, npc_entity, cam_x, asset_store)
    if player_entity:
        draw_shadow(renderer, player_entity, cam_x, asset_store)

    # Render NPC (with highlight effects)
    if npc_entity:
        draw_highlighted_entity(renderer, asset_store, npc_entity, cam_x, total_time)

    # Render Player (simple, no highlight)
    if player_entity:
        draw_highlighted_entity(renderer, asset_store, player_entity, cam_x, total_time)

    end_game_render(renderer)

    # Apply bloom/particles shader if loaded
    if vibrant_shader:
        vibrant_shader.set_float("time", total_time)
        vibrant_shader.set_vec2(
            "resolution", (vn_config.GAME_WIDTH, vn_config.GAME_HEIGHT)
        )
        vibrant_shader.set_float("bloomIntensity", 0.6)  # God rays + bloom intensity
        vibrant_shader.set_float("particleIntensity", 0.5)  # Dust in light shafts
        vibrant_shader.set_float(
            "cameraX", cam_x
        )  # Camera position for world-space effects

        pr.begin_shader_mode(vibrant_shader.handle)

    # Scale to screen maintaining pixel-perfect aspect ratio
    game_texture = get_game_texture(renderer, asset_store)

    screen_w = pr.get_screen_width()
    screen_h = pr.get_screen_height()

    # Calculate integer scale factor to maintain pixel-perfect rendering
    scale_x = screen_w // vn_config.GAME_WIDTH
    scale_y = screen_h // vn_config.GAME_HEIGHT
    scale = min(scale_x, scale_y)  # Use smaller to fit both dimensions
    if scale < 1:
        scale = 1

    # Calculate centered position with letterboxing/pillarboxing
    scaled_w = vn_config.GAME_WIDTH * scale
    scaled_h = vn_config.GAME_HEIGHT * scale
    offset_x = (screen_w - scaled_w) // 2
    offset_y = (screen_h - scaled_h) // 2

    # Clear letterbox areas with black
    if offset_x > 0 or offset_y > 0:
        pr.draw_rectangle(0, 0, screen_w, screen_h, pr.BLACK)

    # Apply CRT shader effect
    global_shaders = get_global_shaders()
    global_shaders.begin_crt(scaled_w, scaled_h)

    renderer.draw_texture_ex(
        game_texture,
        Rect(0, 0, vn_config.GAME_WIDTH, vn_config.GAME_HEIGHT),
        Rect(offset_x, offset_y, scaled_w, scaled_h),
        (0, 0),
        0.0,
        Color(255, 255, 255, 255),
    )

    global_shaders.end_crt()

    if vibrant_shader:
        pr.end_shader_mode()
