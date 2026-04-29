import pygame
from typing import Dict, Any, Optional, List
from ecs import System, SystemPriority, Entity
from ecs.component import InputComponent
from ecs.event_bus import Event, EventType
from services.input_service import InputService


class InputSystem(System):
    def __init__(self, input_service: Optional[InputService] = None):
        super().__init__(SystemPriority.INPUT.value)
        self._input_service = input_service or InputService()
        self._keys: Any = None
        self._previous_keys: Any = None
        self._player_entity_ids: List[str] = []
        
    def on_initialize(self):
        if not self._input_service.is_initialized:
            self._input_service.initialize()
            
    def set_input_service(self, service: InputService):
        self._input_service = service
        
    def register_player_entity(self, entity: Entity):
        if entity.entity_id not in self._player_entity_ids:
            self._player_entity_ids.append(entity.entity_id)
            
    def unregister_player_entity(self, entity: Entity):
        if entity.entity_id in self._player_entity_ids:
            self._player_entity_ids.remove(entity.entity_id)
            
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
        
        self._input_service.update(delta_time)
        
        input_data = self._input_service.get_input_component_data()
        
        for entity_id in self._player_entity_ids:
            entity = self._world.get_entity(entity_id)
            if entity:
                input_comp = entity.get_component(InputComponent)
                if input_comp:
                    input_comp.left = input_data.get('left', False)
                    input_comp.right = input_data.get('right', False)
                    input_comp.up = input_data.get('up', False)
                    input_comp.down = input_data.get('down', False)
                    input_comp.jump = input_data.get('jump', False)
                    input_comp.run = input_data.get('run', False)
                    input_comp.rewind = input_data.get('rewind', False)
                    input_comp.jump_just_pressed = input_data.get('jump_just_pressed', False)
                    input_comp.jump_just_released = input_data.get('jump_just_released', False)
                    
    def is_pressed(self, action: str) -> bool:
        return self._input_service.is_pressed(action)
    
    def just_pressed(self, action: str) -> bool:
        return self._input_service.just_pressed(action)
    
    def just_released(self, action: str) -> bool:
        return self._input_service.just_released(action)
    
    def get_keys(self) -> Any:
        return self._input_service.get_keys()
