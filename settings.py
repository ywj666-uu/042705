import os
import sys
from typing import Optional

_settings_instance = None
_config_loaded = False


class UnifiedSettings:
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
        
        self._core = None
        self._gameplay = None
        self._asset = None
        self._feature = None
        self._profile = None
        
        self._load_configs()
        
    def _load_configs(self):
        try:
            from config import (
                get_core_settings,
                get_gameplay_settings,
                get_asset_settings,
                get_feature_settings,
                get_profile_registry,
            )
            self._core = get_core_settings()
            self._gameplay = get_gameplay_settings()
            self._asset = get_asset_settings()
            self._feature = get_feature_settings()
            self._profile = get_profile_registry()
        except ImportError:
            pass
    
    def reload(self):
        self._load_configs()
    
    @property
    def core(self):
        return self._core
    
    @property
    def gameplay(self):
        return self._gameplay
    
    @property
    def asset(self):
        return self._asset
    
    @property
    def feature(self):
        return self._feature
    
    @property
    def profile(self):
        return self._profile
    
    def get_screen_size(self):
        if self._core:
            return (self._core.SCREEN_WIDTH, self._core.SCREEN_HEIGHT)
        return (800, 600)
    
    def get_fps(self):
        if self._core:
            return self._core.FPS
        return 60
    
    def is_feature_enabled(self, feature_name: str) -> bool:
        if self._feature:
            return self._feature.is_enabled(feature_name)
        return True
    
    def get_player_speed(self) -> float:
        if self._gameplay:
            return self._gameplay.player.speed
        return 5.0
    
    def get_player_jump_speed(self) -> float:
        if self._gameplay:
            return self._gameplay.player.jump_speed
        return -15.0
    
    def get_player_gravity(self) -> float:
        if self._gameplay:
            return self._gameplay.player.gravity
        return 0.8
    
    def get_bouncy_multiplier(self) -> float:
        if self._gameplay:
            return self._gameplay.dynamic_tile.bouncy_multiplier
        return 1.5
    
    def get_spring_multiplier(self) -> float:
        if self._gameplay:
            return self._gameplay.dynamic_tile.spring_bounce_multiplier
        return 2.0
    
    def get_ice_friction(self) -> float:
        if self._gameplay:
            return self._gameplay.dynamic_tile.ice_friction
        return 0.1


def get_settings() -> UnifiedSettings:
    global _settings_instance
    if _settings_instance is None:
        _settings_instance = UnifiedSettings()
    return _settings_instance


import pygame
pygame.init()


SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "超级玛丽"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)


class CollisionSide:
    LEFT = "left"
    RIGHT = "right"
    TOP = "top"
    BOTTOM = "bottom"
    NONE = "none"


class EntityType:
    PLAYER = "player"
    ENEMY = "enemy"
    ITEM = "item"


class PhysicsState:
    GROUND = "ground"
    JUMPING = "jumping"
    FALLING = "falling"


PLAYER_SPEED = 5
PLAYER_JUMP_SPEED = -15
PLAYER_GRAVITY = 0.8
PLAYER_MAX_FALL_SPEED = 15
PLAYER_INVINCIBLE_DURATION = 120
PLAYER_STOMP_BOUNCE_SPEED = -10

PLAYER_STATE_SMALL = "small"
PLAYER_STATE_BIG = "big"
PLAYER_STATE_FIRE = "fire"

ENEMY_SPEED = 2
ENEMY_GRAVITY_MULTIPLIER = 0.8
ENEMY_MAX_FALL_SPEED_MULTIPLIER = 0.8
ENEMY_DEATH_DURATION = 60
KOOPA_SHELL_SPEED = 8
GOOMBA = "goomba"
KOOPA = "koopa"

ITEM_SPEED = 2
ITEM_GRAVITY_MULTIPLIER = 0.8
ITEM_MAX_FALL_SPEED_MULTIPLIER = 0.8
COIN_LIFETIME = 120
STAR_INVINCIBLE_DURATION = 600
MUSHROOM = "mushroom"
FIRE_FLOWER = "fire_flower"
COIN = "coin"
STAR = "star"

