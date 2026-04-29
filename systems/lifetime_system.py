import pygame
from typing import Dict, Any, Optional, List
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    LifetimeComponent,
)


class LifetimeSystem(System):
    def __init__(self):
        super().__init__(SystemPriority.GAMEPLAY.value + 10)
        
    def on_initialize(self):
        pass
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
            
        entities = self._world.get_entities_with_components(
            TransformComponent,
            LifetimeComponent
        )
        
        for entity in entities:
            self._process_lifetime(entity)
            
    def _process_lifetime(self, entity: Entity):
        lifetime = entity.get_component(LifetimeComponent)
        
        if not lifetime:
            return
            
        if lifetime.is_aging:
            lifetime.current_lifetime += 1
            
        if lifetime.is_expired:
            entity.destroy()
            
    def set_lifetime(self, entity: Entity, max_lifetime: int):
        lifetime = entity.get_component(LifetimeComponent)
        if lifetime:
            lifetime.max_lifetime = max_lifetime
            lifetime.current_lifetime = 0
            
    def reset_lifetime(self, entity: Entity):
        lifetime = entity.get_component(LifetimeComponent)
        if lifetime:
            lifetime.current_lifetime = 0
            
    def pause_aging(self, entity: Entity):
        lifetime = entity.get_component(LifetimeComponent)
        if lifetime:
            lifetime.is_aging = False
            
    def resume_aging(self, entity: Entity):
        lifetime = entity.get_component(LifetimeComponent)
        if lifetime:
            lifetime.is_aging = True
