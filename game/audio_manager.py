"""
Audio Manager with Fade In/Out support
Handles music and sound effects with smooth transitions
"""

from pathlib import Path
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum, auto

from arepy import ArepyEngine
from arepy.engine.audio import AudioDevice, ArepyMusic, ArepySound


class FadeState(Enum):
    """Fade transition states"""
    NONE = auto()
    FADE_IN = auto()
    FADE_OUT = auto()


@dataclass
class MusicTrack:
    """Music track with fade support"""
    music: ArepyMusic
    name: str
    target_volume: float = 1.0
    current_volume: float = 0.0
    fade_state: FadeState = FadeState.NONE
    fade_speed: float = 1.0  # Volume change per second
    is_looping: bool = False


class AudioManager:
    """Manages all audio with fade in/out support"""
    
    def __init__(self, game: ArepyEngine):
        self.game = game
        self.audio_device: AudioDevice = game.audio_device
        
        # Music tracks
        self.current_music: Optional[MusicTrack] = None
        self.next_music: Optional[MusicTrack] = None  # For crossfading
        
        # Sound cache
        self.sounds: Dict[str, ArepySound] = {}
        self.music_cache: Dict[str, ArepyMusic] = {}
        
        # Default fade duration
        self.default_fade_duration = 2.0
        
    def load_sound(self, name: str, path: str) -> ArepySound:
        """Load and cache a sound effect"""
        if name not in self.sounds:
            self.sounds[name] = self.audio_device.load_sound(path)
        return self.sounds[name]
    
    def load_music(self, name: str, path: str) -> ArepyMusic:
        """Load and cache a music track"""
        if name not in self.music_cache:
            self.music_cache[name] = self.audio_device.load_music(path)
        return self.music_cache[name]
    
    def play_sound(self, name: str, volume: float = 1.0) -> None:
        """Play a sound effect"""
        if name in self.sounds:
            sound = self.sounds[name]
            self.audio_device.set_sound_volume(sound, volume)
            self.audio_device.play_sound(sound)
    
    def play_music(self, name: str, loop: bool = True, fade_in: bool = True, 
                   fade_duration: float = None, target_volume: float = 1.0) -> None:
        """
        Play music with optional fade in
        
        Args:
            name: Music track name (must be loaded first)
            loop: Whether to loop the music
            fade_in: Whether to fade in
            fade_duration: Fade duration in seconds (uses default if None)
            target_volume: Final volume level (0.0 to 1.0)
        """
        if name not in self.music_cache:
            print(f"Music not loaded: {name}")
            return
        
        music = self.music_cache[name]
        
        # If there's current music, fade it out first
        if self.current_music and self.current_music.fade_state != FadeState.FADE_OUT:
            self.fade_out_music(fade_duration or self.default_fade_duration)
            # Store next music to play after fade out
            self.next_music = MusicTrack(
                music=music,
                name=name,
                target_volume=target_volume,
                current_volume=0.0,
                fade_state=FadeState.FADE_IN if fade_in else FadeState.NONE,
                fade_speed=1.0 / (fade_duration or self.default_fade_duration),
                is_looping=loop
            )
            return
        
        # Start new music
        self.audio_device.play_music(music)
        
        self.current_music = MusicTrack(
            music=music,
            name=name,
            target_volume=target_volume,
            current_volume=0.0 if fade_in else target_volume,
            fade_state=FadeState.FADE_IN if fade_in else FadeState.NONE,
            fade_speed=1.0 / (fade_duration or self.default_fade_duration),
            is_looping=loop
        )
        
        if fade_in:
            self.audio_device.set_music_volume(music, 0.0)
        else:
            self.audio_device.set_music_volume(music, 1.0)
    
    def fade_out_music(self, duration: float = None) -> None:
        """Fade out current music"""
        if not self.current_music:
            return
        
        self.current_music.fade_state = FadeState.FADE_OUT
        self.current_music.fade_speed = 1.0 / (duration or self.default_fade_duration)
    
    def stop_music(self, fade_out: bool = True, fade_duration: float = None) -> None:
        """Stop music with optional fade out"""
        if not self.current_music:
            return
        
        if fade_out:
            self.fade_out_music(fade_duration or self.default_fade_duration)
        else:
            self.audio_device.stop_music(self.current_music.music)
            self.current_music = None
    
    def update(self, dt: float) -> None:
        """Update audio fades"""
        # Update current music fade
        if self.current_music:
            track = self.current_music
            
            if track.fade_state == FadeState.FADE_IN:
                track.current_volume += track.fade_speed * dt
                if track.current_volume >= track.target_volume:
                    track.current_volume = track.target_volume
                    track.fade_state = FadeState.NONE
                self.audio_device.set_music_volume(track.music, track.current_volume)
            
            elif track.fade_state == FadeState.FADE_OUT:
                track.current_volume -= track.fade_speed * dt
                if track.current_volume <= 0.0:
                    track.current_volume = 0.0
                    self.audio_device.stop_music(track.music)
                    track.fade_state = FadeState.NONE
                    self.current_music = None
                    
                    # Start next music if queued
                    if self.next_music:
                        self.audio_device.play_music(self.next_music.music)
                        self.current_music = self.next_music
                        self.next_music = None
                else:
                    self.audio_device.set_music_volume(track.music, track.current_volume)
            
            # Update music stream
            self.audio_device.update_music_stream(track.music)


# Global audio manager instance
_audio_manager: Optional[AudioManager] = None


def get_audio_manager() -> Optional[AudioManager]:
    """Get the global audio manager instance"""
    global _audio_manager
    return _audio_manager


def init_audio_manager(game: ArepyEngine) -> AudioManager:
    """Initialize the global audio manager"""
    global _audio_manager
    _audio_manager = AudioManager(game)
    return _audio_manager
