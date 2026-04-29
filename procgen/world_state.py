import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from enum import Enum, auto
from collections import defaultdict


class TileModificationType(Enum):
    DESTROYED = auto()
    DAMAGED = auto()
    ACTIVATED = auto()
    BOUNCE_TRIGGERED = auto()


class EnemyActionType(Enum):
    KILLED = auto()
    SPAWNED = auto()
    DEFEATED = auto()


class PlayerEventType(Enum):
    JUMP = auto()
    DASH = auto()
    DEATH = auto()
    POWERUP = auto()
    COIN_COLLECTED = auto()
    LEVEL_START = auto()
    LEVEL_COMPLETE = auto()


@dataclass
class TileModification:
    x: int
    y: int
    tile_type: str
    modification_type: TileModificationType
    timestamp: float
    hp_before: int = 1
    hp_after: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "x": self.x,
            "y": self.y,
            "tile_type": self.tile_type,
            "modification_type": self.modification_type.name,
            "timestamp": self.timestamp,
            "hp_before": self.hp_before,
            "hp_after": self.hp_after,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TileModification':
        return cls(
            x=data["x"],
            y=data["y"],
            tile_type=data["tile_type"],
            modification_type=TileModificationType[data["modification_type"]],
            timestamp=data["timestamp"],
            hp_before=data.get("hp_before", 1),
            hp_after=data.get("hp_after", 0),
            metadata=data.get("metadata", {})
        )


@dataclass
class EnemyRecord:
    enemy_type: str
    x: int
    y: int
    action: EnemyActionType
    timestamp: float
    defeated_by: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "enemy_type": self.enemy_type,
            "x": self.x,
            "y": self.y,
            "action": self.action.name,
            "timestamp": self.timestamp,
            "defeated_by": self.defeated_by,
            "metadata": self.metadata
        }


@dataclass
class WorldZoneState:
    zone_id: str
    zone_type: str
    danger_level: float = 0.0
    explored: bool = False
    tiles_destroyed: int = 0
    enemies_killed: int = 0
    coins_collected: int = 0
    powerups_collected: int = 0
    player_deaths: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class TerrainInfluence:
    DANGER_INCREASE_PER_DESTRUCTION = 0.05
    SAFETY_INCREASE_PER_DEFEAT = 0.03
    COIN_DENSITY_MODIFIER = 0.1
    
    @staticmethod
    def calculate_danger_modifier(tiles_destroyed: int, enemies_killed: int,
                                   player_deaths: int, zone_danger: float) -> float:
        modifier = 1.0
        
        modifier += tiles_destroyed * TerrainInfluence.DANGER_INCREASE_PER_DESTRUCTION
        modifier -= enemies_killed * TerrainInfluence.SAFETY_INCREASE_PER_DEFEAT
        modifier += player_deaths * 0.1
        
        modifier += zone_danger * 0.5
        
        return max(0.5, min(3.0, modifier))
    
    @staticmethod
    def calculate_powerup_chance(base_chance: float, coins_collected: int,
                                 powerups_collected: int) -> float:
        modified = base_chance
        
        if coins_collected > 10:
            modified *= 1.2
        if powerups_collected > 3:
            modified *= 0.8
            
        return min(1.0, max(0.01, modified))
    
    @staticmethod
    def calculate_passage_alternation(tiles_destroyed: int) -> Dict[str, bool]:
        alternations = {}
        
        if tiles_destroyed >= 5:
            alternations["shortcut_unlocked"] = True
        if tiles_destroyed >= 10:
            alternations["secret_path"] = True
        if tiles_destroyed >= 15:
            alternations["alternative_route"] = True
            
        return alternations


