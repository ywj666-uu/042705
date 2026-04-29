from typing import Optional, Any, List, Type, Callable
from .entity import Entity, EntityManager
from .component import Component
from .system import System, SystemManager, SystemPriority
from .event_bus import EventBus, Event


class World:
    def __init__(self):
        self._entity_manager = EntityManager()
        self._system_manager = SystemManager()
        self._event_bus = EventBus()
        self._resources: dict = {}
        self._running: bool = False
        self._initialized: bool = False
        
    @property
    def entities(self) -> EntityManager:
        return self._entity_manager
    
    @property
    def systems(self) -> SystemManager:
        return self._system_manager
    
    @property
    def events(self) -> EventBus:
        return self._event_bus
    
    def initialize(self):
        if not self._initialized:
            self._system_manager.initialize_all()
            self._initialized = True
        return self
    
    def create_entity(self) -> Entity:
        return self._entity_manager.create_entity()
    
    def create_entity_with(self, *components: Any) -> Entity:
        entity = self._entity_manager.create_entity()
        for component in components:
            entity.add_component(component)
            self._entity_manager.register_component(entity, type(component))
        return entity
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self._entity_manager.get_entity(entity_id)
    
    def destroy_entity(self, entity: Entity) -> bool:
        return self._entity_manager.destroy_entity(entity.entity_id)
    
    def add_system(self, system: System, priority: Optional[int] = None) -> 'World':
        if priority is not None:
            system._priority = priority
        system.set_world(self)
        system.set_event_bus(self._event_bus)
        self._system_manager.add_system(system)
        return self
    
    def remove_system(self, system: System) -> bool:
        return self._system_manager.remove_system(system)
    
    def get_system(self, system_type: Type[System]) -> Optional[System]:
        return self._system_manager.get_system(system_type)
    
    def get_entities_with_component(self, component_type: Type[Component]) -> List[Entity]:
        return self._entity_manager.get_entities_with_component(component_type)
    
    def get_entities_with_components(self, *component_types: Type[Component]) -> List[Entity]:
        return self._entity_manager.get_entities_with_components(*component_types)
    
    def add_resource(self, name: str, resource: Any) -> 'World':
        self._resources[name] = resource
        return self
    
    def get_resource(self, name: str) -> Optional[Any]:
        return self._resources.get(name)
    
    def remove_resource(self, name: str) -> bool:
        if name in self._resources:
            del self._resources[name]
            return True
        return False
    
    def emit_event(self, event: Event):
        self._event_bus.emit(event)
    
    def subscribe_to_event(self, event_type: Type[Event], handler: Callable[[Event], None]):
        self._event_bus.subscribe(event_type, handler)
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
        self._system_manager.update_all(delta_time)
        self._entity_manager.cleanup_destroyed()
    
    def render(self, surface: Any, camera: Any = None):
        self._system_manager.render_all(surface, camera)
    
    def cleanup(self):
        self._system_manager.cleanup_all()
        self._entity_manager.clear()
        self._event_bus.clear_all()
        self._resources.clear()
        self._initialized = False
        self._running = False
    
    def clear(self):
        self._entity_manager.clear()
        self._system_manager.clear()
        self._event_bus.clear_all()
        self._resources.clear()
        self._initialized = False
        self._running = False
