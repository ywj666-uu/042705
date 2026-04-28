from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class PlayerBalanceProfile:
    speed: float = 5.0
    jump_speed: float = -15.0
    gravity: float = 0.8
    max_fall_speed: float = 15.0
    acceleration: float = 0.8
    deceleration: float = 0.5
    air_control: float = 0.3
    skid_threshold: float = 0.3
    invincible_duration: int = 120
    stomp_bounce_speed: float = -10.0


@dataclass
class EnemyBalanceProfile:
    speed: float = 2.0
    gravity_multiplier: float = 0.8
    max_fall_speed_multiplier: float = 0.8
    death_duration: int = 60
    shell_speed: int = 8


@dataclass
class ItemBalanceProfile:
    speed: float = 2.0
    gravity_multiplier: float = 0.8
    max_fall_speed_multiplier: float = 0.8
    coin_lifetime: int = 120
    star_invincible_duration: int = 600


@dataclass
class PhysicsBalanceProfile:
    stomp_threshold: int = 10
    precision: int = 1
    screen_bounds_margin: int = 100
    item_spawn_offset: int = 40
    timestep: float = 1.0 / 60.0
    max_physics_steps: int = 5
    float_precision: int = 100


@dataclass
class AnimationBalanceProfile:
    player_walk_interval: int = 10
    enemy_walk_interval: int = 15
    item_walk_interval: int = 15
    coin_interval: int = 10
    question_block_interval: int = 20


@dataclass
class RewindBalanceProfile:
    max_frames: int = 300
    speed_multiplier: int = 3
    cooldown: int = 60


@dataclass
class DynamicTileBalanceProfile:
    destructible_hp: int = 2
    destructible_particle_count: int = 8
    bouncy_multiplier: float = 1.5
    ice_friction: float = 0.1
    spring_bounce_multiplier: float = 2.0


@dataclass
class ParticleBalanceProfile:
    gravity: float = 0.3
    max_lifetime: int = 60
    max_count: int = 200
    
    dust_count: int = 5
    dust_speed: float = 2.0
    dust_lifetime: int = 20
    
    jump_count: int = 3
    jump_speed: float = 1.0
    jump_lifetime: int = 15
    
    debris_count: int = 12
    debris_speed: float = 5.0
    debris_lifetime: int = 45
    
    sparkle_count: int = 8
    sparkle_speed: float = 3.0
    sparkle_lifetime: int = 30


