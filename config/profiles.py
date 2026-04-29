from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum, auto
import random
import math


class WaveformType(Enum):
    SINE = "sine"
    SQUARE = "square"
    SAWTOOTH = "sawtooth"
    TRIANGLE = "triangle"
    NOISE = "noise"


@dataclass
class EnvelopeConfig:
    attack: float = 0.01
    decay: float = 0.1
    sustain: float = 0.5
    release: float = 0.2
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'EnvelopeConfig':
        return cls(
            attack=data.get("attack", 0.01),
            decay=data.get("decay", 0.1),
            sustain=data.get("sustain", 0.5),
            release=data.get("release", 0.2)
        )
    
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


@dataclass
class SoundProfile:
    profile_id: str
    waveform: WaveformType
    frequency_start: float
    frequency_end: float
    duration: float
    envelope: EnvelopeConfig
    volume_modifier: float = 1.0
    
    @classmethod
    def from_dict(cls, profile_id: str, data: Dict[str, Any]) -> 'SoundProfile':
        waveform_str = data.get("waveform", "sine")
        waveform = WaveformType(waveform_str)
        
        envelope_data = {
            "attack": data.get("attack", 0.01),
            "decay": data.get("decay", 0.1),
            "sustain": data.get("sustain", 0.5),
            "release": data.get("release", 0.2)
        }
        
        return cls(
            profile_id=profile_id,
            waveform=waveform,
            frequency_start=data.get("frequency_start", 440),
            frequency_end=data.get("frequency_end", 440),
            duration=data.get("duration", 0.2),
            envelope=EnvelopeConfig.from_dict(envelope_data),
            volume_modifier=data.get("volume_modifier", 1.0)
        )
    
    def is_constant_frequency(self) -> bool:
        return abs(self.frequency_start - self.frequency_end) < 0.1
    
    def get_frequency_at_time(self, t: float, duration: float) -> float:
        if self.is_constant_frequency():
            return self.frequency_start
        
        progress = t / duration if duration > 0 else 0
        return self.frequency_start + (self.frequency_end - self.frequency_start) * progress
    
    def get_frequency_func(self) -> Callable[[float, float], float]:
        if self.is_constant_frequency():
            freq = self.frequency_start
            return lambda t, d: freq
        else:
            start = self.frequency_start
            end = self.frequency_end
            return lambda t, d: start + (end - start) * (t / d if d > 0 else 0)


@dataclass
class ColorWeight:
    r: int
    g: int
    b: int
    weight: int = 1
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ColorWeight':
        return cls(
            r=data.get("r", 255),
            g=data.get("g", 255),
            b=data.get("b", 255),
            weight=data.get("weight", 1)
        )
    
    def to_tuple(self) -> tuple:
        return (self.r, self.g, self.b)


@dataclass
class ParticleProfile:
    profile_id: str
    count: int
    speed_min: float
    speed_max: float
    lifetime_min: int
    lifetime_max: int
    size_min: int
    size_max: int
    gravity: float
    fade_rate: int
    colors: List[ColorWeight]
    spread_angle_start: float
    spread_angle_end: float
    direction_bias_y: float
    random_direction: bool = False
    
    @classmethod
    def from_dict(cls, profile_id: str, data: Dict[str, Any]) -> 'ParticleProfile':
        colors = [ColorWeight.from_dict(c) for c in data.get("colors", [])]
        
        return cls(
            profile_id=profile_id,
            count=data.get("count", 5),
            speed_min=data.get("speed_min", 1.0),
            speed_max=data.get("speed_max", 2.0),
            lifetime_min=data.get("lifetime_min", 10),
            lifetime_max=data.get("lifetime_max", 20),
            size_min=data.get("size_min", 3),
            size_max=data.get("size_max", 6),
            gravity=data.get("gravity", 0.1),
            fade_rate=data.get("fade_rate", 5),
            colors=colors,
            spread_angle_start=data.get("spread_angle_start", 0),
            spread_angle_end=data.get("spread_angle_end", math.pi),
            direction_bias_y=data.get("direction_bias_y", -0.5),
            random_direction=data.get("random_direction", False)
        )
    
    def get_random_color(self) -> tuple:
        if not self.colors:
            return (255, 255, 255)
        
        total_weight = sum(c.weight for c in self.colors)
        rand_val = random.randint(1, total_weight)
        
        cumsum = 0
        for color in self.colors:
            cumsum += color.weight
            if rand_val <= cumsum:
                return color.to_tuple()
        
        return self.colors[0].to_tuple()
    
    def get_random_speed(self) -> float:
        return random.uniform(self.speed_min, self.speed_max)
    
    def get_random_lifetime(self) -> int:
        return random.randint(self.lifetime_min, self.lifetime_max)
    
    def get_random_size(self) -> int:
        return random.randint(self.size_min, self.size_max)
    
    def get_spawn_position(self, x: float, y: float, offset_range: float = 10.0) -> tuple:
        spawn_x = x + random.uniform(-offset_range, offset_range)
        spawn_y = y + random.uniform(-offset_range, offset_range)
        return (spawn_x, spawn_y)
    
    def get_velocity(self) -> tuple:
        if self.random_direction:
            angle = random.uniform(self.spread_angle_start, self.spread_angle_end)
        else:
            base_angle = (self.spread_angle_start + self.spread_angle_end) / 2
            angle_offset = (self.spread_angle_end - self.spread_angle_start) / 2
            angle = base_angle + random.uniform(-angle_offset, angle_offset)
        
        speed = self.get_random_speed()
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed + self.direction_bias_y * speed
        
        return (vx, vy)


