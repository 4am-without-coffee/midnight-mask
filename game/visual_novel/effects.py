"""
Visual Novel Effects
Special effects for visual novel like bounce, shake, camera vibration, etc.
"""

import math
import random
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BounceEffect:
    """Bounce/scrumble effect for characters when speaking"""
    is_active: bool = False
    intensity: float = 3.0  # Pixels to bounce (slightly higher for visibility)
    speed: float = 2.0      # Bounces per second - slower for smoother effect
    duration: float = 0.0   # 0 = infinite (until bounce_stop), >0 = auto-stop after seconds
    time: float = 0.0
    elapsed: float = 0.0
    
    def start(self, duration: Optional[float] = None):
        """Start the bounce effect
        
        Args:
            duration: Seconds to auto-stop (None or 0 = infinite)
        """
        self.is_active = True
        self.time = 0.0
        self.elapsed = 0.0
        if duration is not None and duration > 0:
            self.duration = duration
        else:
            self.duration = 0.0  # Infinite
    
    def stop(self):
        """Stop the bounce effect"""
        self.is_active = False
    
    def update(self, dt: float) -> float:
        """
        Update bounce effect and return Y offset.
        
        Returns:
            Y offset in pixels (positive = up, negative = down)
        """
        if not self.is_active:
            return 0.0
        
        self.time += dt
        
        # Auto-stop after duration (if duration > 0)
        if self.duration > 0:
            self.elapsed += dt
            if self.elapsed >= self.duration:
                self.stop()
                return 0.0
        
        # Sine wave bounce
        bounce = math.sin(self.time * self.speed * 2 * math.pi)
        return bounce * self.intensity


@dataclass
class ShakeEffect:
    """Camera/screen shake effect for dramatic moments"""
    is_active: bool = False
    intensity: float = 5.0      # Max pixels to shake
    duration: float = 0.5       # Total duration
    frequency: float = 20.0     # Shakes per second
    
    # Internal state
    elapsed: float = 0.0
    current_offset_x: float = 0.0
    current_offset_y: float = 0.0
    
    def start(self, intensity: Optional[float] = None, duration: Optional[float] = None):
        """
        Start shake effect.
        
        Args:
            intensity: Override default intensity
            duration: Override default duration
        """
        self.is_active = True
        self.elapsed = 0.0
        
        if intensity is not None:
            self.intensity = intensity
        if duration is not None:
            self.duration = duration
    
    def stop(self):
        """Stop shake effect"""
        self.is_active = False
        self.current_offset_x = 0.0
        self.current_offset_y = 0.0
    
    def update(self, dt: float) -> tuple[float, float]:
        """
        Update shake effect.
        
        Returns:
            Tuple of (offset_x, offset_y)
        """
        if not self.is_active:
            return (0.0, 0.0)
        
        self.elapsed += dt
        
        # Check if finished
        if self.elapsed >= self.duration:
            self.stop()
            return (0.0, 0.0)
        
        # Calculate decay (shake reduces over time)
        progress = self.elapsed / self.duration
        decay = 1.0 - progress
        current_intensity = self.intensity * decay
        
        # Random shake
        seed = int(self.elapsed * self.frequency * 1000)
        random.seed(seed)
        
        self.current_offset_x = random.uniform(-current_intensity, current_intensity)
        self.current_offset_y = random.uniform(-current_intensity, current_intensity)
        
        return (self.current_offset_x, self.current_offset_y)


@dataclass
class PulseEffect:
    """Pulse scale effect for emphasis"""
    is_active: bool = False
    base_scale: float = 1.0
    pulse_amount: float = 0.1
    speed: float = 5.0
    duration: float = 1.0  # Auto-stop after this many seconds (0 = infinite)
    time: float = 0.0
    elapsed: float = 0.0
    
    def start(self, duration: Optional[float] = None):
        """Start pulse effect
        
        Args:
            duration: Seconds to auto-stop (None = use default)
        """
        self.is_active = True
        self.time = 0.0
        self.elapsed = 0.0
        if duration is not None:
            self.duration = duration
    
    def stop(self):
        """Stop pulse effect"""
        self.is_active = False
    
    def update(self, dt: float) -> float:
        """
        Update pulse effect and return scale multiplier.
        
        Returns:
            Scale multiplier (1.0 = normal, 1.1 = 10% bigger)
        """
        if not self.is_active:
            return self.base_scale
        
        self.time += dt
        self.elapsed += dt
        
        # Auto-stop after duration (if duration > 0)
        if self.duration > 0 and self.elapsed >= self.duration:
            self.stop()
            return self.base_scale
        
        # Sine wave pulse
        pulse = math.sin(self.time * self.speed * 2 * math.pi)
        scale = self.base_scale + (pulse * self.pulse_amount)
        
        return scale


