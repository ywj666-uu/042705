import pygame
from typing import Dict, Any, Optional, Tuple, List, Callable
from .interfaces import ILevelService, ServiceStatus
from level import Level, ProceduralLevel, create_sample_level, create_procedural_level


class LevelService(ILevelService):
    def __init__(self):
        self._name = "LevelService"
        self._initialized = False
        self._running = False
        self._last_update_time = 0.0
        
        self._current_level: Optional[Level] = None
        self._camera_x: int = 0
        self._camera_y: int = 0
        self._camera_speed: float = 0.0
        
        self._on_tile_destroy_callbacks: List[Callable] = []
        
    def get_name(self) -> str:
        return self._name
    
    def initialize(self) -> bool:
        self._initialized = True
        self._running = True
        return True
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
        self._last_update_time = pygame.time.get_ticks() / 1000.0
    
    def shutdown(self) -> bool:
        self._current_level = None
        self._running = False
        self._initialized = False
        return True
    
    def get_status(self) -> ServiceStatus:
        has_level = self._current_level is not None
        return ServiceStatus(
            name=self._name,
            initialized=self._initialized,
            running=self._running,
            last_update_time=self._last_update_time,
            metadata={
                'has_level': has_level,
                'camera_x': self._camera_x,
                'camera_y': self._camera_y,
            }
        )
    
    def load_level(self, level_data: Any):
        if isinstance(level_data, Level):
            self._current_level = level_data
        elif isinstance(level_data, dict):
            if level_data.get('procedural', False):
                seed = level_data.get('seed', None)
                width = level_data.get('width', 200)
                height = level_data.get('height', 15)
                tile_size = level_data.get('tile_size', 40)
                world_state = level_data.get('world_state', None)
                difficulty_ai = level_data.get('difficulty_ai', None)
                
                self._current_level = create_procedural_level(
                    seed=seed,
                    world_state_manager=world_state,
                    difficulty_ai=difficulty_ai,
                    width=width,
                    height=height,
                    tile_size=tile_size
                )
            else:
                self._current_level = create_sample_level()
        else:
            self._current_level = create_sample_level()
        
        self._camera_x = 0
        self._camera_y = 0
        return self._current_level
    
    def create_sample_level(self) -> Level:
        self._current_level = create_sample_level()
        return self._current_level
    
    def create_procedural_level(self, seed: Optional[int] = None, **kwargs) -> ProceduralLevel:
        self._current_level = create_procedural_level(seed=seed, **kwargs)
        return self._current_level
    
    def get_current_level(self) -> Optional[Level]:
        return self._current_level
    
    def get_tiles(self) -> List[Any]:
        if self._current_level:
            return list(self._current_level.tiles)
        return []
    
    def get_question_blocks(self) -> List[Any]:
        if self._current_level:
            return list(self._current_level.question_blocks)
        return []
    
    def get_bricks(self) -> List[Any]:
        if self._current_level:
            return list(self._current_level.bricks)
        return []
    
    def get_destructible_blocks(self) -> List[Any]:
        if self._current_level and hasattr(self._current_level, 'destructible_blocks'):
            return list(self._current_level.destructible_blocks)
        return []
    
    def get_bouncy_blocks(self) -> List[Any]:
        if self._current_level and hasattr(self._current_level, 'bouncy_blocks'):
            return list(self._current_level.bouncy_blocks)
        return []
    
    def get_ice_blocks(self) -> List[Any]:
        if self._current_level and hasattr(self._current_level, 'ice_blocks'):
            return list(self._current_level.ice_blocks)
        return []
    
    def get_spring_blocks(self) -> List[Any]:
        if self._current_level and hasattr(self._current_level, 'spring_blocks'):
            return list(self._current_level.spring_blocks)
        return []
    
    def destroy_tile(self, tile: Any):
        if self._current_level and hasattr(self._current_level, 'record_tile_destruction'):
            self._current_level.record_tile_destruction(tile)
        
        for callback in self._on_tile_destroy_callbacks:
            callback(tile)
    
    def add_tile_destroy_callback(self, callback: Callable):
        self._on_tile_destroy_callbacks.append(callback)
    
    def get_camera_offset(self) -> Tuple[int, int]:
        return (self._camera_x, self._camera_y)
    
    def update_camera(self, player: Any):
        if self._current_level:
            if hasattr(player, 'rect'):
                self._current_level.update_camera(player)
                self._camera_x = int(self._current_level.camera_x)
                self._camera_y = int(self._current_level.camera_y)
    
    def get_player_start(self) -> Tuple[int, int]:
        if self._current_level and hasattr(self._current_level, 'get_player_start'):
            return self._current_level.get_player_start()
        return (100, 400)
    
    def get_enemy_placements(self) -> List:
        if self._current_level and hasattr(self._current_level, 'get_enemy_placements'):
            return self._current_level.get_enemy_placements()
        return []
    
    def get_item_placements(self) -> List:
        if self._current_level and hasattr(self._current_level, 'get_item_placements'):
            return self._current_level.get_item_placements()
        return []
    
    def draw(self, surface: pygame.Surface, player: Any):
        if self._current_level:
            self._current_level.draw(surface, player)
