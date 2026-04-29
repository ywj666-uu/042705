from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum, auto
import pygame


class ComponentType(Enum):
    TRANSFORM = auto()
    PHYSICS = auto()
    RENDER = auto()
    INPUT = auto()
    AI = auto()
    PLAYER = auto()
    ENEMY = auto()
    COLLISION = auto()
    LIFETIME = auto()
    TAG = auto()


class Component:
    @classmethod
    def component_type(cls) -> ComponentType:
        raise NotImplementedError()


@dataclass
class TransformComponent(Component):
    x: float = 0.0
    y: float = 0.0
    width: int = 20
    height: int = 20
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    
    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.TRANSFORM


@dataclass
class PhysicsComponent(Component):
    velocity_x: float = 0.0
    velocity_y: float = 0.0
    acceleration_x: float = 0.0
    acceleration_y: float = 0.0
    gravity_scale: float = 1.0
    friction: float = 1.0
    bounciness: float = 0.0
    mass: float = 1.0
    is_kinematic: bool = False
    is_trigger: bool = False
    on_ground: bool = False
    previous_on_ground: bool = False
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.PHYSICS


@dataclass
class RenderComponent(Component):
    image: Optional[pygame.Surface] = None
    color: Tuple[int, int, int] = (255, 255, 255)
    visible: bool = True
    layer: int = 0
    animation_frames: Dict[str, List[pygame.Surface]] = field(default_factory=dict)
    current_animation: str = "default"
    animation_frame: int = 0
    animation_timer: int = 0
    animation_speed: int = 5
    flip_x: bool = False
    flip_y: bool = False
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.RENDER


@dataclass
class InputComponent(Component):
    left: bool = False
    right: bool = False
    up: bool = False
    down: bool = False
    jump: bool = False
    run: bool = False
    rewind: bool = False
    
    jump_just_pressed: bool = False
    jump_just_released: bool = False
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.INPUT


@dataclass
class AIComponent(Component):
    ai_type: str = "patrol"
    state: str = "idle"
    direction: str = "left"
    patrol_left: float = 0.0
    patrol_right: float = 100.0
    speed: float = 2.0
    detection_range: float = 100.0
    target: Optional[str] = None
    state_timer: int = 0
    state_duration: int = 60
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.AI


@dataclass
class PlayerComponent(Component):
    state: str = "small"
    is_jumping: bool = False
    is_running: bool = False
    is_dead: bool = False
    is_invincible: bool = False
    invincible_timer: int = 0
    
    target_velocity_x: float = 0.0
    current_friction: float = 1.0
    is_skidding: bool = False
    skid_frame: int = 0
    
    just_landed: bool = False
    previous_grounded: bool = False
    
    direction: str = "right"
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.PLAYER


@dataclass
class EnemyComponent(Component):
    enemy_type: str = "goomba"
    is_dead: bool = False
    is_stomped: bool = False
    is_shell: bool = False
    shell_velocity: float = 0.0
    death_timer: int = 0
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.ENEMY


@dataclass
class CollisionComponent(Component):
    solid: bool = True
    collision_layer: int = 1
    collision_mask: int = 0xFFFFFFFF
    is_one_way: bool = False
    one_way_direction: str = "up"
    can_be_stomped: bool = False
    can_stomp_others: bool = False
    
    last_collision_x: Optional[Dict] = None
    last_collision_y: Optional[Dict] = None
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.COLLISION


@dataclass
class LifetimeComponent(Component):
    max_lifetime: int = -1
    current_lifetime: int = 0
    is_aging: bool = True
    fade_start: int = 0
    
    @property
    def is_expired(self) -> bool:
        return self.max_lifetime >= 0 and self.current_lifetime >= self.max_lifetime
    
    @property
    def remaining_lifetime(self) -> int:
        if self.max_lifetime < 0:
            return -1
        return max(0, self.max_lifetime - self.current_lifetime)
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.LIFETIME


@dataclass
class TagComponent(Component):
    tags: List[str] = field(default_factory=list)
    
    def has_tag(self, tag: str) -> bool:
        return tag in self.tags
    
    def add_tag(self, tag: str):
        if tag not in self.tags:
            self.tags.append(tag)
    
    def remove_tag(self, tag: str):
        if tag in self.tags:
            self.tags.remove(tag)
    
    @classmethod
    def component_type(cls) -> ComponentType:
        return ComponentType.TAG
