"""
Render context for visual novel - handles low-res rendering
"""

from typing import Optional

from arepy.asset_store import AssetStore
from arepy.engine.renderer.renderer_2d import ArepyTexture, Renderer2D

from game.visual_novel.config import GAME_WIDTH, GAME_HEIGHT

_game_texture: Optional[ArepyTexture] = None


def get_game_texture(renderer: Renderer2D, asset_store: AssetStore) -> ArepyTexture:
    """Get the game render texture from asset store (must be registered first)."""
    global _game_texture
    if _game_texture is None:
        # Try to get from asset store (should be registered by AssetRegistry)
        try:
            _game_texture = asset_store.get_texture("render::game")
        except Exception:
            # Fallback: create if not registered
            _game_texture = asset_store.create_render_texture(
                renderer,
                "render::game",
                GAME_WIDTH,
                GAME_HEIGHT,
            )
    return _game_texture


def begin_game_render(renderer: Renderer2D, asset_store: AssetStore) -> None:
    """Begin rendering to the game texture (320x180)."""
    texture = get_game_texture(renderer, asset_store)
    renderer.bind_render_texture(texture)


def end_game_render(renderer: Renderer2D) -> None:
    """End rendering to the game texture."""
    renderer.unbind_render_texture()
