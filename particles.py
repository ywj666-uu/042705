import pygame
import random
import math
from typing import Optional, Dict, List
from config import (
    get_profile_registry,
    get_gameplay_settings,
    get_feature_settings,
    get_core_settings,
    ParticleType,
    ParticleProfile,
)


class Particle(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, particle_type: ParticleType, 
                 profile: Optional[ParticleProfile] = None, **kwargs):
        super().__init__()
        
        self.particle_type = particle_type
        self.profile = profile
        
        self._x = float(x)
        self._y = float(y)
        
        self.velocity_x = kwargs.get('velocity_x', 0.0)
        self.velocity_y = kwargs.get('velocity_y', 0.0)
        
        self.lifetime = kwargs.get('lifetime', 60)
        self.max_lifetime = self.lifetime
        
        self.size = kwargs.get('size', 4)
        self.color = kwargs.get('color', (255, 255, 255))
        
        self.gravity = kwargs.get('gravity', 0.3)
        
        self.alpha = 255
        self.fade_rate = kwargs.get('fade_rate', 0)
        
        self.shape_type = kwargs.get('shape_type', 'circle')
        
        self.image = pygame.Surface([max(self.size, 1), max(self.size, 1)], pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = int(self._x)
        self.rect.y = int(self._y)
        
        self._update_image()
        
    def _update_image(self):
        self.image.fill((0, 0, 0, 0))
        
        if self.shape_type == 'circle':
            pygame.draw.circle(self.image, (*self.color, self.alpha), 
                             (max(self.size // 2, 1), max(self.size // 2, 1)), max(self.size // 2, 1))
        else:
            pygame.draw.rect(self.image, (*self.color, self.alpha),
                           (0, 0, max(self.size, 1), max(self.size, 1)))
            
    def update(self):
        self.lifetime -= 1
        
        if self.lifetime <= 0:
            self.kill()
            return
        
        self.velocity_y += self.gravity
        
        self._x += self.velocity_x
        self._y += self.velocity_y
        
        self.rect.x = int(self._x)
        self.rect.y = int(self._y)
        
        if self.fade_rate > 0:
            self.alpha = max(0, self.alpha - self.fade_rate)
        else:
            progress = 1.0 - (self.lifetime / self.max_lifetime) if self.max_lifetime > 0 else 0
            self.alpha = int(255 * (1.0 - max(0, min(1, progress))))
            
        self._update_image()


class ParticleSystem:
    def __init__(self):
        self._core = get_core_settings()
        self._gameplay = get_gameplay_settings()
        self._features = get_feature_settings()
        
        self.particles = pygame.sprite.Group()
        self.max_particles = 200
        
        self._profiles_loaded = False
        self._profile_cache: Dict[str, ParticleProfile] = {}
        
        self._load_config()
        
    def _load_config(self):
        self.max_particles = self._gameplay.particle.max_count
        
    def _ensure_profiles_loaded(self):
        if not self._profiles_loaded:
            registry = get_profile_registry()
            registry.load_particle_profiles()
            self._profiles_loaded = True
            
    def _get_profile_id(self, particle_type: ParticleType) -> str:
        type_to_profile = {
            ParticleType.DUST: "dust",
            ParticleType.JUMP_TRAIL: "jump_trail",
            ParticleType.DEBRIS: "debris",
            ParticleType.SPARKLE: "sparkle",
            ParticleType.IMPACT: "impact",
            ParticleType.DEATH: "death",
        }
        return type_to_profile.get(particle_type, "dust")
    
    def _get_profile(self, particle_type: ParticleType) -> Optional[ParticleProfile]:
        self._ensure_profiles_loaded()
        
        profile_id = self._get_profile_id(particle_type)
        
        if profile_id in self._profile_cache:
            return self._profile_cache[profile_id]
            
        registry = get_profile_registry()
        profile = registry.get_particle_profile(profile_id)
        
        if profile:
            self._profile_cache[profile_id] = profile
            
        return profile
    
    def emit(self, x: float, y: float, particle_type: ParticleType, 
             override_color: Optional[tuple] = None, **kwargs) -> List[Particle]:
        if not self._features.particle_system_enabled:
            return []
            
        if len(self.particles) >= self.max_particles:
            return []
        
        profile = self._get_profile(particle_type)
        
        if profile is None:
            return []
        
        emitted = []
        count = kwargs.get('count', profile.count)
        offset_range = kwargs.get('offset_range', 10.0)
        
        spawn_x, spawn_y = profile.get_spawn_position(x, y, offset_range)
        
        for i in range(count):
            if len(self.particles) >= self.max_particles:
                break
                
            vx, vy = profile.get_velocity()
            color = override_color if override_color else profile.get_random_color()
            
            particle = Particle(
                x=spawn_x,
                y=spawn_y,
                particle_type=particle_type,
                profile=profile,
                velocity_x=vx,
                velocity_y=vy,
                lifetime=profile.get_random_lifetime(),
                size=profile.get_random_size(),
                color=color,
                gravity=profile.gravity,
                fade_rate=profile.fade_rate,
                shape_type='circle' if particle_type in [ParticleType.SPARKLE, ParticleType.DUST, ParticleType.JUMP_TRAIL] else 'rect'
            )
            self.particles.add(particle)
            emitted.append(particle)
                
        return emitted
    
    def emit_land_dust(self, x: float, y: float):
        return self.emit(x, y, ParticleType.DUST)
    
    def emit_jump_trail(self, x: float, y: float):
        return self.emit(x, y, ParticleType.JUMP_TRAIL)
    
    def emit_brick_debris(self, x: float, y: float, color=(180, 120, 60)):
        return self.emit(x, y, ParticleType.DEBRIS, override_color=color)
    
    def emit_coin_sparkle(self, x: float, y: float):
        return self.emit(x, y, ParticleType.SPARKLE, override_color=(255, 255, 0))
    
    def emit_powerup_sparkle(self, x: float, y: float):
        return self.emit(x, y, ParticleType.SPARKLE, override_color=(0, 255, 0))
    
    def emit_impact(self, x: float, y: float, color=(255, 100, 50)):
        return self.emit(x, y, ParticleType.IMPACT, override_color=color)
    
    def emit_death(self, x: float, y: float):
        return self.emit(x, y, ParticleType.DEATH)
    
    def update(self):
        self.particles.update()
        
    def draw(self, screen: pygame.Surface, camera_x: float = 0, camera_y: float = 0):
        screen_width = self._core.SCREEN_WIDTH
        screen_height = self._core.SCREEN_HEIGHT
        
        for particle in self.particles:
            screen_x = int(particle._x - camera_x)
            screen_y = int(particle._y - camera_y)
            
            if (screen_x > -50 and screen_x < screen_width + 50 and
                screen_y > -50 and screen_y < screen_height + 50):
                screen.blit(particle.image, (screen_x, screen_y))
                
    def clear(self):
        self.particles.empty()
        
    def __len__(self):
        return len(self.particles)
    
    def reload(self):
        self._load_config()
        self._profiles_loaded = False
        self._profile_cache.clear()


_particle_system_instance: Optional[ParticleSystem] = None


def get_particle_system() -> ParticleSystem:
    global _particle_system_instance
    if _particle_system_instance is None:
        _particle_system_instance = ParticleSystem()
    return _particle_system_instance
