import pygame
import math
import struct
from typing import Optional, Dict
from config import (
    get_core_settings,
    get_gameplay_settings,
    get_profile_registry,
    get_feature_settings,
    SoundType,
    SoundProfile,
    WaveformType,
    EnvelopeConfig,
)


class WaveformGenerator:
    @staticmethod
    def sine_wave(t: float, frequency: float, amplitude: float = 1.0) -> float:
        return amplitude * math.sin(2 * math.pi * frequency * t)
    
    @staticmethod
    def square_wave(t: float, frequency: float, amplitude: float = 1.0) -> float:
        value = math.sin(2 * math.pi * frequency * t)
        return amplitude * (1.0 if value > 0 else -1.0)
    
    @staticmethod
    def sawtooth_wave(t: float, frequency: float, amplitude: float = 1.0) -> float:
        period = 1.0 / frequency if frequency > 0 else 1.0
        phase = (t % period) / period if period > 0 else 0
        return amplitude * (2 * phase - 1.0)
    
    @staticmethod
    def triangle_wave(t: float, frequency: float, amplitude: float = 1.0) -> float:
        period = 1.0 / frequency if frequency > 0 else 1.0
        phase = (t % period) / period if period > 0 else 0
        if phase < 0.25:
            value = 4 * phase
        elif phase < 0.75:
            value = 2 - 4 * phase
        else:
            value = 4 * phase - 4
        return amplitude * value
    
    @staticmethod
    def noise_wave(t: float, frequency: float = 0.0, amplitude: float = 1.0) -> float:
        import random
        return amplitude * (random.random() * 2 - 1)


