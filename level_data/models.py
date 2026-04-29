from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum, auto


class EntityType(Enum):
    TILE = "tile"
    ENEMY = "enemy"
    ITEM = "item"
    PLAYER_START = "player_start"
    GOAL = "goal"
    ZONE = "zone"


class TileEffectType(Enum):
    NONE = "none"
    BOUNCY = "bouncy"
    ICE = "ice"
    SPRING = "spring"
    DESTRUCTIBLE = "destructible"


@dataclass
class TileTypeDefinition:
    type_id: str
    display_name: str
    solid: bool = True
    one_way: bool = False
    effect: TileEffectType = TileEffectType.NONE
    
    bounce_multiplier: float = 1.0
    friction: float = 1.0
    hp: int = 1
    
    color: Tuple[int, int, int] = (100, 100, 100)
    highlight_color: Optional[Tuple[int, int, int]] = None
    
    animation_frames: int = 1
    animated: bool = False
    
    can_contain_item: bool = False
    is_question_block: bool = False
    is_pipe: bool = False
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TilePlacement:
    type_id: str
    grid_x: int
    grid_y: int
    width: int = 1
    height: int = 1
    
    content: Optional[str] = None
    hp: Optional[int] = None
    is_empty: bool = False
    
    rotation: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnemyPlacement:
    enemy_type: str
    grid_x: int
    grid_y: int
    
    patrol_left: Optional[int] = None
    patrol_right: Optional[int] = None
    direction: str = "left"
    
    ai_type: str = "patrol"
    speed: Optional[float] = None
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ItemPlacement:
    item_type: str
    grid_x: int
    grid_y: int
    
    guaranteed: bool = True
    respawn: bool = False
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ZoneDefinition:
    zone_id: str
    zone_type: str
    
    grid_x_start: int
    grid_x_end: int
    grid_y_start: int = 0
    grid_y_end: int = 999
    
    danger_level: float = 0.5
    enemy_density: float = 1.0
    item_density: float = 1.0
    
    background_color: Optional[Tuple[int, int, int]] = None
    music: Optional[str] = None
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LevelMetadata:
    name: str = "Unnamed Level"
    author: str = "Unknown"
    version: str = "1.0.0"
    description: str = ""
    difficulty: str = "normal"
    tags: List[str] = field(default_factory=list)
    
    created_at: Optional[str] = None
    modified_at: Optional[str] = None


@dataclass
class LevelConfiguration:
    width: int = 100
    height: int = 15
    tile_size: int = 40
    
    gravity: float = 0.8
    player_speed: float = 5.0
    player_jump_speed: float = -15.0
    
    start_position: Tuple[int, int] = (5, 8)
    goal_position: Tuple[int, int] = (95, 8)
    
    background_color: Tuple[int, int, int] = (107, 140, 255)
    sky_color: Optional[Tuple[int, int, int]] = None
    
    metadata: LevelMetadata = field(default_factory=LevelMetadata)


