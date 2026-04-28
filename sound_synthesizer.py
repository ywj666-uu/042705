import pygame
import math
import struct
from settings import *
from typing import Optional, Tuple, List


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
        period = 1.0 / frequency
        phase = (t % period) / period
        return amplitude * (2 * phase - 1.0)
    
    @staticmethod
    def triangle_wave(t: float, frequency: float, amplitude: float = 1.0) -> float:
        period = 1.0 / frequency
        phase = (t % period) / period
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


class Envelope:
    def __init__(self, attack: float = 0.01, decay: float = 0.1, 
                 sustain: float = 0.5, release: float = 0.3):
        self.attack = attack
        self.decay = decay
        self.sustain = sustain
        self.release = release
        
    def get_amplitude(self, t: float, duration: float, note_on: bool = True) -> float:
        if not note_on:
            release_time = t - duration + self.release
            if release_time > 0:
                return max(0, 1.0 - release_time / self.release)
            return self.sustain
            
        if t < self.attack:
            return t / self.attack
            
        t -= self.attack
        if t < self.decay:
            return 1.0 - (1.0 - self.sustain) * (t / self.decay)
            
        return self.sustain


class SoundSynthesizer:
    def __init__(self, sample_rate: int = SAMPLE_RATE, sample_width: int = SAMPLE_WIDTH):
        self.sample_rate = sample_rate
        self.sample_width = sample_width
        
        if sample_width == 1:
            self.max_value = 127
            self.format = 'b'
        elif sample_width == 2:
            self.max_value = 32767
            self.format = 'h'
        else:
            self.max_value = 127
            self.format = 'b'
            
        self.sounds_cache = {}
        self.volume = SOUND_EFFECTS_VOLUME
        
        self.default_envelope = Envelope(attack=0.02, decay=0.1, sustain=0.3, release=0.2)
        self.jump_envelope = Envelope(attack=0.01, decay=0.08, sustain=0.2, release=0.1)
        self.coin_envelope = Envelope(attack=0.01, decay=0.15, sustain=0.5, release=0.2)
        
    def generate_samples(self, frequency_func, duration: float, 
                         envelope: Optional[Envelope] = None,
                         waveform: str = WAVE_SINE,
                         volume_modifier: float = 1.0) -> bytes:
        if envelope is None:
            envelope = self.default_envelope
            
        num_samples = int(duration * self.sample_rate)
        samples = []
        
        waveform_func = self._get_waveform_func(waveform)
        
        for i in range(num_samples):
            t = i / self.sample_rate
            
            if callable(frequency_func):
                freq = frequency_func(t, duration)
            else:
                freq = frequency_func
                
            amplitude = envelope.get_amplitude(t, duration)
            value = waveform_func(t, freq, amplitude)
            
            clamped_value = max(-1.0, min(1.0, value))
            int_value = int(clamped_value * self.max_value * self.volume * volume_modifier)
            
            samples.append(int_value)
            
        return b''.join(struct.pack(self.format, s) for s in samples)
    
    def _get_waveform_func(self, waveform: str):
        if waveform == WAVE_SQUARE:
            return WaveformGenerator.square_wave
        elif waveform == WAVE_SAWTOOTH:
            return WaveformGenerator.sawtooth_wave
        elif waveform == WAVE_TRIANGLE:
            return WaveformGenerator.triangle_wave
        elif waveform == WAVE_NOISE:
            return WaveformGenerator.noise_wave
        else:
            return WaveformGenerator.sine_wave
    
    def create_chirp_sound(self, start_freq: float, end_freq: float, 
                           duration: float, waveform: str = WAVE_SINE,
                           envelope: Optional[Envelope] = None) -> pygame.mixer.Sound:
        cache_key = f"chirp_{start_freq}_{end_freq}_{duration}_{waveform}"
        if cache_key in self.sounds_cache:
            return self.sounds_cache[cache_key]
            
        def freq_func(t, dur):
            progress = t / dur
            return start_freq + (end_freq - start_freq) * progress
            
        samples = self.generate_samples(freq_func, duration, envelope, waveform)
        sound = self._samples_to_sound(samples)
        
        self.sounds_cache[cache_key] = sound
        return sound
    
    def create_tone_sound(self, frequency: float, duration: float,
                          waveform: str = WAVE_SINE,
                          envelope: Optional[Envelope] = None,
                          volume_modifier: float = 1.0) -> pygame.mixer.Sound:
        cache_key = f"tone_{frequency}_{duration}_{waveform}_{volume_modifier}"
        if cache_key in self.sounds_cache:
            return self.sounds_cache[cache_key]
            
        samples = self.generate_samples(frequency, duration, envelope, waveform, volume_modifier)
        sound = self._samples_to_sound(samples)
        
        self.sounds_cache[cache_key] = sound
        return sound
    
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
    
    def generate_sound_by_type(self, sound_type: SoundType) -> pygame.mixer.Sound:
        if sound_type == SoundType.JUMP:
            return self.create_chirp_sound(
                JUMP_FREQ_START, JUMP_FREQ_END, JUMP_DURATION,
                WAVE_SQUARE, self.jump_envelope
            )
        elif sound_type == SoundType.LAND:
            return self.create_chirp_sound(
                LAND_FREQ_START, LAND_FREQ_END, LAND_DURATION,
                WAVE_TRIANGLE, self.default_envelope
            )
        elif sound_type == SoundType.STOMP:
            return self.create_tone_sound(
                STOMP_FREQ, STOMP_DURATION, WAVE_SQUARE,
                self.jump_envelope, volume_modifier=0.8
            )
        elif sound_type == SoundType.COIN:
            coin_env = Envelope(attack=0.01, decay=0.2, sustain=0.4, release=0.15)
            return self.create_chirp_sound(
                COIN_FREQ, COIN_FREQ * 1.5, COIN_DURATION,
                WAVE_SINE, coin_env
            )
        elif sound_type == SoundType.POWERUP:
            power_env = Envelope(attack=0.05, decay=0.15, sustain=0.6, release=0.2)
            return self.create_chirp_sound(
                POWERUP_FREQ_START, POWERUP_FREQ_END, POWERUP_DURATION,
                WAVE_SAWTOOTH, power_env
            )
        elif sound_type == SoundType.REWIND:
            return self.create_tone_sound(
                REWIND_FREQ, REWIND_DURATION, WAVE_SAWTOOTH,
                volume_modifier=0.6
            )
        elif sound_type == SoundType.BOUNCE:
            bounce_env = Envelope(attack=0.01, decay=0.1, sustain=0.3, release=0.15)
            return self.create_chirp_sound(
                BOUNCE_FREQ * 0.8, BOUNCE_FREQ, BOUNCE_DURATION,
                WAVE_SINE, bounce_env
            )
        elif sound_type == SoundType.BREAK:
            return self.create_tone_sound(
                BREAK_FREQ, BREAK_DURATION, WAVE_NOISE,
                volume_modifier=0.7
            )
        elif sound_type == SoundType.HIT:
            hit_env = Envelope(attack=0.01, decay=0.1, sustain=0.2, release=0.1)
            return self.create_chirp_sound(
                200, 100, 0.1, WAVE_SQUARE, hit_env
            )
        elif sound_type == SoundType.DEATH:
            death_env = Envelope(attack=0.05, decay=0.3, sustain=0.2, release=0.4)
            return self.create_chirp_sound(
                400, 50, 0.5, WAVE_SAWTOOTH, death_env
            )
        else:
            return self.create_tone_sound(440, 0.2)
    
    def play_sound(self, sound_type: SoundType) -> Optional[pygame.mixer.Channel]:
        try:
            sound = self.generate_sound_by_type(sound_type)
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
        self.sounds_cache.clear()


synthesizer = SoundSynthesizer()


def get_synthesizer() -> SoundSynthesizer:
    return synthesizer
