import json
import pygame
from typing import Dict, Any, Optional, List, Tuple, Type
from pathlib import Path

from .models import (
    LevelData,
    TilePlacement,
    EnemyPlacement,
    ItemPlacement,
    ZoneDefinition,
    TileTypeDefinition,
)

from tile import Tile
from settings import *


class TileRegistry:
    def __init__(self):
        self._tile_types: Dict[str, TileTypeDefinition] = {}
        self._tile_creators: Dict[str, Type[Tile]] = {}
        
    def register_type(self, type_id: str, definition: TileTypeDefinition):
        self._tile_types[type_id] = definition
        
    def register_creator(self, type_id: str, creator: Type[Tile]):
        self._tile_creators[type_id] = creator
        
    def get_definition(self, type_id: str) -> Optional[TileTypeDefinition]:
        return self._tile_types.get(type_id)
        
    def has_type(self, type_id: str) -> bool:
        return type_id in self._tile_types
        
    def create_tile(self, placement: TilePlacement, tile_size: int = 40) -> Tile:
        type_id = placement.type_id
        
        width = placement.width * tile_size
        height = placement.height * tile_size
        x = placement.grid_x * tile_size
        y = placement.grid_y * tile_size
        
        tile = Tile(
            x=x,
            y=y,
            width=width,
            height=height,
            tile_type=type_id,
            content=placement.content
        )
        
        if placement.hp is not None:
            tile.hp = placement.hp
            
        if placement.is_empty:
            tile.is_empty = placement.is_empty
            
        return tile
        
    def create_default_tiles(self):
        default_types = [
            {
                'type_id': GROUND,
                'display_name': 'Ground',
                'solid': True,
                'effect': 'none',
                'color': BROWN,
                'highlight_color': GREEN,
            },
            {
                'type_id': BRICK,
                'display_name': 'Brick',
                'solid': True,
                'effect': 'none',
                'color': ORANGE,
                'highlight_color': BROWN,
            },
            {
                'type_id': QUESTION_BLOCK,
                'display_name': 'Question Block',
                'solid': True,
                'effect': 'none',
                'color': YELLOW,
                'highlight_color': ORANGE,
                'can_contain_item': True,
                'is_question_block': True,
                'animated': True,
                'animation_frames': 2,
            },
            {
                'type_id': PIPE,
                'display_name': 'Pipe',
                'solid': True,
                'effect': 'none',
                'color': GREEN,
                'is_pipe': True,
            },
            {
                'type_id': BOUNCY_BLOCK,
                'display_name': 'Bouncy Block',
                'solid': True,
                'effect': 'bouncy',
                'bounce_multiplier': BOUNCY_MULTIPLIER,
                'color': (255, 100, 150),
                'animated': True,
            },
            {
                'type_id': ICE_BLOCK,
                'display_name': 'Ice Block',
                'solid': True,
                'effect': 'ice',
                'friction': ICE_FRICTION,
                'color': (180, 220, 255),
            },
            {
                'type_id': SPRING_BLOCK,
                'display_name': 'Spring Block',
                'solid': True,
                'effect': 'spring',
                'bounce_multiplier': SPRING_BOUNCE_MULTIPLIER,
                'color': (255, 150, 50),
                'animated': True,
            },
            {
                'type_id': DESTRUCTIBLE_BRICK,
                'display_name': 'Destructible Brick',
                'solid': True,
                'effect': 'destructible',
                'hp': DESTRUCTIBLE_HP,
                'color': (180, 120, 60),
            },
        ]
        
        for td in default_types:
            from .models import TileEffectType
            definition = TileTypeDefinition(
                type_id=td['type_id'],
                display_name=td['display_name'],
                solid=td['solid'],
                effect=TileEffectType(td['effect']),
                bounce_multiplier=td.get('bounce_multiplier', 1.0),
                friction=td.get('friction', 1.0),
                hp=td.get('hp', 1),
                color=td['color'],
                highlight_color=td.get('highlight_color'),
                animation_frames=td.get('animation_frames', 1),
                animated=td.get('animated', False),
                can_contain_item=td.get('can_contain_item', False),
                is_question_block=td.get('is_question_block', False),
                is_pipe=td.get('is_pipe', False),
            )
            self.register_type(td['type_id'], definition)


