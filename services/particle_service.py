import pygame
from typing import Dict, Any, Optional, Tuple, List
from .interfaces import IParticleService, ServiceStatus
from particles import ParticleSystem, ParticleType


class ParticleService(IParticleService):
    def __init__(self):
        self._name = "ParticleService"
        self._initialized = False
        self._running = False
        self._last_update_time = 0.0
        
        self._particle_system: Optional[ParticleSystem] = None
        
    def get_name(self) -> str:
        return self._name
    
    def initialize(self) -> bool:
        self._particle_system = ParticleSystem()
        self._initialized = True
        self._running = True
        return True
    
    def update(self, delta_time: float = 1.0):
        if not self._initialized:
            self.initialize()
        
        if self._particle_system:
            self._particle_system.update()
        
        self._last_update_time = pygame.time.get_ticks() / 1000.0
    
    def shutdown(self) -> bool:
        if self._particle_system:
            self._particle_system.clear()
        self._running = False
        self._initialized = False
        return True
    
    def get_status(self) -> ServiceStatus:
        particle_count = len(self._particle_system.particles) if self._particle_system else 0
        return ServiceStatus(
            name=self._name,
            initialized=self._initialized,
            running=self._running,
            last_update_time=self._last_update_time,
            metadata={'particle_count': particle_count}
        )
    
    def emit_jump_trail(self, x: float, y: float):
        if self._particle_system:
            self._particle_system.emit_jump_trail(int(x), int(y))
    
    def emit_land_dust(self, x: float, y: float):
        if self._particle_system:
            self._particle_system.emit_land_dust(int(x), int(y))
    
    def emit_impact(self, x: float, y: float, color: Tuple[int, int, int]):
        if self._particle_system:
            self._particle_system.emit_impact(int(x), int(y), color=color)
    
    def emit_brick_debris(self, x: float, y: float, color: Tuple[int, int, int]):
        if self._particle_system:
            self._particle_system.emit_brick_debris(int(x), int(y), color=color)
    
    def emit_coin_sparkle(self, x: float, y: float):
        if self._particle_system:
            self._particle_system.emit_coin_sparkle(int(x), int(y))
    
    def emit_powerup_sparkle(self, x: float, y: float):
        if self._particle_system:
            self._particle_system.emit_powerup_sparkle(int(x), int(y))
    
    def emit_death(self, x: float, y: float):
        if self._particle_system:
            self._particle_system.emit_death(int(x), int(y))
    
    def emit(self, particle_type: str, x: float, y: float, **kwargs):
        if not self._particle_system:
            return
        
        type_map = {
            'jump_trail': ParticleType.JUMP_TRAIL,
            'land_dust': ParticleType.LAND_DUST,
            'impact': ParticleType.IMPACT,
            'brick_debris': ParticleType.BRICK_DEBRIS,
            'coin_sparkle': ParticleType.COIN_SPARKLE,
            'powerup_sparkle': ParticleType.POWERUP_SPARKLE,
            'death': ParticleType.DEATH,
        }
        
        pt = type_map.get(particle_type.lower())
        if pt:
            self._particle_system.emit(pt, int(x), int(y), **kwargs)
    
    def render_all(self, surface: Any, camera_offset: Tuple[int, int] = (0, 0)):
        if self._particle_system:
            self._particle_system.draw(surface, camera_offset[0], camera_offset[1])
    
    def clear(self):
        if self._particle_system:
            self._particle_system.clear()
