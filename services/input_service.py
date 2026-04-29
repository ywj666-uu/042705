import pygame
from typing import Dict, Any, Optional, Tuple
from .interfaces import IInputService, ServiceStatus
from settings import *


class InputService(IInputService):
    def __init__(self):
        self._name = "InputService"
        self._initialized = False
        self._running = False
        self._last_update_time = 0.0
        
        self._keys: Any = None
        self._keys_previous: Any = None
        
        self._action_map: Dict[str, int] = {
            'left': pygame.K_LEFT,
            'right': pygame.K_RIGHT,
            'up': pygame.K_UP,
            'down': pygame.K_DOWN,
            'jump': pygame.K_SPACE,
            'run': pygame.K_LSHIFT,
            'rewind': pygame.K_r,
        }
        
        self._action_states: Dict[str, bool] = {}
        self._action_just_pressed: Dict[str, bool] = {}
        self._action_just_released: Dict[str, bool] = {}
        
        for action in self._action_map:
            self._action_states[action] = False
            self._action_just_pressed[action] = False
            self._action_just_released[action] = False
    
    def get_name(self) -> str:
        return self._name
    
    def initialize(self) -> bool:
        self._keys = pygame.key.get_pressed()
        self._keys_previous = self._keys
        self._initialized = True
        self._running = True
        return True
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
        self._keys_previous = self._keys
        self._keys = pygame.key.get_pressed()
        
        for action, key in self._action_map.items():
            current = self._keys[key]
            previous = self._keys_previous[key]
            
            self._action_just_pressed[action] = current and not previous
            self._action_just_released[action] = not current and previous
            self._action_states[action] = current
        
        self._last_update_time = pygame.time.get_ticks() / 1000.0
    
    def shutdown(self) -> bool:
        self._running = False
        self._initialized = False
        return True
    
    def get_status(self) -> ServiceStatus:
        return ServiceStatus(
            name=self._name,
            initialized=self._initialized,
            running=self._running,
            last_update_time=self._last_update_time
        )
    
    def is_pressed(self, action: str) -> bool:
        return self._action_states.get(action, False)
    
    def just_pressed(self, action: str) -> bool:
        return self._action_just_pressed.get(action, False)
    
    def just_released(self, action: str) -> bool:
        return self._action_just_released.get(action, False)
    
    def get_keys(self) -> Any:
        return self._keys
    
    def get_input_component_data(self) -> Dict[str, bool]:
        return {
            'left': self._action_states['left'],
            'right': self._action_states['right'],
            'up': self._action_states['up'],
            'down': self._action_states['down'],
            'jump': self._action_states['jump'],
            'run': self._action_states['run'],
            'rewind': self._action_states['rewind'],
            'jump_just_pressed': self._action_just_pressed['jump'],
            'jump_just_released': self._action_just_released['jump'],
        }
    
    def register_action(self, action: str, key: int):
        self._action_map[action] = key
        if action not in self._action_states:
            self._action_states[action] = False
            self._action_just_pressed[action] = False
            self._action_just_released[action] = False