@dataclass
class TileProfile:
    profile_id: str
    solid: bool
    destructible: bool
    bounce_multiplier: float
    friction: float
    can_be_hit: bool
    hp: int
    contains_item: bool = False
    animation_type: Optional[str] = None
    animation_interval: int = 20
    break_particles: Optional[str] = None
    particle_effect: Optional[str] = None
    slippery: bool = False
    special: Optional[str] = None
    colors: Dict[str, tuple] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, profile_id: str, data: Dict[str, Any]) -> 'TileProfile':
        colors = {}
        colors_data = data.get("colors", {})
        for key, value in colors_data.items():
            if isinstance(value, dict):
                colors[key] = (value.get("r", 255), value.get("g", 255), value.get("b", 255))
            else:
                colors[key] = value
        
        animation = data.get("animation", {})
        
        return cls(
            profile_id=profile_id,
            solid=data.get("solid", True),
            destructible=data.get("destructible", False),
            bounce_multiplier=data.get("bounce_multiplier", 1.0),
            friction=data.get("friction", 1.0),
            can_be_hit=data.get("can_be_hit", False),
            hp=data.get("hp", 1),
            contains_item=data.get("contains_item", False),
            animation_type=animation.get("type"),
            animation_interval=animation.get("interval", 20),
            break_particles=data.get("break_particles"),
            particle_effect=data.get("particle_effect"),
            slippery=data.get("slippery", False),
            special=data.get("special"),
            colors=colors
        )


class ProfileRegistry:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._sound_profiles: Dict[str, SoundProfile] = {}
        self._particle_profiles: Dict[str, ParticleProfile] = {}
        self._tile_profiles: Dict[str, TileProfile] = {}
        self._loader = None
        
    def _get_loader(self):
        if self._loader is None:
            from .core_settings import ConfigLoader
            self._loader = ConfigLoader()
        return self._loader
    
    def load_sound_profiles(self, filename: str = "sound_profiles.json") -> Dict[str, SoundProfile]:
        data = self._get_loader().load_json(filename)
        sound_effects = data.get("sound_effects", {})
        
        profiles = {}
        for profile_id, profile_data in sound_effects.items():
            profile = SoundProfile.from_dict(profile_id, profile_data)
            profiles[profile_id] = profile
            self._sound_profiles[profile_id] = profile
        
        return profiles
    
    def load_particle_profiles(self, filename: str = "particle_profiles.json") -> Dict[str, ParticleProfile]:
        data = self._get_loader().load_json(filename)
        particle_types = data.get("particle_types", {})
        
        profiles = {}
        for profile_id, profile_data in particle_types.items():
            profile = ParticleProfile.from_dict(profile_id, profile_data)
            profiles[profile_id] = profile
            self._particle_profiles[profile_id] = profile
        
        return profiles
    
    def load_tile_profiles(self, filename: str = "tile_profiles.json") -> Dict[str, TileProfile]:
        data = self._get_loader().load_json(filename)
        tile_types = data.get("tile_types", {})
        
        profiles = {}
        for profile_id, profile_data in tile_types.items():
            profile = TileProfile.from_dict(profile_id, profile_data)
            profiles[profile_id] = profile
            self._tile_profiles[profile_id] = profile
        
        return profiles
    
    def get_sound_profile(self, profile_id: str) -> Optional[SoundProfile]:
        if profile_id not in self._sound_profiles:
            self.load_sound_profiles()
        return self._sound_profiles.get(profile_id)
    
    def get_particle_profile(self, profile_id: str) -> Optional[ParticleProfile]:
        if profile_id not in self._particle_profiles:
            self.load_particle_profiles()
        return self._particle_profiles.get(profile_id)
    
    def get_tile_profile(self, profile_id: str) -> Optional[TileProfile]:
        if profile_id not in self._tile_profiles:
            self.load_tile_profiles()
        return self._tile_profiles.get(profile_id)
    
    def reload_all(self):
        self._sound_profiles.clear()
        self._particle_profiles.clear()
        self._tile_profiles.clear()
        
        self.load_sound_profiles()
        self.load_particle_profiles()
        self.load_tile_profiles()


_profile_registry_instance: Optional[ProfileRegistry] = None


def get_profile_registry() -> ProfileRegistry:
    global _profile_registry_instance
    if _profile_registry_instance is None:
        _profile_registry_instance = ProfileRegistry()
    return _profile_registry_instance
