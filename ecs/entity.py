from typing import Dict, Any, Optional, Set, List
from uuid import uuid4
from dataclasses import dataclass, field


@dataclass
class Entity:
    entity_id: str = field(default_factory=lambda: uuid4().hex)
    _components: Dict[type, Any] = field(default_factory=dict, compare=False)
    _alive: bool = field(default=True, compare=False)
    
    def add_component(self, component: Any) -> 'Entity':
        component_type = type(component)
        self._components[component_type] = component
        return self
    
    def remove_component(self, component_type: type) -> Optional[Any]:
        return self._components.pop(component_type, None)
    
    def get_component(self, component_type: type) -> Optional[Any]:
        return self._components.get(component_type)
    
    def has_component(self, component_type: type) -> bool:
        return component_type in self._components
    
    def has_components(self, *component_types: type) -> bool:
        return all(ct in self._components for ct in component_types)
    
    @property
    def component_types(self) -> Set[type]:
        return set(self._components.keys())
    
    def is_alive(self) -> bool:
        return self._alive
    
    def destroy(self):
        self._alive = False
    
    def __repr__(self) -> str:
        return f"Entity({self.entity_id[:8]}, alive={self._alive}, components={list(self._components.keys())})"


class EntityManager:
    def __init__(self):
        self._entities: Dict[str, Entity] = {}
        self._entities_by_component: Dict[type, Set[str]] = {}
        
    def create_entity(self) -> Entity:
        entity = Entity()
        self._entities[entity.entity_id] = entity
        return entity
    
    def create_entity_with_id(self, entity_id: str) -> Entity:
        if entity_id in self._entities:
            raise ValueError(f"Entity with ID {entity_id} already exists")
        entity = Entity(entity_id=entity_id)
        self._entities[entity_id] = entity
        return entity
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self._entities.get(entity_id)
    
    def destroy_entity(self, entity_id: str) -> bool:
        entity = self._entities.get(entity_id)
        if entity:
            entity.destroy()
            for component_type in entity.component_types:
                if component_type in self._entities_by_component:
                    self._entities_by_component[component_type].discard(entity_id)
            return True
        return False
    
    def register_component(self, entity: Entity, component_type: type):
        if component_type not in self._entities_by_component:
            self._entities_by_component[component_type] = set()
        self._entities_by_component[component_type].add(entity.entity_id)
    
    def unregister_component(self, entity: Entity, component_type: type):
        if component_type in self._entities_by_component:
            self._entities_by_component[component_type].discard(entity.entity_id)
    
    def get_entities_with_component(self, component_type: type) -> List[Entity]:
        entity_ids = self._entities_by_component.get(component_type, set())
        return [self._entities[eid] for eid in entity_ids if self._entities[eid].is_alive()]
    
    def get_entities_with_components(self, *component_types: type) -> List[Entity]:
        if not component_types:
            return []
        
        result = None
        for ct in component_types:
            entity_ids = self._entities_by_component.get(ct, set())
            if result is None:
                result = entity_ids
            else:
                result = result.intersection(entity_ids)
        
        if result is None:
            return []
        
        return [self._entities[eid] for eid in result if self._entities[eid].is_alive()]
    
    def get_all_entities(self) -> List[Entity]:
        return [e for e in self._entities.values() if e.is_alive()]
    
    def cleanup_destroyed(self) -> int:
        destroyed_ids = [eid for eid, e in self._entities.items() if not e.is_alive()]
        for eid in destroyed_ids:
            entity = self._entities[eid]
            for component_type in entity.component_types:
                if component_type in self._entities_by_component:
                    self._entities_by_component[component_type].discard(eid)
            del self._entities[eid]
        return len(destroyed_ids)
    
    def clear(self):
        self._entities.clear()
        self._entities_by_component.clear()
