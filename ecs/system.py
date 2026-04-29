from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from enum import Enum, auto
import heapq


class SystemPriority(Enum):
    HIGHEST = 0
    INPUT = 10
    AI = 20
    PHYSICS = 30
    COLLISION = 40
    GAMEPLAY = 50
    ANIMATION = 60
    PARTICLES = 70
    RENDER = 80
    LOWEST = 999


class System(ABC):
    def __init__(self, priority: int = SystemPriority.GAMEPLAY.value):
        self._priority = priority
        self._enabled: bool = True
        self._world: Optional[Any] = None
        self._event_bus: Optional[Any] = None
        self._initialized: bool = False
    
    @property
    def priority(self) -> int:
        return self._priority
    
    @property
    def is_enabled(self) -> bool:
        return self._enabled
    
    @property
    def is_initialized(self) -> bool:
        return self._initialized
    
    def enable(self):
        self._enabled = True
    
    def disable(self):
        self._enabled = False
    
    def set_world(self, world: Any):
        self._world = world
    
    def set_event_bus(self, event_bus: Any):
        self._event_bus = event_bus
    
    def initialize(self):
        if not self._initialized:
            self.on_initialize()
            self._initialized = True
    
    @abstractmethod
    def on_initialize(self):
        pass
    
    @abstractmethod
    def update(self, delta_time: float):
        pass
    
    def render(self, surface: Any, camera: Any = None):
        pass
    
    def cleanup(self):
        pass
    
    def emit_event(self, event: Any):
        if self._event_bus:
            self._event_bus.emit(event)
    
    def subscribe_to_event(self, event_type: type, handler: Callable):
        if self._event_bus:
            self._event_bus.subscribe(event_type, handler)


class SystemManager:
    def __init__(self):
        self._systems: List[System] = []
        self._systems_by_priority: List[System] = []
        self._initialized: bool = False
    
    def add_system(self, system: System) -> 'SystemManager':
        if system not in self._systems:
            self._systems.append(system)
            self._resort_systems()
        return self
    
    def remove_system(self, system: System) -> bool:
        if system in self._systems:
            self._systems.remove(system)
            self._resort_systems()
            return True
        return False
    
    def get_system(self, system_type: type) -> Optional[System]:
        for system in self._systems:
            if isinstance(system, system_type):
                return system
        return None
    
    def _resort_systems(self):
        self._systems_by_priority = sorted(self._systems, key=lambda s: s.priority)
    
    def initialize_all(self):
        for system in self._systems_by_priority:
            if not system.is_initialized:
                system.initialize()
        self._initialized = True
    
    def update_all(self, delta_time: float = 1.0):
        for system in self._systems_by_priority:
            if system.is_enabled:
                system.update(delta_time)
    
    def render_all(self, surface: Any, camera: Any = None):
        for system in self._systems_by_priority:
            if system.is_enabled:
                system.render(surface, camera)
    
    def cleanup_all(self):
        for system in self._systems:
            system.cleanup()
    
    def clear(self):
        self.cleanup_all()
        self._systems.clear()
        self._systems_by_priority.clear()
        self._initialized = False