@dataclass
class LevelData:
    version: str = "1.0.0"
    
    config: LevelConfiguration = field(default_factory=LevelConfiguration)
    
    tile_types: Dict[str, TileTypeDefinition] = field(default_factory=dict)
    
    tiles: List[TilePlacement] = field(default_factory=list)
    enemies: List[EnemyPlacement] = field(default_factory=list)
    items: List[ItemPlacement] = field(default_factory=list)
    zones: List[ZoneDefinition] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LevelData':
        config_data = data.get('config', {})
        config = LevelConfiguration(
            width=config_data.get('width', 100),
            height=config_data.get('height', 15),
            tile_size=config_data.get('tile_size', 40),
            gravity=config_data.get('gravity', 0.8),
            player_speed=config_data.get('player_speed', 5.0),
            player_jump_speed=config_data.get('player_jump_speed', -15.0),
            start_position=tuple(config_data.get('start_position', [5, 8])),
            goal_position=tuple(config_data.get('goal_position', [95, 8])),
            background_color=tuple(config_data.get('background_color', [107, 140, 255])),
        )
        
        tile_types = {}
        for type_id, type_data in data.get('tile_types', {}).items():
            tile_types[type_id] = TileTypeDefinition(
                type_id=type_id,
                display_name=type_data.get('display_name', type_id),
                solid=type_data.get('solid', True),
                one_way=type_data.get('one_way', False),
                effect=TileEffectType(type_data.get('effect', 'none')),
                bounce_multiplier=type_data.get('bounce_multiplier', 1.0),
                friction=type_data.get('friction', 1.0),
                hp=type_data.get('hp', 1),
                color=tuple(type_data.get('color', [100, 100, 100])),
                highlight_color=tuple(type_data.get('highlight_color', [])) if type_data.get('highlight_color') else None,
                animation_frames=type_data.get('animation_frames', 1),
                animated=type_data.get('animated', False),
                can_contain_item=type_data.get('can_contain_item', False),
                is_question_block=type_data.get('is_question_block', False),
                is_pipe=type_data.get('is_pipe', False),
                metadata=type_data.get('metadata', {})
            )
            
        tiles = []
        for tile_data in data.get('tiles', []):
            tiles.append(TilePlacement(
                type_id=tile_data['type'],
                grid_x=tile_data['x'],
                grid_y=tile_data['y'],
                width=tile_data.get('width', 1),
                height=tile_data.get('height', 1),
                content=tile_data.get('content'),
                hp=tile_data.get('hp'),
                is_empty=tile_data.get('is_empty', False),
                rotation=tile_data.get('rotation', 0.0),
                scale_x=tile_data.get('scale_x', 1.0),
                scale_y=tile_data.get('scale_y', 1.0),
                metadata=tile_data.get('metadata', {})
            ))
            
        enemies = []
        for enemy_data in data.get('enemies', []):
            enemies.append(EnemyPlacement(
                enemy_type=enemy_data['type'],
                grid_x=enemy_data['x'],
                grid_y=enemy_data['y'],
                patrol_left=enemy_data.get('patrol_left'),
                patrol_right=enemy_data.get('patrol_right'),
                direction=enemy_data.get('direction', 'left'),
                ai_type=enemy_data.get('ai_type', 'patrol'),
                speed=enemy_data.get('speed'),
                metadata=enemy_data.get('metadata', {})
            ))
            
        items = []
        for item_data in data.get('items', []):
            items.append(ItemPlacement(
                item_type=item_data['type'],
                grid_x=item_data['x'],
                grid_y=item_data['y'],
                guaranteed=item_data.get('guaranteed', True),
                respawn=item_data.get('respawn', False),
                metadata=item_data.get('metadata', {})
            ))
            
        zones = []
        for zone_data in data.get('zones', []):
            zones.append(ZoneDefinition(
                zone_id=zone_data['id'],
                zone_type=zone_data['type'],
                grid_x_start=zone_data.get('x_start', 0),
                grid_x_end=zone_data.get('x_end', 999),
                grid_y_start=zone_data.get('y_start', 0),
                grid_y_end=zone_data.get('y_end', 999),
                danger_level=zone_data.get('danger_level', 0.5),
                enemy_density=zone_data.get('enemy_density', 1.0),
                item_density=zone_data.get('item_density', 1.0),
                background_color=tuple(zone_data['background_color']) if zone_data.get('background_color') else None,
                music=zone_data.get('music'),
                metadata=zone_data.get('metadata', {})
            ))
            
        return cls(
            version=data.get('version', '1.0.0'),
            config=config,
            tile_types=tile_types,
            tiles=tiles,
            enemies=enemies,
            items=items,
            zones=zones
        )
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            'version': self.version,
            'config': {
                'width': self.config.width,
                'height': self.config.height,
                'tile_size': self.config.tile_size,
                'gravity': self.config.gravity,
                'player_speed': self.config.player_speed,
                'player_jump_speed': self.config.player_jump_speed,
                'start_position': list(self.config.start_position),
                'goal_position': list(self.config.goal_position),
                'background_color': list(self.config.background_color),
            },
            'tile_types': {
                type_id: {
                    'display_name': tt.display_name,
                    'solid': tt.solid,
                    'one_way': tt.one_way,
                    'effect': tt.effect.value,
                    'bounce_multiplier': tt.bounce_multiplier,
                    'friction': tt.friction,
                    'hp': tt.hp,
                    'color': list(tt.color),
                    'highlight_color': list(tt.highlight_color) if tt.highlight_color else None,
                    'animation_frames': tt.animation_frames,
                    'animated': tt.animated,
                    'can_contain_item': tt.can_contain_item,
                    'is_question_block': tt.is_question_block,
                    'is_pipe': tt.is_pipe,
                }
                for type_id, tt in self.tile_types.items()
            },
            'tiles': [
                {
                    'type': t.type_id,
                    'x': t.grid_x,
                    'y': t.grid_y,
                    'width': t.width,
                    'height': t.height,
                    'content': t.content,
                    'hp': t.hp,
                    'is_empty': t.is_empty,
                }
                for t in self.tiles
            ],
            'enemies': [
                {
                    'type': e.enemy_type,
                    'x': e.grid_x,
                    'y': e.grid_y,
                    'patrol_left': e.patrol_left,
                    'patrol_right': e.patrol_right,
                    'direction': e.direction,
                    'ai_type': e.ai_type,
                    'speed': e.speed,
                }
                for e in self.enemies
            ],
            'items': [
                {
                    'type': i.item_type,
                    'x': i.grid_x,
                    'y': i.grid_y,
                    'guaranteed': i.guaranteed,
                    'respawn': i.respawn,
                }
                for i in self.items
            ],
            'zones': [
                {
                    'id': z.zone_id,
                    'type': z.zone_type,
                    'x_start': z.grid_x_start,
                    'x_end': z.grid_x_end,
                    'y_start': z.grid_y_start,
                    'y_end': z.grid_y_end,
                    'danger_level': z.danger_level,
                    'enemy_density': z.enemy_density,
                    'item_density': z.item_density,
                    'background_color': list(z.background_color) if z.background_color else None,
                    'music': z.music,
                }
                for z in self.zones
            ],
        }
