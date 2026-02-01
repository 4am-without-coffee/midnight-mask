"""
Global Shader Manager
Manages shaders that are shared across all scenes.
"""

from typing import Optional
import pyray as pr


class GlobalShaders:
    """Singleton for managing global shaders"""

    _instance: Optional["GlobalShaders"] = None

    def __init__(self):
        self.crt_shader = None
        self.time: float = 0.0
        self._initialized = False

    @classmethod
    def get_instance(cls) -> "GlobalShaders":
        if cls._instance is None:
            cls._instance = GlobalShaders()
        return cls._instance

    def initialize(self):
        """Load all global shaders"""
        if self._initialized:
            return

        try:
            self.crt_shader = pr.load_shader("", "assets/shaders/crt_menu.frag")
            print("✓ CRT shader loaded")
        except Exception as e:
            print(f"Warning: Could not load CRT shader: {e}")
            self.crt_shader = None

        self._initialized = True

    def update(self, dt: float):
        """Update shader time"""
        self.time += dt

    def begin_crt(self, width: int, height: int):
        """Begin CRT shader mode"""
        if self.crt_shader and self.crt_shader.id > 0:
            pr.begin_shader_mode(self.crt_shader)

            # Set uniforms
            time_loc = pr.get_shader_location(self.crt_shader, "time")
            resolution_loc = pr.get_shader_location(self.crt_shader, "resolution")

            pr.set_shader_value(
                self.crt_shader,
                time_loc,
                pr.ffi.new("float *", self.time),
                pr.ShaderUniformDataType.SHADER_UNIFORM_FLOAT,
            )
            pr.set_shader_value(
                self.crt_shader,
                resolution_loc,
                pr.ffi.new("float[2]", [float(width), float(height)]),
                pr.ShaderUniformDataType.SHADER_UNIFORM_VEC2,
            )
            return True
        return False

    def end_crt(self):
        """End CRT shader mode"""
        if self.crt_shader and self.crt_shader.id > 0:
            pr.end_shader_mode()

    def cleanup(self):
        """Unload all shaders"""
        if self.crt_shader:
            pr.unload_shader(self.crt_shader)
            self.crt_shader = None
        self._initialized = False


def get_global_shaders() -> GlobalShaders:
    """Get the global shaders singleton"""
    return GlobalShaders.get_instance()


def init_global_shaders():
    """Initialize global shaders - call once at game start"""
    get_global_shaders().initialize()