class LevelDataFactory:
    def __init__(self):
        self._tile_registry = TileRegistry()
        self._tile_registry.create_default_tiles()
        
    @property
    def tile_registry(self) -> TileRegistry:
        return self._tile_registry
        
    def load_from_file(self, filepath: str) -> LevelData:
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Level file not found: {filepath}")
            
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        return self.load_from_dict(data)
        
    def load_from_dict(self, data: Dict[str, Any]) -> LevelData:
        level_data = LevelData.from_dict(data)
        
        for type_id, definition in level_data.tile_types.items():
            self._tile_registry.register_type(type_id, definition)
            
        return level_data
        
    def save_to_file(self, level_data: LevelData, filepath: str):
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(level_data.to_dict(), f, indent=2, ensure_ascii=False)
            
    def create_tiles(self, level_data: LevelData) -> List[Tile]:
        tiles = []
        tile_size = level_data.config.tile_size
        
        for placement in level_data.tiles:
            if self._tile_registry.has_type(placement.type_id):
                tile = self._tile_registry.create_tile(placement, tile_size)
                tiles.append(tile)
            else:
                print(f"Warning: Unknown tile type '{placement.type_id}', skipping")
                
        return tiles
        
    def create_tiles_by_group(self, level_data: LevelData) -> Dict[str, List[Tile]]:
        tiles = self.create_tiles(level_data)
        
        groups = {
            'all': tiles,
            'ground': [],
            'bricks': [],
            'question_blocks': [],
            'bouncy_blocks': [],
            'ice_blocks': [],
            'spring_blocks': [],
            'destructible_blocks': [],
            'pipes': [],
        }
        
        for tile in tiles:
            tile_type = tile.type
            if tile_type == GROUND:
                groups['ground'].append(tile)
            elif tile_type == BRICK:
                groups['bricks'].append(tile)
            elif tile_type == QUESTION_BLOCK:
                groups['question_blocks'].append(tile)
            elif tile_type == BOUNCY_BLOCK:
                groups['bouncy_blocks'].append(tile)
            elif tile_type == ICE_BLOCK:
                groups['ice_blocks'].append(tile)
            elif tile_type == SPRING_BLOCK:
                groups['spring_blocks'].append(tile)
            elif tile_type == DESTRUCTIBLE_BRICK:
                groups['destructible_blocks'].append(tile)
            elif tile_type == PIPE:
                groups['pipes'].append(tile)
                
        return groups
        
    def create_enemy_placements(self, level_data: LevelData) -> List[EnemyPlacement]:
        return level_data.enemies.copy()
        
    def create_item_placements(self, level_data: LevelData) -> List[ItemPlacement]:
        return level_data.items.copy()
        
    def create_zones(self, level_data: LevelData) -> List[Dict[str, Any]]:
        zones = []
        for zone in level_data.zones:
            zones.append({
                'id': zone.zone_id,
                'type': zone.zone_type,
                'x_start': zone.grid_x_start,
                'x_end': zone.grid_x_end,
                'y_start': zone.grid_y_start,
                'y_end': zone.grid_y_end,
                'danger_level': zone.danger_level,
                'enemy_density': zone.enemy_density,
                'item_density': zone.item_density,
                'background_color': zone.background_color,
                'music': zone.music,
                'metadata': zone.metadata,
            })
        return zones
        
    def get_start_position(self, level_data: LevelData) -> Tuple[int, int]:
        x, y = level_data.config.start_position
        tile_size = level_data.config.tile_size
        return (x * tile_size, y * tile_size)
        
    def get_goal_position(self, level_data: LevelData) -> Tuple[int, int]:
        x, y = level_data.config.goal_position
        tile_size = level_data.config.tile_size
        return (x * tile_size, y * tile_size)


_level_factory_instance: Optional[LevelDataFactory] = None


def get_level_factory() -> LevelDataFactory:
    global _level_factory_instance
    if _level_factory_instance is None:
        _level_factory_instance = LevelDataFactory()
    return _level_factory_instance


def reset_level_factory():
    global _level_factory_instance
    _level_factory_instance = LevelDataFactory()
    return _level_factory_instance
