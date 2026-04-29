import pygame
import random
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass, field
from .interfaces import IProcGenService, ServiceStatus

from procgen import (
    LevelGenerator,
    reset_level_generator,
    get_level_generator,
    reset_world_state,
    reset_difficulty_ai,
)


@dataclass
class TilePlacementData:
    x: int
    y: int
    tile_type: str
    content: Optional[str] = None
    hp: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnemyPlacementData:
    x: int
    y: int
    enemy_type: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ItemPlacementData:
    x: int
    y: int
    item_type: str
    guaranteed: bool = False


@dataclass
class ZoneData:
    id: str
    type: str
    x_start: int
    x_end: int
    danger_level: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GeneratedLevelData:
    seed: int
    width: int
    height: int
    tile_size: int
    tiles: List[TilePlacementData] = field(default_factory=list)
    enemies: List[EnemyPlacementData] = field(default_factory=list)
    items: List[ItemPlacementData] = field(default_factory=list)
    zones: List[ZoneData] = field(default_factory=list)
    player_start: Tuple[int, int] = (0, 0)
    goal_position: Tuple[int, int] = (0, 0)


class ProcGenService(IProcGenService):
    def __init__(self, default_seed: Optional[int] = None):
        self._name = "ProcGenService"
        self._initialized = False
        self._running = False
        self._last_update_time = 0.0
        
        self._default_seed = default_seed if default_seed is not None else random.randint(0, 1000000)
        self._last_generated: Optional[GeneratedLevelData] = None
        self._level_generator: Optional[LevelGenerator] = None
        self._world_state = None
        self._difficulty_ai = None
        
    def get_name(self) -> str:
        return self._name
    
    def initialize(self) -> bool:
        self._level_generator = reset_level_generator(self._default_seed)
        self._world_state = reset_world_state(self._default_seed)
        self._difficulty_ai = reset_difficulty_ai(self._default_seed)
        self._initialized = True
        self._running = True
        return True
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
        self._last_update_time = pygame.time.get_ticks() / 1000.0
    
    def shutdown(self) -> bool:
        self._last_generated = None
        self._level_generator = None
        self._world_state = None
        self._difficulty_ai = None
        self._running = False
        self._initialized = False
        return True
    
    def get_status(self) -> ServiceStatus:
        has_last = self._last_generated is not None
        return ServiceStatus(
            name=self._name,
            initialized=self._initialized,
            running=self._running,
            last_update_time=self._last_update_time,
            metadata={
                'default_seed': self._default_seed,
                'has_last_generated': has_last,
            }
        )
    
    def generate_level(self, seed: Optional[int] = None, width: int = 200, 
                       height: int = 15, tile_size: int = 40) -> GeneratedLevelData:
        if not self._initialized:
            self.initialize()
        
        actual_seed = seed if seed is not None else self._default_seed
        
        self._level_generator = reset_level_generator(actual_seed)
        
        if self._difficulty_ai:
            self._level_generator.set_difficulty_ai(self._difficulty_ai)
            
        if self._world_state:
            modifier = self._world_state.get_danger_modifier()
            self._level_generator.set_world_state_modifier(modifier)
        
        raw_level = self._level_generator.generate(width, height, tile_size)
        
        tiles_data = []
        for t in raw_level.tiles:
            tile_data = TilePlacementData(
                x=t.x,
                y=t.y,
                tile_type=t.tile_type,
                content=t.content if hasattr(t, 'content') else None,
                hp=t.hp if hasattr(t, 'hp') else 1,
                metadata=t.metadata if hasattr(t, 'metadata') else {}
            )
            tiles_data.append(tile_data)
        
        enemies_data = []
        for e in raw_level.enemies:
            enemy_data = EnemyPlacementData(
                x=e.x,
                y=e.y,
                enemy_type=e.enemy_type,
                metadata=e.metadata if hasattr(e, 'metadata') else {}
            )
            enemies_data.append(enemy_data)
        
        items_data = []
        for i in raw_level.items:
            item_data = ItemPlacementData(
                x=i.x,
                y=i.y,
                item_type=i.item_type,
                guaranteed=i.guaranteed if hasattr(i, 'guaranteed') else False
            )
            items_data.append(item_data)
        
        zones_data = []
        for z in raw_level.zones:
            zone_data = ZoneData(
                id=z.get('id', 'zone_0'),
                type=z.get('type', 'normal'),
                x_start=z.get('x_start', 0),
                x_end=z.get('x_end', 0),
                danger_level=z.get('danger_level', 0.5),
                metadata=z.get('metadata', {})
            )
            zones_data.append(zone_data)
        
        level_data = GeneratedLevelData(
            seed=actual_seed,
            width=width,
            height=height,
            tile_size=tile_size,
            tiles=tiles_data,
            enemies=enemies_data,
            items=items_data,
            zones=zones_data,
            player_start=raw_level.player_start,
            goal_position=raw_level.goal_position
        )
        
        self._last_generated = level_data
        return level_data
    
    def regenerate_zone(self, zone_id: str) -> ZoneData:
        if self._last_generated is None:
            raise ValueError("No level has been generated yet")
        
        for zone in self._last_generated.zones:
            if zone.id == zone_id:
                new_type = random.choice(['safe', 'normal', 'danger', 'reward'])
                zone.type = new_type
                zone.danger_level = {
                    'safe': 0.3,
                    'normal': 0.5,
                    'danger': 0.8,
                    'reward': 0.4
                }.get(new_type, 0.5)
                return zone
        
        raise ValueError(f"Zone {zone_id} not found")
    
    def get_last_generated(self) -> Optional[GeneratedLevelData]:
        return self._last_generated
    
    def get_world_state(self):
        return self._world_state
    
    def get_difficulty_ai(self):
        return self._difficulty_ai
    
    def set_seed(self, seed: int):
        self._default_seed = seed
        if self._initialized:
            self._level_generator = reset_level_generator(seed)
