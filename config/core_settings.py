import pygame
from enum import Enum, auto
from typing import Dict, Any, Optional
import json
import os


class CollisionSide(Enum):
    LEFT = auto()
    RIGHT = auto()
    TOP = auto()
    BOTTOM = auto()
    NONE = auto()


class EntityType(Enum):
    PLAYER = auto()
    ENEMY = auto()
    ITEM = auto()


class PhysicsState(Enum):
    GROUND = auto()
    JUMPING = auto()
    FALLING = auto()


class RewindState(Enum):
    DISABLED = auto()
    RECORDING = auto()
    REWINDING = auto()


class DynamicTileType(Enum):
    DESTRUCTIBLE = auto()
    BOUNCY = auto()
    ICE = auto()
    SPRING = auto()
    MOVING = auto()


class ParticleType(Enum):
    DUST = auto()
    JUMP_TRAIL = auto()
    DEBRIS = auto()
    SPARKLE = auto()
    IMPACT = auto()
    DEATH = auto()


class SoundType(Enum):
    JUMP = auto()
    LAND = auto()
    STOMP = auto()
    HIT = auto()
    COIN = auto()
    POWERUP = auto()
    DEATH = auto()
    REWIND = auto()
    BOUNCE = auto()
    BREAK = auto()


class WaveformType(Enum):
    SINE = "sine"
    SQUARE = "square"
    SAWTOOTH = "sawtooth"
    TRIANGLE = "triangle"
    NOISE = "noise"


class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    LEVEL_COMPLETE = "level_complete"


class TileType(Enum):
    GROUND = "ground"
    BRICK = "brick"
    QUESTION_BLOCK = "question_block"
    PIPE = "pipe"
    BOUNCY_BLOCK = "bouncy_block"
    ICE_BLOCK = "ice_block"
    SPRING_BLOCK = "spring_block"
    DESTRUCTIBLE_BRICK = "destructible_brick"
    MOVING_PLATFORM = "moving_platform"


class PlayerState(Enum):
    SMALL = "small"
    BIG = "big"
    FIRE = "fire"


class EnemyType(Enum):
    GOOMBA = "goomba"
    KOOPA = "koopa"


class ItemType(Enum):
    MUSHROOM = "mushroom"
    FIRE_FLOWER = "fire_flower"
    COIN = "coin"
    STAR = "star"


class ConfigLoader:
    _instance = None
    _config_cache: Dict[str, Any] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._config_dir = os.path.join(self._base_path, "config", "data")
        
    def load_json(self, filename: str) -> Dict[str, Any]:
        if filename in self._config_cache:
            return self._config_cache[filename]
            
        filepath = os.path.join(self._config_dir, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._config_cache[filename] = data
                return data
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError:
            return {}
    
    def reload_json(self, filename: str) -> Dict[str, Any]:
        if filename in self._config_cache:
            del self._config_cache[filename]
        return self.load_json(filename)
    
    def get(self, filename: str, key_path: str, default: Any = None) -> Any:
        data = self.load_json(filename)
        keys = key_path.split('.')
        value = data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value
    
    @classmethod
    def hot_reload(cls, filename: str) -> bool:
        instance = cls()
        if filename in instance._config_cache:
            del instance._config_cache[filename]
            instance.load_json(filename)
            return True
        return False


class CoreSettings:
    def __init__(self):
        self.loader = ConfigLoader()
        self._screen_width: int = 800
        self._screen_height: int = 600
        self._fps: int = 60
        self._title: str = "超级玛丽"
        self._colors: Dict[str, tuple] = {}
        self._load_settings()
        
    def _load_settings(self):
        data = self.loader.load_json("core.json")
        
        display = data.get("display", {})
        self._screen_width = display.get("screen_width", 800)
        self._screen_height = display.get("screen_height", 600)
        self._fps = display.get("fps", 60)
        self._title = display.get("title", "超级玛丽")
        
        self._colors = data.get("colors", {
            "white": (255, 255, 255),
            "black": (0, 0, 0),
            "red": (255, 0, 0),
            "green": (0, 255, 0),
            "blue": (0, 0, 255),
            "yellow": (255, 255, 0),
            "brown": (139, 69, 19),
            "orange": (255, 165, 0),
            "gray": (128, 128, 128)
        })
        
    @property
    def SCREEN_WIDTH(self) -> int:
        return self._screen_width
    
    @property
    def SCREEN_HEIGHT(self) -> int:
        return self._screen_height
    
    @property
    def FPS(self) -> int:
        return self._fps
    
    @property
    def TITLE(self) -> str:
        return self._title
    
    def get_color(self, name: str) -> tuple:
        return self._colors.get(name, (255, 255, 255))
    
    @property
    def WHITE(self) -> tuple:
        return self._colors.get("white", (255, 255, 255))
    
    @property
    def BLACK(self) -> tuple:
        return self._colors.get("black", (0, 0, 0))
    
    @property
    def RED(self) -> tuple:
        return self._colors.get("red", (255, 0, 0))
    
    @property
    def GREEN(self) -> tuple:
        return self._colors.get("green", (0, 255, 0))
    
    @property
    def BLUE(self) -> tuple:
        return self._colors.get("blue", (0, 0, 255))
    
    @property
    def YELLOW(self) -> tuple:
        return self._colors.get("yellow", (255, 255, 0))
    
    @property
    def BROWN(self) -> tuple:
        return self._colors.get("brown", (139, 69, 19))
    
    @property
    def ORANGE(self) -> tuple:
        return self._colors.get("orange", (255, 165, 0))
    
    @property
    def GRAY(self) -> tuple:
        return self._colors.get("gray", (128, 128, 128))
    
    def reload(self):
        self._load_settings()


_core_settings_instance: Optional[CoreSettings] = None


def get_core_settings() -> CoreSettings:
    global _core_settings_instance
    if _core_settings_instance is None:
        _core_settings_instance = CoreSettings()
    return _core_settings_instance