@dataclass
class FlashEffect:
    """Screen flash effect"""
    is_active: bool = False
    color: tuple[int, int, int, int] = (255, 255, 255, 255)
    duration: float = 0.3
    elapsed: float = 0.0
    
    def start(self, color: Optional[tuple] = None, duration: Optional[float] = None):
        """Start flash effect"""
        self.is_active = True
        self.elapsed = 0.0
        
        if color is not None:
            self.color = color
        if duration is not None:
            self.duration = duration
    
    def update(self, dt: float) -> Optional[tuple[int, int, int, int]]:
        """
        Update flash effect.
        
        Returns:
            Current flash color with alpha, or None if finished
        """
        if not self.is_active:
            return None
        
        self.elapsed += dt
        
        if self.elapsed >= self.duration:
            self.stop()
            return None
        
        # Fade out
        progress = self.elapsed / self.duration
        alpha = int(self.color[3] * (1.0 - progress))
        
        return (self.color[0], self.color[1], self.color[2], alpha)
    
    def stop(self):
        """Stop flash effect"""
        self.is_active = False


@dataclass
class EffectsManager:
    """Manages all visual effects"""
    bounce: BounceEffect = field(default_factory=BounceEffect)
    shake: ShakeEffect = field(default_factory=ShakeEffect)
    pulse: PulseEffect = field(default_factory=PulseEffect)
    flash: FlashEffect = field(default_factory=FlashEffect)
    
    # Character-specific effects
    character_bounce: dict[str, BounceEffect] = field(default_factory=dict)
    character_pulse: dict[str, PulseEffect] = field(default_factory=dict)
    
    def start_character_bounce(self, character_name: str, duration: Optional[float] = None):
        """Start bounce effect for a specific character
        
        Args:
            character_name: Name of the character
            duration: Seconds to auto-stop (None = infinite)
        """
        if character_name not in self.character_bounce:
            self.character_bounce[character_name] = BounceEffect()
        self.character_bounce[character_name].start(duration=duration)
    
    def stop_character_bounce(self, character_name: str):
        """Stop bounce effect for a specific character"""
        if character_name in self.character_bounce:
            self.character_bounce[character_name].stop()
    
    def start_character_pulse(self, character_name: str, duration: Optional[float] = None):
        """Start pulse effect for a specific character
        
        Args:
            character_name: Name of the character
            duration: Seconds to auto-stop (None = use default from PulseEffect)
        """
        if character_name not in self.character_pulse:
            self.character_pulse[character_name] = PulseEffect()
        self.character_pulse[character_name].start(duration=duration)
    
    def stop_character_pulse(self, character_name: str):
        """Stop pulse effect for a specific character"""
        if character_name in self.character_pulse:
            self.character_pulse[character_name].stop()
    
    def get_character_bounce_offset(self, character_name: str, dt: float) -> float:
        """Get bounce offset for a character"""
        if character_name in self.character_bounce:
            return self.character_bounce[character_name].update(dt)
        return 0.0
    
    def get_character_pulse_scale(self, character_name: str, dt: float) -> float:
        """Get pulse scale for a character"""
        if character_name in self.character_pulse:
            return self.character_pulse[character_name].update(dt)
        return 1.0
    
    def start_shake(self, intensity: float = 5.0, duration: float = 0.5):
        """Start camera shake"""
        self.shake.start(intensity=intensity, duration=duration)
    
    def update(self, dt: float) -> tuple[float, float]:
        """
        Update all effects.
        
        Returns:
            Camera shake offset (x, y)
        """
        # Update shake and return camera offset
        shake_x, shake_y = self.shake.update(dt)
        
        # Update other effects (they maintain their own state)
        self.pulse.update(dt)
        self.flash.update(dt)
        
        for bounce in self.character_bounce.values():
            bounce.update(dt)
        
        for pulse in self.character_pulse.values():
            pulse.update(dt)
        
        return (shake_x, shake_y)
