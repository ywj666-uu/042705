import pygame
from typing import Dict, Any, Optional, Tuple
from .interfaces import ISoundService, ServiceStatus
from sound_synthesizer import get_synthesizer, SoundType


class SoundService(ISoundService):
    def __init__(self, use_synthesizer: bool = True):
        self._name = "SoundService"
        self._initialized = False
        self._running = False
        self._last_update_time = 0.0
        
        self._use_synthesizer = use_synthesizer
        self._synthesizer = None
        self._sound_cache: Dict[str, Any] = {}
        
        self._volume = 0.5
        
    def get_name(self) -> str:
        return self._name
    
    def initialize(self) -> bool:
        if self._use_synthesizer:
            self._synthesizer = get_synthesizer()
        self._initialized = True
        self._running = True
        return True
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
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
            last_update_time=self._last_update_time,
            metadata={'use_synthesizer': self._use_synthesizer}
        )
    
    def play_sound(self, sound_type: str, **kwargs):
        if not self._initialized:
            self.initialize()
        
        if self._synthesizer:
            sound_map = {
                'jump': SoundType.JUMP,
                'land': SoundType.LAND,
                'stomp': SoundType.STOMP,
                'coin': SoundType.COIN,
                'powerup': SoundType.POWERUP,
                'bounce': SoundType.BOUNCE,
                'break': SoundType.BREAK,
                'hit': SoundType.HIT,
                'death': SoundType.DEATH,
                'rewind': SoundType.REWIND,
            }
            
            st = sound_map.get(sound_type.lower())
            if st:
                self._synthesizer.play_sound(st, **kwargs)
    
    def play_jump(self):
        if self._synthesizer:
            self._synthesizer.play_jump()
    
    def play_land(self):
        if self._synthesizer:
            self._synthesizer.play_land()
    
    def play_stomp(self):
        if self._synthesizer:
            self._synthesizer.play_stomp()
    
    def play_coin(self):
        if self._synthesizer:
            self._synthesizer.play_coin()
    
    def play_powerup(self):
        if self._synthesizer:
            self._synthesizer.play_powerup()
    
    def play_bounce(self):
        if self._synthesizer:
            self._synthesizer.play_bounce()
    
    def play_break(self):
        if self._synthesizer:
            self._synthesizer.play_break()
    
    def play_hit(self):
        if self._synthesizer:
            self._synthesizer.play_hit()
    
    def play_death(self):
        if self._synthesizer:
            self._synthesizer.play_death()
    
    def play_rewind(self):
        if self._synthesizer:
            self._synthesizer.play_rewind()
    
    def set_volume(self, volume: float):
        self._volume = max(0.0, min(1.0, volume))
        if self._synthesizer:
            pass
    
    def get_volume(self) -> float:
        return self._volume