class GameplaySettings:
    def __init__(self):
        self.loader = None
        self._player = PlayerBalanceProfile()
        self._enemy = EnemyBalanceProfile()
        self._item = ItemBalanceProfile()
        self._physics = PhysicsBalanceProfile()
        self._animation = AnimationBalanceProfile()
        self._rewind = RewindBalanceProfile()
        self._dynamic_tile = DynamicTileBalanceProfile()
        self._particle = ParticleBalanceProfile()
        
    def _init_loader(self):
        if self.loader is None:
            from .core_settings import ConfigLoader
            self.loader = ConfigLoader()
            
    def _load_from_json(self, data: Dict[str, Any]):
        player_data = data.get("player", {})
        self._player = PlayerBalanceProfile(
            speed=player_data.get("speed", 5.0),
            jump_speed=player_data.get("jump_speed", -15.0),
            gravity=player_data.get("gravity", 0.8),
            max_fall_speed=player_data.get("max_fall_speed", 15.0),
            acceleration=player_data.get("acceleration", 0.8),
            deceleration=player_data.get("deceleration", 0.5),
            air_control=player_data.get("air_control", 0.3),
            skid_threshold=player_data.get("skid_threshold", 0.3),
            invincible_duration=player_data.get("invincible_duration", 120),
            stomp_bounce_speed=player_data.get("stomp_bounce_speed", -10.0)
        )
        
        enemy_data = data.get("enemy", {})
        self._enemy = EnemyBalanceProfile(
            speed=enemy_data.get("speed", 2.0),
            gravity_multiplier=enemy_data.get("gravity_multiplier", 0.8),
            max_fall_speed_multiplier=enemy_data.get("max_fall_speed_multiplier", 0.8),
            death_duration=enemy_data.get("death_duration", 60),
            shell_speed=enemy_data.get("shell_speed", 8)
        )
        
        item_data = data.get("item", {})
        self._item = ItemBalanceProfile(
            speed=item_data.get("speed", 2.0),
            gravity_multiplier=item_data.get("gravity_multiplier", 0.8),
            max_fall_speed_multiplier=item_data.get("max_fall_speed_multiplier", 0.8),
            coin_lifetime=item_data.get("coin_lifetime", 120),
            star_invincible_duration=item_data.get("star_invincible_duration", 600)
        )
        
        physics_data = data.get("physics", {})
        self._physics = PhysicsBalanceProfile(
            stomp_threshold=physics_data.get("stomp_threshold", 10),
            precision=physics_data.get("precision", 1),
            screen_bounds_margin=physics_data.get("screen_bounds_margin", 100),
            item_spawn_offset=physics_data.get("item_spawn_offset", 40),
            timestep=physics_data.get("timestep", 1.0 / 60.0),
            max_physics_steps=physics_data.get("max_physics_steps", 5),
            float_precision=physics_data.get("float_precision", 100)
        )
        
        animation_data = data.get("animation", {})
        self._animation = AnimationBalanceProfile(
            player_walk_interval=animation_data.get("player_walk_interval", 10),
            enemy_walk_interval=animation_data.get("enemy_walk_interval", 15),
            item_walk_interval=animation_data.get("item_walk_interval", 15),
            coin_interval=animation_data.get("coin_interval", 10),
            question_block_interval=animation_data.get("question_block_interval", 20)
        )
        
        rewind_data = data.get("rewind", {})
        self._rewind = RewindBalanceProfile(
            max_frames=rewind_data.get("max_frames", 300),
            speed_multiplier=rewind_data.get("speed_multiplier", 3),
            cooldown=rewind_data.get("cooldown", 60)
        )
        
        dynamic_tile_data = data.get("dynamic_tile", {})
        self._dynamic_tile = DynamicTileBalanceProfile(
            destructible_hp=dynamic_tile_data.get("destructible_hp", 2),
            destructible_particle_count=dynamic_tile_data.get("destructible_particle_count", 8),
            bouncy_multiplier=dynamic_tile_data.get("bouncy_multiplier", 1.5),
            ice_friction=dynamic_tile_data.get("ice_friction", 0.1),
            spring_bounce_multiplier=dynamic_tile_data.get("spring_bounce_multiplier", 2.0)
        )
        
        particle_data = data.get("particle", {})
        self._particle = ParticleBalanceProfile(
            gravity=particle_data.get("gravity", 0.3),
            max_lifetime=particle_data.get("max_lifetime", 60),
            max_count=particle_data.get("max_count", 200),
            dust_count=particle_data.get("dust_count", 5),
            dust_speed=particle_data.get("dust_speed", 2.0),
            dust_lifetime=particle_data.get("dust_lifetime", 20),
            jump_count=particle_data.get("jump_count", 3),
            jump_speed=particle_data.get("jump_speed", 1.0),
            jump_lifetime=particle_data.get("jump_lifetime", 15),
            debris_count=particle_data.get("debris_count", 12),
            debris_speed=particle_data.get("debris_speed", 5.0),
            debris_lifetime=particle_data.get("debris_lifetime", 45),
            sparkle_count=particle_data.get("sparkle_count", 8),
            sparkle_speed=particle_data.get("sparkle_speed", 3.0),
            sparkle_lifetime=particle_data.get("sparkle_lifetime", 30)
        )
        
    def load_from_file(self, filename: str = "gameplay.json"):
        self._init_loader()
        data = self.loader.load_json(filename)
        self._load_from_json(data)
        
    @property
    def player(self) -> PlayerBalanceProfile:
        return self._player
    
    @property
    def enemy(self) -> EnemyBalanceProfile:
        return self._enemy
    
    @property
    def item(self) -> ItemBalanceProfile:
        return self._item
    
    @property
    def physics(self) -> PhysicsBalanceProfile:
        return self._physics
    
    @property
    def animation(self) -> AnimationBalanceProfile:
        return self._animation
    
    @property
    def rewind(self) -> RewindBalanceProfile:
        return self._rewind
    
    @property
    def dynamic_tile(self) -> DynamicTileBalanceProfile:
        return self._dynamic_tile
    
    @property
    def particle(self) -> ParticleBalanceProfile:
        return self._particle
    
    def reload(self, filename: str = "gameplay.json"):
        self._init_loader()
        data = self.loader.reload_json(filename)
        self._load_from_json(data)


_gameplay_settings_instance: Optional[GameplaySettings] = None


def get_gameplay_settings() -> GameplaySettings:
    global _gameplay_settings_instance
    if _gameplay_settings_instance is None:
        _gameplay_settings_instance = GameplaySettings()
        _gameplay_settings_instance.load_from_file()
    return _gameplay_settings_instance
