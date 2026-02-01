"""
Asset registry for visual novel
Handles registration of all assets including render textures
"""

from arepy import ArepyEngine
from arepy.asset_store import AssetStore
from arepy.engine.renderer.renderer_2d import Renderer2D

from game.visual_novel.config import GAME_WIDTH, GAME_HEIGHT, ASSET_MANIFEST
from game.audio_manager import get_audio_manager


class AssetRegistry:
    """Registry for all visual novel assets"""
    
    def __init__(self, game: ArepyEngine):
        self.game = game
        self.asset_store = game.get_asset_store()
        self.renderer = game.renderer_2d
        
    def register_all(self) -> None:
        """Register all assets"""
        self._register_render_textures()
        self._register_sprites()
        self._register_backgrounds()
        self._register_audio()
        
    def _register_render_textures(self) -> None:
        """Register render textures for low-res rendering"""
        # Main game render texture (320x180)
        self.asset_store.create_render_texture(
            self.renderer,
            "render::game",
            GAME_WIDTH,
            GAME_HEIGHT,
        )
        
    def _register_sprites(self) -> None:
        """Register character sprites from manifest"""
        for sprite_name, path in ASSET_MANIFEST["sprites"].items():
            try:
                self.asset_store.load_texture(
                    self.renderer,
                    f"sprite::{sprite_name}",
                    path
                )
            except Exception as e:
                print(f"Warning: Could not load sprite::{sprite_name}: {e}")
            
    def _register_backgrounds(self) -> None:
        """Register background images from manifest"""
        for bg_name, path in ASSET_MANIFEST["backgrounds"].items():
            try:
                self.asset_store.load_texture(
                    self.renderer,
                    f"bg::{bg_name}",
                    path
                )
            except Exception as e:
                print(f"Warning: Could not load bg::{bg_name}: {e}")
            
    def _register_audio(self) -> None:
        """Register audio files from manifest"""
        audio_mgr = get_audio_manager()
        if audio_mgr is None:
            print("Warning: AudioManager not initialized, skipping audio registration")
            return
            
        # Load all sound effects and music from manifest
        for audio_name, path in ASSET_MANIFEST["audio"].items():
            try:
                if path.endswith('.mp3') or path.endswith('.wav') or path.endswith('.ogg'):
                    if 'music' in path.lower() or audio_name in ['arabesque']:
                        # Load as music
                        audio_mgr.load_music(audio_name, path)
                        print(f"✓ Loaded music: {audio_name}")
                    else:
                        # Load as sound effect
                        audio_mgr.load_sound(audio_name, path)
                        print(f"✓ Loaded sound: {audio_name}")
            except Exception as e:
                print(f"Warning: Could not load audio {audio_name}: {e}")


def register_assets(game: ArepyEngine) -> AssetRegistry:
    """Create and initialize asset registry"""
    registry = AssetRegistry(game)
    registry.register_all()
    return registry
