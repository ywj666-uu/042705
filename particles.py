import pygame
import random
import math
from settings import *
from physics import FloatReducer


class Particle(pygame.sprite.Sprite):
    def __init__(self, x: float, y: float, particle_type: ParticleType, **kwargs):
        super().__init__()
        
        self.particle_type = particle_type
        
        self._x = float(x)
        self._y = float(y)
        
        self.velocity_x = kwargs.get('velocity_x', 0.0)
        self.velocity_y = kwargs.get('velocity_y', 0.0)
        
        self.lifetime = kwargs.get('lifetime', PARTICLE_MAX_LIFETIME)
        self.max_lifetime = self.lifetime
        
        self.size = kwargs.get('size', 4)
        self.color = kwargs.get('color', WHITE)
        
        self.gravity = kwargs.get('gravity', PARTICLE_GRAVITY)
        
        self.alpha = 255
        self.fade_rate = kwargs.get('fade_rate', 0)
        
        self.image = pygame.Surface([self.size, self.size], pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = int(self._x)
        self.rect.y = int(self._y)
        
        self._update_image()
        
    def _update_image(self):
        self.image.fill((0, 0, 0, 0))
        
        if self.particle_type == ParticleType.SPARKLE:
            pygame.draw.circle(self.image, (*self.color, self.alpha), 
                             (self.size // 2, self.size // 2), self.size // 2)
        elif self.particle_type == ParticleType.DUST:
            alpha = int(self.alpha * 0.7)
            pygame.draw.circle(self.image, (*self.color, alpha),
                             (self.size // 2, self.size // 2), self.size // 2)
        elif self.particle_type == ParticleType.DEBRIS:
            pygame.draw.rect(self.image, (*self.color, self.alpha),
                           (0, 0, self.size, self.size))
        elif self.particle_type == ParticleType.JUMP_TRAIL:
            alpha = int(self.alpha * 0.5)
            pygame.draw.circle(self.image, (*self.color, alpha),
                             (self.size // 2, self.size // 2), self.size // 2)
        else:
            pygame.draw.rect(self.image, (*self.color, self.alpha),
                           (0, 0, self.size, self.size))
            
    def update(self):
        self.lifetime -= 1
        
        if self.lifetime <= 0:
            self.kill()
            return
        
        self.velocity_y += self.gravity
        
        self._x += self.velocity_x
        self._y += self.velocity_y
        
        self._x = FloatReducer.reduce(self._x)
        self._y = FloatReducer.reduce(self._y)
        
        self.rect.x = int(self._x)
        self.rect.y = int(self._y)
        
        if self.fade_rate > 0:
            self.alpha = max(0, self.alpha - self.fade_rate)
        else:
            progress = 1.0 - (self.lifetime / self.max_lifetime)
            self.alpha = int(255 * (1.0 - progress))
            
        self._update_image()


class ParticleSystem:
    def __init__(self):
        self.particles = pygame.sprite.Group()
        self.max_particles = PARTICLE_MAX_COUNT
        
    def emit(self, x: float, y: float, particle_type: ParticleType, **kwargs) -> list:
        if len(self.particles) >= self.max_particles:
            return []
        
        emitted = []
        
        if particle_type == ParticleType.DUST:
            count = kwargs.get('count', DUST_PARTICLE_COUNT)
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                angle = random.uniform(0, math.pi)
                speed = random.uniform(DUST_PARTICLE_SPEED * 0.5, DUST_PARTICLE_SPEED)
                
                particle = Particle(
                    x=x + random.uniform(-10, 10),
                    y=y,
                    particle_type=particle_type,
                    velocity_x=math.cos(angle) * speed,
                    velocity_y=math.sin(angle) * speed * -0.5,
                    lifetime=random.randint(DUST_PARTICLE_LIFETIME // 2, DUST_PARTICLE_LIFETIME),
                    size=random.randint(3, 6),
                    color=(139, 69, 19),
                    gravity=PARTICLE_GRAVITY * 0.3,
                    fade_rate=5
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        elif particle_type == ParticleType.JUMP_TRAIL:
            count = kwargs.get('count', JUMP_PARTICLE_COUNT)
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                particle = Particle(
                    x=x + random.uniform(-5, 5),
                    y=y + random.uniform(-5, 5),
                    particle_type=particle_type,
                    velocity_x=random.uniform(-JUMP_PARTICLE_SPEED * 0.3, JUMP_PARTICLE_SPEED * 0.3),
                    velocity_y=random.uniform(JUMP_PARTICLE_SPEED * 0.2, JUMP_PARTICLE_SPEED),
                    lifetime=random.randint(JUMP_PARTICLE_LIFETIME // 2, JUMP_PARTICLE_LIFETIME),
                    size=random.randint(2, 4),
                    color=(255, 255, 200),
                    gravity=PARTICLE_GRAVITY * 0.2,
                    fade_rate=10
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        elif particle_type == ParticleType.DEBRIS:
            count = kwargs.get('count', DEBRIS_PARTICLE_COUNT)
            color = kwargs.get('color', ORANGE)
            
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                angle = random.uniform(0.2 * math.pi, 0.8 * math.pi)
                speed = random.uniform(DEBRIS_PARTICLE_SPEED * 0.5, DEBRIS_PARTICLE_SPEED)
                
                particle = Particle(
                    x=x + random.uniform(-15, 15),
                    y=y + random.uniform(-15, 15),
                    particle_type=particle_type,
                    velocity_x=math.cos(angle) * speed * random.choice([-1, 1]),
                    velocity_y=math.sin(angle) * speed * -1,
                    lifetime=random.randint(DEBRIS_PARTICLE_LIFETIME // 2, DEBRIS_PARTICLE_LIFETIME),
                    size=random.randint(4, 8),
                    color=color,
                    gravity=PARTICLE_GRAVITY,
                    fade_rate=3
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        elif particle_type == ParticleType.SPARKLE:
            count = kwargs.get('count', SPARKLE_PARTICLE_COUNT)
            color = kwargs.get('color', YELLOW)
            
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(SPARKLE_PARTICLE_SPEED * 0.3, SPARKLE_PARTICLE_SPEED)
                
                particle = Particle(
                    x=x,
                    y=y,
                    particle_type=particle_type,
                    velocity_x=math.cos(angle) * speed,
                    velocity_y=math.sin(angle) * speed,
                    lifetime=random.randint(SPARKLE_PARTICLE_LIFETIME // 2, SPARKLE_PARTICLE_LIFETIME),
                    size=random.randint(3, 6),
                    color=color,
                    gravity=PARTICLE_GRAVITY * 0.1,
                    fade_rate=8
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        elif particle_type == ParticleType.IMPACT:
            count = kwargs.get('count', 8)
            color = kwargs.get('color', RED)
            
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                angle = random.uniform(0.2 * math.pi, 0.8 * math.pi)
                speed = random.uniform(3, 7)
                
                particle = Particle(
                    x=x,
                    y=y,
                    particle_type=particle_type,
                    velocity_x=math.cos(angle) * speed * random.choice([-1, 1]),
                    velocity_y=math.sin(angle) * speed * -1,
                    lifetime=random.randint(15, 30),
                    size=random.randint(3, 5),
                    color=color,
                    gravity=PARTICLE_GRAVITY * 0.5,
                    fade_rate=10
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        elif particle_type == ParticleType.DEATH:
            count = kwargs.get('count', 15)
            color = kwargs.get('color', GRAY)
            
            for _ in range(count):
                if len(self.particles) >= self.max_particles:
                    break
                    
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(2, 6)
                
                particle = Particle(
                    x=x,
                    y=y,
                    particle_type=particle_type,
                    velocity_x=math.cos(angle) * speed,
                    velocity_y=math.sin(angle) * speed - 2,
                    lifetime=random.randint(30, 60),
                    size=random.randint(4, 8),
                    color=color,
                    gravity=PARTICLE_GRAVITY,
                    fade_rate=5
                )
                self.particles.add(particle)
                emitted.append(particle)
                
        return emitted
    
    def emit_land_dust(self, x: float, y: float):
        return self.emit(x, y, ParticleType.DUST)
    
    def emit_jump_trail(self, x: float, y: float):
        return self.emit(x, y, ParticleType.JUMP_TRAIL)
    
    def emit_brick_debris(self, x: float, y: float, color=ORANGE):
        return self.emit(x, y, ParticleType.DEBRIS, color=color)
    
    def emit_coin_sparkle(self, x: float, y: float):
        return self.emit(x, y, ParticleType.SPARKLE, color=YELLOW)
    
    def emit_powerup_sparkle(self, x: float, y: float):
        return self.emit(x, y, ParticleType.SPARKLE, color=GREEN)
    
    def emit_impact(self, x: float, y: float, color=RED):
        return self.emit(x, y, ParticleType.IMPACT, color=color)
    
    def emit_death(self, x: float, y: float):
        return self.emit(x, y, ParticleType.DEATH)
    
    def update(self):
        self.particles.update()
        
    def draw(self, screen: pygame.Surface, camera_x: float = 0, camera_y: float = 0):
        for particle in self.particles:
            screen_x = int(particle._x - camera_x)
            screen_y = int(particle._y - camera_y)
            
            if (screen_x > -50 and screen_x < SCREEN_WIDTH + 50 and
                screen_y > -50 and screen_y < SCREEN_HEIGHT + 50):
                screen.blit(particle.image, (screen_x, screen_y))
                
    def clear(self):
        self.particles.empty()
        
    def __len__(self):
        return len(self.particles)