class SoundSynthesizer:
    def __init__(self):
        self._core = get_core_settings()
        self._gameplay = get_gameplay_settings()
        self._features = get_feature_settings()
        
        self.sample_rate = 44100
        self.sample_width = 2
        self.max_value = 32767
        self.format = 'h'
        self.volume = 0.7
        
        self._profiles_loaded = False
        self._sounds_cache: Dict[str, pygame.mixer.Sound] = {}
        
        self._load_config()
        
    def _load_config(self):
        audio_config = self._core.loader.load_json("core.json").get("audio", {})
        self.sample_rate = audio_config.get("sample_rate", 44100)
        self.sample_width = audio_config.get("sample_width", 2)
        self.volume = audio_config.get("effects_volume", 0.7)
        
        if self.sample_width == 1:
            self.max_value = 127
            self.format = 'b'
        elif self.sample_width == 2:
            self.max_value = 32767
            self.format = 'h'
            
    def _ensure_profiles_loaded(self):
        if not self._profiles_loaded:
            registry = get_profile_registry()
            registry.load_sound_profiles()
            self._profiles_loaded = True
            
    def _get_waveform_func(self, waveform: WaveformType):
        if waveform == WaveformType.SQUARE:
            return WaveformGenerator.square_wave
        elif waveform == WaveformType.SAWTOOTH:
            return WaveformGenerator.sawtooth_wave
        elif waveform == WaveformType.TRIANGLE:
            return WaveformGenerator.triangle_wave
        elif waveform == WaveformType.NOISE:
            return WaveformGenerator.noise_wave
        else:
            return WaveformGenerator.sine_wave
    
    def generate_samples(self, profile: SoundProfile) -> bytes:
        num_samples = int(profile.duration * self.sample_rate)
        samples = []
        
        waveform_func = self._get_waveform_func(profile.waveform)
        freq_func = profile.get_frequency_func()
        envelope = profile.envelope
        
        for i in range(num_samples):
            t = i / self.sample_rate
            
            freq = freq_func(t, profile.duration)
            amplitude = envelope.get_amplitude(t, profile.duration)
            value = waveform_func(t, freq, amplitude)
            
            clamped_value = max(-1.0, min(1.0, value))
            int_value = int(clamped_value * self.max_value * self.volume * profile.volume_modifier)
            
            samples.append(int_value)
            
        return b''.join(struct.pack(self.format, s) for s in samples)
    
    def _samples_to_sound(self, samples: bytes) -> pygame.mixer.Sound:
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(self.sample_rate, -self.sample_width * 8, 1)
                
            buffer_obj = bytearray(len(samples) * 2)
            for i in range(0, len(samples), 2):
                if i + 1 < len(samples):
                    buffer_obj[i * 2] = samples[i]
                    buffer_obj[i * 2 + 1] = samples[i]
                    buffer_obj[i * 2 + 2] = samples[i + 1]
                    buffer_obj[i * 2 + 3] = samples[i + 1]
                    
            if len(buffer_obj) == 0:
                buffer_obj = samples + samples
                
            return pygame.mixer.Sound(buffer=bytes(buffer_obj))
        except Exception:
            try:
                import array
                sample_array = array.array('h', samples)
                return pygame.mixer.Sound(sample_array)
            except Exception:
                silent_sound = self._create_silent_sound()
                return silent_sound
    
    def _create_silent_sound(self) -> pygame.mixer.Sound:
        silent_samples = bytearray(self.sample_rate // 10 * 2)
        return pygame.mixer.Sound(buffer=bytes(silent_samples))
    
    def _get_profile_id(self, sound_type: SoundType) -> str:
        type_to_profile = {
            SoundType.JUMP: "jump",
            SoundType.LAND: "land",
            SoundType.STOMP: "stomp",
            SoundType.HIT: "hit",
            SoundType.COIN: "coin",
            SoundType.POWERUP: "powerup",
            SoundType.DEATH: "death",
            SoundType.REWIND: "rewind",
            SoundType.BOUNCE: "bounce",
            SoundType.BREAK: "break",
        }
        return type_to_profile.get(sound_type, "jump")
    
    def generate_sound(self, sound_type: SoundType) -> Optional[pygame.mixer.Sound]:
        if not self._features.sound_synthesizer_enabled:
            return None
            
        self._ensure_profiles_loaded()
        
        profile_id = self._get_profile_id(sound_type)
        
        cache_key = f"sound_{profile_id}"
        if cache_key in self._sounds_cache:
            return self._sounds_cache[cache_key]
            
        registry = get_profile_registry()
        profile = registry.get_sound_profile(profile_id)
        
        if profile is None:
            return self._create_fallback_sound(sound_type)
        
        samples = self.generate_samples(profile)
        sound = self._samples_to_sound(samples)
        
        self._sounds_cache[cache_key] = sound
        return sound
    
    def _create_fallback_sound(self, sound_type: SoundType) -> pygame.mixer.Sound:
        samples = self._create_silent_sound()
        return samples
    
    def play_sound(self, sound_type: SoundType) -> Optional[pygame.mixer.Channel]:
        if not self._features.sound_synthesizer_enabled:
            return None
            
        try:
            sound = self.generate_sound(sound_type)
            if sound:
                channel = sound.play()
                return channel
        except Exception:
            pass
        return None
    
    def play_jump(self):
        return self.play_sound(SoundType.JUMP)
    
    def play_land(self):
        return self.play_sound(SoundType.LAND)
    
    def play_stomp(self):
        return self.play_sound(SoundType.STOMP)
    
    def play_coin(self):
        return self.play_sound(SoundType.COIN)
    
    def play_powerup(self):
        return self.play_sound(SoundType.POWERUP)
    
    def play_rewind(self):
        return self.play_sound(SoundType.REWIND)
    
    def play_bounce(self):
        return self.play_sound(SoundType.BOUNCE)
    
    def play_break(self):
        return self.play_sound(SoundType.BREAK)
    
    def play_hit(self):
        return self.play_sound(SoundType.HIT)
    
    def play_death(self):
        return self.play_sound(SoundType.DEATH)
    
    def clear_cache(self):
        self._sounds_cache.clear()
    
    def reload(self):
        self._load_config()
        self._profiles_loaded = False
        self.clear_cache()


_synthesizer_instance: Optional[SoundSynthesizer] = None


def get_synthesizer() -> SoundSynthesizer:
    global _synthesizer_instance
    if _synthesizer_instance is None:
        _synthesizer_instance = SoundSynthesizer()
    return _synthesizer_instance
