"""
Shader System for Visual Novel
Dynamic shader loading and management, inspired by adventure-land.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple, Any
from enum import Enum, auto
from pathlib import Path

import pyray as pr

from .global_shaders import GlobalShaders, get_global_shaders, init_global_shaders


class ShaderType(Enum):
    """Available shader types"""

    BLUR = auto()
    GRAYSCALE = auto()
    SEPIA = auto()
    VIGNETTE = auto()
    BLOOM = auto()
    CUSTOM = auto()


@dataclass
class ShaderUniform:
    """Shader uniform data"""

    name: str
    location: int
    data_type: int = 0


@dataclass
class Shader:
    """Shader wrapper with uniform management"""

    shader_type: ShaderType
    name: str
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

    def set_int(self, name: str, value: int) -> None:
        """Set int uniform"""
        uniform = self.uniforms.get(name)
        if uniform is None:
            return
        int_ptr = pr.ffi.new("int *", value)
        pr.set_shader_value(
            self.handle,
            uniform.location,
            int_ptr,
            pr.ShaderUniformDataType.SHADER_UNIFORM_INT,
        )


@dataclass
class ShaderManager:
    """Manages all shaders"""

    _shaders: Dict[Tuple[ShaderType, str], Shader] = field(default_factory=dict)
    _active_shaders: Dict[ShaderType, str] = field(default_factory=dict)  # type -> name
    _shader_dir: Path = field(default_factory=lambda: Path("assets/shaders"))

    def load_shader(
        self,
        shader_type: ShaderType,
        name: str,
        frag_filename: str,
        uniform_names: Tuple[str, ...] = (),
        vertex_filename: Optional[str] = None,
    ) -> Optional[Shader]:
        """
        Load a shader from file.

        Args:
            shader_type: Type of shader (BLUR, GRAYSCALE, etc.)
            name: Unique name for this shader instance
            frag_filename: Fragment shader file name (e.g., "blur.frag")
            uniform_names: Tuple of uniform names to cache
            vertex_filename: Optional vertex shader file name
        """
        # Check if already loaded
        key = (shader_type, name)
        if key in self._shaders:
            return self._shaders[key]

        # Build paths
        frag_path = self._shader_dir / frag_filename
        vertex_path = ""
        if vertex_filename:
            vertex_path = str(self._shader_dir / vertex_filename)

        if not frag_path.exists():
            print(f"Shader file not found: {frag_path}")
            return None

        try:
            # Load shader
            handle = pr.load_shader(vertex_path, str(frag_path))

            # Register uniforms
            uniforms: Dict[str, ShaderUniform] = {}
            for uniform_name in uniform_names:
                location = pr.get_shader_location(handle, uniform_name)
                if location >= 0:
                    uniforms[uniform_name] = ShaderUniform(
                        name=uniform_name,
                        location=location,
                    )

            shader = Shader(
                shader_type=shader_type,
                name=name,
                handle=handle,
                uniforms=uniforms,
            )

            self._shaders[key] = shader
            print(f"Loaded shader: {name} ({shader_type.name})")
            return shader

        except Exception as e:
            print(f"Failed to load shader {name}: {e}")
            return None

    def get_shader(self, shader_type: ShaderType, name: str) -> Optional[Shader]:
        """Get a loaded shader by type and name"""
        return self._shaders.get((shader_type, name))

    def activate_shader(self, shader_type: ShaderType, name: str) -> bool:
        """
        Activate a shader (mark as currently in use).
        Only one shader per type can be active at a time.
        """
        key = (shader_type, name)
        if key not in self._shaders:
            return False

        self._active_shaders[shader_type] = name
        return True

    def deactivate_shader(self, shader_type: ShaderType) -> None:
        """Deactivate a shader type"""
        if shader_type in self._active_shaders:
            del self._active_shaders[shader_type]

    def is_shader_active(self, shader_type: ShaderType) -> bool:
        """Check if a shader type is currently active"""
        return shader_type in self._active_shaders

    def get_active_shader(self, shader_type: ShaderType) -> Optional[Shader]:
        """Get the currently active shader of a type"""
        name = self._active_shaders.get(shader_type)
        if name:
            return self.get_shader(shader_type, name)
        return None

    def begin_shader_mode(self, shader_type: ShaderType) -> bool:
        """Begin rendering with the active shader of this type"""
        shader = self.get_active_shader(shader_type)
        if shader is None:
            return False
        pr.begin_shader_mode(shader.handle)
        return True

    def end_shader_mode(self) -> None:
        """End shader mode"""
        pr.end_shader_mode()

    def unload_shader(self, shader_type: ShaderType, name: str) -> None:
        """Unload a specific shader"""
        key = (shader_type, name)
        shader = self._shaders.get(key)
        if shader:
            # Deactivate if active
            if self._active_shaders.get(shader_type) == name:
                self.deactivate_shader(shader_type)

            # Unload from GPU
            pr.unload_shader(shader.handle)
            del self._shaders[key]
            print(f"Unloaded shader: {name}")

    def unload_all(self) -> None:
        """Unload all shaders"""
        for shader in self._shaders.values():
            pr.unload_shader(shader.handle)
        self._shaders.clear()
        self._active_shaders.clear()
        print("All shaders unloaded")


# Global instance
_shader_manager: Optional[ShaderManager] = None


def get_shader_manager() -> ShaderManager:
    """Get or create the global shader manager"""
    global _shader_manager
    if _shader_manager is None:
        _shader_manager = ShaderManager()
    return _shader_manager


def reset_shader_manager() -> None:
    """Reset the global shader manager (useful for testing)"""
    global _shader_manager
    if _shader_manager:
        _shader_manager.unload_all()
    _shader_manager = None