BRICK = "brick"
QUESTION_BLOCK = "question_block"
PIPE = "pipe"
GROUND = "ground"

MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"
LEVEL_COMPLETE = "level_complete"

COLLISION_STOMP_THRESHOLD = 10
COLLISION_PRECISION = 1
SCREEN_BOUNDS_MARGIN = 100
ITEM_SPAWN_OFFSET = 40

PHYSICS_TIMESTEP = 1.0 / 60.0
MAX_PHYSICS_STEPS = 5

FLOAT_PRECISION = 100

ANIMATION_PLAYER_WALK_INTERVAL = 10
ANIMATION_ENEMY_WALK_INTERVAL = 15
ANIMATION_ITEM_WALK_INTERVAL = 15
ANIMATION_COIN_INTERVAL = 10

SOUND_EFFECTS_VOLUME = 0.7
MUSIC_VOLUME = 0.5

REWARD_MAX_FRAMES = 300
REWARD_SPEED_MULTIPLIER = 3
REWIND_KEY = pygame.K_r
REWIND_COOLDOWN = 60
REWIND_COLOR = (100, 100, 255, 128)

BOUNCY_MULTIPLIER = 1.5
ICE_FRICTION = 0.1
SPRING_BOUNCE_MULTIPLIER = 2.0
DESTRUCTIBLE_HP = 2

BOUNCY_BLOCK = "bouncy_block"
ICE_BLOCK = "ice_block"
SPRING_BLOCK = "spring_block"
DESTRUCTIBLE_BRICK = "destructible_brick"
MOVING_PLATFORM = "moving_platform"

INERTIA_ENABLED = True
PLAYER_ACCELERATION = 0.8
PLAYER_DECELERATION = 0.5
PLAYER_AIR_CONTROL = 0.3
PLAYER_MAX_SPEED = PLAYER_SPEED
PLAYER_SKID_THRESHOLD = 0.3

PARTICLE_GRAVITY = 0.3
PARTICLE_MAX_LIFETIME = 60
PARTICLE_MAX_COUNT = 200

DUST_PARTICLE_COUNT = 5
DUST_PARTICLE_SPEED = 2.0
DUST_PARTICLE_LIFETIME = 20

JUMP_PARTICLE_COUNT = 3
JUMP_PARTICLE_SPEED = 1.0
JUMP_PARTICLE_LIFETIME = 15

DEBRIS_PARTICLE_COUNT = 12
DEBRIS_PARTICLE_SPEED = 5.0
DEBRIS_PARTICLE_LIFETIME = 45

SPARKLE_PARTICLE_COUNT = 8
SPARKLE_PARTICLE_SPEED = 3.0
SPARKLE_PARTICLE_LIFETIME = 30

SAMPLE_RATE = 44100
SAMPLE_WIDTH = 2
MAX_SOUND_DURATION = 2.0

JUMP_FREQ_START = 300
JUMP_FREQ_END = 600
JUMP_DURATION = 0.15

LAND_FREQ_START = 150
LAND_FREQ_END = 80
LAND_DURATION = 0.1

STOMP_FREQ = 400
STOMP_DURATION = 0.08

COIN_FREQ = 880
COIN_DURATION = 0.2

POWERUP_FREQ_START = 440
POWERUP_FREQ_END = 880
POWERUP_DURATION = 0.3

REWIND_FREQ = 200
REWIND_DURATION = 0.1

BOUNCE_FREQ = 500
BOUNCE_DURATION = 0.12

BREAK_FREQ = 150
BREAK_DURATION = 0.2

WAVE_SINE = "sine"
WAVE_SQUARE = "square"
WAVE_SAWTOOTH = "sawtooth"
WAVE_TRIANGLE = "triangle"
WAVE_NOISE = "noise"


pygame.mixer.init()
