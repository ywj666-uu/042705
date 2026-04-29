from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Type
from enum import Enum, auto
import time


class EventType(Enum):
    PLAYER_JUMP = auto()
    PLAYER_LAND = auto()
    PLAYER_DEATH = auto()
    PLAYER_STATE_CHANGE = auto()
    ENEMY_DEFEAT = auto()
    ENEMY_SPAWN = auto()
    COIN_COLLECT = auto()
    POWERUP_COLLECT = auto()
    TILE_DESTROY = auto()
    ZONE_ENTER = auto()
    INPUT_ACTION = auto()
    COLLISION_DETECT = auto()
    GAME_STATE_CHANGE = auto()
    REWIND_START = auto()
    REWIND_STOP = auto()
    CUSTOM = auto()


@dataclass
class Event:
    event_type: EventType = EventType.CUSTOM
    timestamp: float = field(default_factory=lambda: time.time())
    source: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)
    
    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)


@dataclass
class PlayerJumpEvent(Event):
    event_type: EventType = EventType.PLAYER_JUMP
    player_x: float = 0.0
    player_y: float = 0.0
    jump_height: float = 0.0
    perfect: bool = False


@dataclass
class PlayerLandEvent(Event):
    event_type: EventType = EventType.PLAYER_LAND
    player_x: float = 0.0
    player_y: float = 0.0
    velocity_y: float = 0.0


@dataclass
class PlayerDeathEvent(Event):
    event_type: EventType = EventType.PLAYER_DEATH
    player_x: float = 0.0
    player_y: float = 0.0
    cause: str = "unknown"


@dataclass
class EnemyDefeatEvent(Event):
    event_type: EventType = EventType.ENEMY_DEFEAT
    enemy_type: str = "goomba"
    enemy_x: float = 0.0
    enemy_y: float = 0.0
    defeat_type: str = "stomp"
    score: int = 100


@dataclass
class CoinCollectEvent(Event):
    event_type: EventType = EventType.COIN_COLLECT
    coin_x: float = 0.0
    coin_y: float = 0.0
    count: int = 1


@dataclass
class PowerupCollectEvent(Event):
    event_type: EventType = EventType.POWERUP_COLLECT
    powerup_type: str = "mushroom"
    powerup_x: float = 0.0
    powerup_y: float = 0.0
    score: int = 1000


@dataclass
class TileDestroyEvent(Event):
    event_type: EventType = EventType.TILE_DESTROY
    tile_type: str = "ground"
    tile_x: float = 0.0
    tile_y: float = 0.0
    grid_x: int = 0
    grid_y: int = 0


@dataclass
class ZoneEnterEvent(Event):
    event_type: EventType = EventType.ZONE_ENTER
    zone_id: str = "zone_0"
    zone_type: str = "normal"
    danger_level: float = 0.5
    player_x: float = 0.0


class IEventListener:
    def on_event(self, event: Event):
        raise NotImplementedError()


class EventBus:
    def __init__(self):
        self._subscribers: Dict[Type[Event], List[Callable[[Event], None]]] = {}
        self._listeners: List[IEventListener] = []
        self._event_queue: List[Event] = []
        self._max_queue_size: int = 1000
        
    def subscribe(self, event_type: Type[Event], handler: Callable[[Event], None]) -> 'EventBus':
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        if handler not in self._subscribers[event_type]:
            self._subscribers[event_type].append(handler)
        return self
    
    def unsubscribe(self, event_type: Type[Event], handler: Callable[[Event], None]) -> bool:
        if event_type in self._subscribers:
            if handler in self._subscribers[event_type]:
                self._subscribers[event_type].remove(handler)
                return True
        return False
    
    def add_listener(self, listener: IEventListener) -> 'EventBus':
        if listener not in self._listeners:
            self._listeners.append(listener)
        return self
    
    def remove_listener(self, listener: IEventListener) -> bool:
        if listener in self._listeners:
            self._listeners.remove(listener)
            return True
        return False
    
    def emit(self, event: Event):
        self._queue_event(event)
        self._dispatch_event(event)
    
    def emit_later(self, event: Event):
        self._queue_event(event)
    
    def _queue_event(self, event: Event):
        self._event_queue.append(event)
        if len(self._event_queue) > self._max_queue_size:
            self._event_queue = self._event_queue[-self._max_queue_size:]
    
    def _dispatch_event(self, event: Event):
        event_type = type(event)
        
        for handler in self._subscribers.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                print(f"Error in event handler for {event_type}: {e}")
        
        if event_type != Event:
            for handler in self._subscribers.get(Event, []):
                try:
                    handler(event)
                except Exception as e:
                    print(f"Error in generic event handler: {e}")
        
        for listener in self._listeners:
            try:
                listener.on_event(event)
            except Exception as e:
                print(f"Error in listener: {e}")
    
    def process_queue(self):
        events = self._event_queue.copy()
        self._event_queue.clear()
        for event in events:
            self._dispatch_event(event)
    
    def clear_queue(self):
        self._event_queue.clear()
    
    def get_recent_events(self, event_type: Optional[Type[Event]] = None, count: int = 10) -> List[Event]:
        if event_type:
            filtered = [e for e in self._event_queue if isinstance(e, event_type)]
            return filtered[-count:]
        return self._event_queue[-count:]
    
    def clear_subscribers(self):
        self._subscribers.clear()
    
    def clear_all(self):
        self._subscribers.clear()
        self._listeners.clear()
        self._event_queue.clear()