class WorldStateManager:
    def __init__(self, seed: Optional[int] = None):
        import time
        self.session_start_time = time.time()
        self.seed = seed
        
        self._tile_modifications: Dict[Tuple[int, int], TileModification] = {}
        self._enemy_history: List[EnemyRecord] = []
        self._player_events: List[Tuple[float, PlayerEventType, Dict]] = []
        
        self._zone_states: Dict[str, WorldZoneState] = {}
        
        self._total_coins_collected = 0
        self._total_enemies_killed = 0
        self._total_tiles_destroyed = 0
        self._total_player_deaths = 0
        self._total_jumps = 0
        self._powerups_collected = 0
        
        self._current_zone: Optional[str] = None
        self._visited_zones: List[str] = []
        
        self._passage_alterations: Dict[str, bool] = {}
        
    def _get_timestamp(self) -> float:
        import time
        return time.time() - self.session_start_time
    
    def get_current_time(self) -> float:
        return self._get_timestamp()
    
    def record_tile_modification(self, x: int, y: int, tile_type: str,
                                   modification_type: TileModificationType,
                                   hp_before: int = 1, hp_after: int = 0,
                                   metadata: Optional[Dict] = None) -> TileModification:
        key = (x, y)
        
        modification = TileModification(
            x=x, y=y, tile_type=tile_type,
            modification_type=modification_type,
            timestamp=self._get_timestamp(),
            hp_before=hp_before,
            hp_after=hp_after,
            metadata=metadata or {}
        )
        
        self._tile_modifications[key] = modification
        
        if modification_type == TileModificationType.DESTROYED:
            self._total_tiles_destroyed += 1
            if self._current_zone and self._current_zone in self._zone_states:
                self._zone_states[self._current_zone].tiles_destroyed += 1
                
            self._passage_alterations.update(
                TerrainInfluence.calculate_passage_alternation(self._total_tiles_destroyed)
            )
            
        return modification
    
    def record_enemy_action(self, enemy_type: str, x: int, y: int,
                            action: EnemyActionType, defeated_by: Optional[str] = None,
                            metadata: Optional[Dict] = None) -> EnemyRecord:
        record = EnemyRecord(
            enemy_type=enemy_type, x=x, y=y,
            action=action,
            timestamp=self._get_timestamp(),
            defeated_by=defeated_by,
            metadata=metadata or {}
        )
        
        self._enemy_history.append(record)
        
        if action == EnemyActionType.KILLED or action == EnemyActionType.DEFEATED:
            self._total_enemies_killed += 1
            if self._current_zone and self._current_zone in self._zone_states:
                self._zone_states[self._current_zone].enemies_killed += 1
                
        return record
    
    def record_player_event(self, event_type: PlayerEventType,
                            metadata: Optional[Dict] = None) -> Tuple[float, PlayerEventType, Dict]:
        event = (self._get_timestamp(), event_type, metadata or {})
        self._player_events.append(event)
        
        if event_type == PlayerEventType.JUMP:
            self._total_jumps += 1
        elif event_type == PlayerEventType.DEATH:
            self._total_player_deaths += 1
            if self._current_zone and self._current_zone in self._zone_states:
                self._zone_states[self._current_zone].player_deaths += 1
        elif event_type == PlayerEventType.COIN_COLLECTED:
            self._total_coins_collected += 1
            if self._current_zone and self._current_zone in self._zone_states:
                self._zone_states[self._current_zone].coins_collected += 1
        elif event_type == PlayerEventType.POWERUP:
            self._powerups_collected += 1
            if self._current_zone and self._current_zone in self._zone_states:
                self._zone_states[self._current_zone].powerups_collected += 1
                
        return event
    
    def register_zone(self, zone_id: str, zone_type: str) -> WorldZoneState:
        if zone_id not in self._zone_states:
            self._zone_states[zone_id] = WorldZoneState(
                zone_id=zone_id,
                zone_type=zone_type
            )
        return self._zone_states[zone_id]
    
    def enter_zone(self, zone_id: str, zone_type: str = "unknown"):
        if zone_id not in self._zone_states:
            self.register_zone(zone_id, zone_type)
            
        if self._current_zone != zone_id:
            if self._current_zone and self._current_zone not in self._visited_zones:
                self._visited_zones.append(self._current_zone)
                
            self._current_zone = zone_id
            if zone_id not in self._visited_zones:
                self._visited_zones.append(zone_id)
                
            if zone_id in self._zone_states:
                self._zone_states[zone_id].explored = True
    
    def get_zone_state(self, zone_id: str) -> Optional[WorldZoneState]:
        return self._zone_states.get(zone_id)
    
    def get_current_zone_state(self) -> Optional[WorldZoneState]:
        if self._current_zone:
            return self._zone_states.get(self._current_zone)
        return None
    
    def get_tile_modification(self, x: int, y: int) -> Optional[TileModification]:
        return self._tile_modifications.get((x, y))
    
    def is_tile_destroyed(self, x: int, y: int) -> bool:
        mod = self.get_tile_modification(x, y)
        if mod:
            return mod.modification_type == TileModificationType.DESTROYED
        return False
    
    def get_tile_damage(self, x: int, y: int) -> int:
        mod = self.get_tile_modification(x, y)
        if mod:
            return mod.hp_before - mod.hp_after
        return 0
    
    def get_danger_modifier(self) -> float:
        zone_state = self.get_current_zone_state()
        if zone_state:
            return TerrainInfluence.calculate_danger_modifier(
                zone_state.tiles_destroyed,
                zone_state.enemies_killed,
                zone_state.player_deaths,
                zone_state.danger_level
            )
        return 1.0
    
    def get_powerup_chance(self, base_chance: float) -> float:
        return TerrainInfluence.calculate_powerup_chance(
            base_chance,
            self._total_coins_collected,
            self._powerups_collected
        )
    
    def has_passage_alteration(self, alteration: str) -> bool:
        return self._passage_alterations.get(alteration, False)
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_coins": self._total_coins_collected,
            "total_enemies_killed": self._total_enemies_killed,
            "total_tiles_destroyed": self._total_tiles_destroyed,
            "total_deaths": self._total_player_deaths,
            "total_jumps": self._total_jumps,
            "powerups_collected": self._powerups_collected,
            "visited_zones": len(self._visited_zones),
            "session_duration": self._get_timestamp(),
            "passage_alterations": self._passage_alterations,
            "danger_modifier": self.get_danger_modifier()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_start_time": self.session_start_time,
            "seed": self.seed,
            "total_coins_collected": self._total_coins_collected,
            "total_enemies_killed": self._total_enemies_killed,
            "total_tiles_destroyed": self._total_tiles_destroyed,
            "total_player_deaths": self._total_player_deaths,
            "total_jumps": self._total_jumps,
            "powerups_collected": self._powerups_collected,
            "current_zone": self._current_zone,
            "visited_zones": self._visited_zones,
            "passage_alterations": self._passage_alterations,
            "tile_modifications": {
                f"{k[0]},{k[1]}": v.to_dict()
                for k, v in self._tile_modifications.items()
            },
            "enemy_history": [e.to_dict() for e in self._enemy_history],
            "zone_states": {
                k: v.to_dict() for k, v in self._zone_states.items()
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorldStateManager':
        state = cls(data.get("seed"))
        state.session_start_time = data.get("session_start_time", state.session_start_time)
        state._total_coins_collected = data.get("total_coins_collected", 0)
        state._total_enemies_killed = data.get("total_enemies_killed", 0)
        state._total_tiles_destroyed = data.get("total_tiles_destroyed", 0)
        state._total_player_deaths = data.get("total_player_deaths", 0)
        state._total_jumps = data.get("total_jumps", 0)
        state._powerups_collected = data.get("powerups_collected", 0)
        state._current_zone = data.get("current_zone")
        state._visited_zones = data.get("visited_zones", [])
        state._passage_alterations = data.get("passage_alterations", {})
        
        for key_str, mod_data in data.get("tile_modifications", {}).items():
            x, y = map(int, key_str.split(","))
            state._tile_modifications[(x, y)] = TileModification.from_dict(mod_data)
            
        return state
    
    def save_to_file(self, filepath: str):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'WorldStateManager':
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)


_world_state_instance: Optional[WorldStateManager] = None


def get_world_state() -> WorldStateManager:
    global _world_state_instance
    if _world_state_instance is None:
        _world_state_instance = WorldStateManager()
    return _world_state_instance


def reset_world_state(seed: Optional[int] = None):
    global _world_state_instance
    _world_state_instance = WorldStateManager(seed)
    return _world_state_instance
