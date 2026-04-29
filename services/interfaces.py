from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass


@dataclass
class ServiceStatus:
    name: str
    initialized: bool = False
    running: bool = False
    last_update_time: float = 0.0
    metadata: Dict[str, Any] = None


class IService(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        pass
    
    @abstractmethod
    def update(self, delta_time: float = 1.0):
        pass
    
    @abstractmethod
    def shutdown(self) -> bool:
        pass
    
    @abstractmethod
    def get_status(self) -> ServiceStatus:
        pass


class IProcGenService(IService):
    @abstractmethod
    def generate_level(self, seed: Optional[int] = None, width: int = 200, 
                       height: int = 15, tile_size: int = 40) -> 'GeneratedLevelData':
        pass
    
    @abstractmethod
    def regenerate_zone(self, zone_id: str) -> 'ZoneData':
        pass
    
    @abstractmethod
    def get_last_generated(self) -> Optional['GeneratedLevelData']:
        pass


class IPhysicsService(IService):
    @abstractmethod
    def apply_gravity(self, entity_id: str, gravity: float, max_fall_speed: float):
        pass
    
    @abstractmethod
    def apply_inertia(self, entity_id: str, target_velocity: float, 
                      acceleration: float, friction: float):
        pass
    
    @abstractmethod
    def check_collisions(self, entity_id: str, level: Any) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def move_entity(self, entity_id: str, delta_x: float, delta_y: float):
        pass


class IRenderService(IService):
    @abstractmethod
    def render_entity(self, entity_id: str, surface: Any, camera_offset: Tuple[int, int] = (0, 0)):
        pass
    
    @abstractmethod
    def render_all(self, surface: Any, camera_offset: Tuple[int, int] = (0, 0)):
        pass
    
    @abstractmethod
    def update_animation(self, entity_id: str):
        pass


class ISoundService(IService):
    @abstractmethod
    def play_sound(self, sound_type: str, **kwargs):
        pass
    
    @abstractmethod
    def play_jump(self):
        pass
    
    @abstractmethod
    def play_land(self):
        pass
    
    @abstractmethod
    def play_stomp(self):
        pass
    
    @abstractmethod
    def play_coin(self):
        pass
    
    @abstractmethod
    def play_powerup(self):
        pass
    
    @abstractmethod
    def play_bounce(self):
        pass
    
    @abstractmethod
    def play_break(self):
        pass
    
    @abstractmethod
    def play_hit(self):
        pass
    
    @abstractmethod
    def play_death(self):
        pass
    
    @abstractmethod
    def play_rewind(self):
        pass


class IParticleService(IService):
    @abstractmethod
    def emit_jump_trail(self, x: float, y: float):
        pass
    
    @abstractmethod
    def emit_land_dust(self, x: float, y: float):
        pass
    
    @abstractmethod
    def emit_impact(self, x: float, y: float, color: Tuple[int, int, int]):
        pass
    
    @abstractmethod
    def emit_brick_debris(self, x: float, y: float, color: Tuple[int, int, int]):
        pass
    
    @abstractmethod
    def emit_coin_sparkle(self, x: float, y: float):
        pass
    
    @abstractmethod
    def emit_powerup_sparkle(self, x: float, y: float):
        pass
    
    @abstractmethod
    def emit_death(self, x: float, y: float):
        pass
    
    @abstractmethod
    def emit(self, particle_type: str, x: float, y: float, **kwargs):
        pass
    
    @abstractmethod
    def render_all(self, surface: Any, camera_offset: Tuple[int, int] = (0, 0)):
        pass


class IInputService(IService):
    @abstractmethod
    def update(self):
        pass
    
    @abstractmethod
    def is_pressed(self, action: str) -> bool:
        pass
    
    @abstractmethod
    def just_pressed(self, action: str) -> bool:
        pass
    
    @abstractmethod
    def just_released(self, action: str) -> bool:
        pass
    
    @abstractmethod
    def get_keys(self) -> Any:
        pass


class ILevelService(IService):
    @abstractmethod
    def load_level(self, level_data: Any):
        pass
    
    @abstractmethod
    def get_tiles(self) -> List[Any]:
        pass
    
    @abstractmethod
    def get_question_blocks(self) -> List[Any]:
        pass
    
    @abstractmethod
    def get_bricks(self) -> List[Any]:
        pass
    
    @abstractmethod
    def destroy_tile(self, tile: Any):
        pass
    
    @abstractmethod
    def get_camera_offset(self) -> Tuple[int, int]:
        pass
    
    @abstractmethod
    def update_camera(self, player: Any):
        pass
