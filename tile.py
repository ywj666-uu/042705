import pygame
from settings import *
from typing import Optional, Tuple, Any, Callable


class DynamicTileEffect:
    def __init__(self):
        self.bounce_multiplier = 1.0
        self.friction = 1.0
        self.is_destructible = False
        self.is_slippery = False
        self.special_interaction = None


class Tile(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, width: int, height: int, 
                 tile_type: str, content: Optional[str] = None):
        super().__init__()
        self.type = tile_type
        self.content = content
        self.is_hit = False
        self.is_empty = False
        
        self.width = width
        self.height = height
        
        self.dynamic_effect = DynamicTileEffect()
        self.hp = DESTRUCTIBLE_HP if tile_type == DESTRUCTIBLE_BRICK else 1
        self.bounce_multiplier = 1.0
        self.friction = 1.0
        
        self._init_dynamic_properties()
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.wobble_offset = 0
        self.wobble_direction = 1
        
        self.load_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
    def _init_dynamic_properties(self):
        if self.type == BOUNCY_BLOCK:
            self.dynamic_effect.bounce_multiplier = BOUNCY_MULTIPLIER
            self.bounce_multiplier = BOUNCY_MULTIPLIER
        elif self.type == ICE_BLOCK:
            self.dynamic_effect.friction = ICE_FRICTION
            self.dynamic_effect.is_slippery = True
            self.friction = ICE_FRICTION
        elif self.type == SPRING_BLOCK:
            self.dynamic_effect.bounce_multiplier = SPRING_BOUNCE_MULTIPLIER
            self.dynamic_effect.special_interaction = "spring"
            self.bounce_multiplier = SPRING_BOUNCE_MULTIPLIER
        elif self.type == DESTRUCTIBLE_BRICK:
            self.dynamic_effect.is_destructible = True
            
    def load_image(self):
        if self.type == GROUND:
            self.image = self.create_tile_image(BROWN, GREEN)
        elif self.type == BRICK:
            self.image = self.create_tile_image(ORANGE, BROWN)
        elif self.type == QUESTION_BLOCK:
            self.image = self.create_tile_image(YELLOW, ORANGE)
        elif self.type == PIPE:
            self.image = self.create_pipe_image()
        elif self.type == BOUNCY_BLOCK:
            self.image = self.create_bouncy_image()
        elif self.type == ICE_BLOCK:
            self.image = self.create_ice_image()
        elif self.type == SPRING_BLOCK:
            self.image = self.create_spring_image()
        elif self.type == DESTRUCTIBLE_BRICK:
            self.image = self.create_destructible_image()
        else:
            self.image = pygame.Surface([self.width, self.height])
            self.image.fill(WHITE)
            
    def create_tile_image(self, primary_color: Tuple[int, int, int], 
                          secondary_color: Tuple[int, int, int]) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height])
        image.fill(primary_color)
        
        pygame.draw.rect(image, secondary_color, (0, 0, self.width, 5))
        pygame.draw.rect(image, secondary_color, (0, self.height - 5, self.width, 5))
        
        return image
    
    def create_pipe_image(self) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height])
        image.fill(GREEN)
        
        pygame.draw.rect(image, (0, 200, 0), (0, 0, self.width, 20))
        
        pygame.draw.rect(image, (0, 150, 0), (10, 20, 5, self.height - 20))
        pygame.draw.rect(image, (0, 150, 0), (self.width - 15, 20, 5, self.height - 20))
        
        return image
    
    def create_bouncy_image(self) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height], pygame.SRCALPHA)
        
        pygame.draw.rect(image, (255, 100, 150), (2, 2, self.width - 4, self.height - 4))
        pygame.draw.rect(image, (255, 150, 180), (4, 4, self.width - 8, 10))
        
        pygame.draw.line(image, (255, 50, 100), 
                        (self.width // 4, self.height // 2),
                        (self.width // 4 + 10, self.height // 2), 2)
        pygame.draw.line(image, (255, 50, 100),
                        (self.width * 3 // 4 - 10, self.height // 2),
                        (self.width * 3 // 4, self.height // 2), 2)
        
        return image
    
    def create_ice_image(self) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height], pygame.SRCALPHA)
        
        ice_color = (180, 220, 255)
        highlight_color = (220, 240, 255)
        
        image.fill(ice_color)
        
        pygame.draw.rect(image, highlight_color, (0, 0, self.width, 8))
        pygame.draw.line(image, highlight_color, 
                        (0, self.height // 2), (self.width, self.height // 2), 2)
        
        pygame.draw.line(image, highlight_color,
                        (self.width // 4, 0), (self.width // 2, self.height // 3), 2)
        pygame.draw.line(image, highlight_color,
                        (self.width // 2, 0), (self.width, self.height // 2), 2)
        
        return image
    
    def create_spring_image(self) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height], pygame.SRCALPHA)
        
        base_color = (200, 100, 50)
        spring_color = (255, 150, 50)
        
        pygame.draw.rect(image, base_color, (0, self.height - 10, self.width, 10))
        
        num_coils = 4
        coil_height = (self.height - 15) // num_coils
        
        for i in range(num_coils):
            y = 5 + i * coil_height
            pygame.draw.arc(image, spring_color,
                           (5, y, self.width - 10, coil_height),
                           0, 3.14, 3)
            
        pygame.draw.rect(image, spring_color, (5, 0, self.width - 10, 8))
        
        return image
    
    def create_destructible_image(self) -> pygame.Surface:
        image = pygame.Surface([self.width, self.height])
        
        base_color = (180, 120, 60)
        crack_color = (100, 60, 30)
        
        image.fill(base_color)
        
        if self.hp <= DESTRUCTIBLE_HP - 1:
            pygame.draw.line(image, crack_color,
                            (self.width // 3, 0), (self.width // 2, self.height // 2), 2)
            pygame.draw.line(image, crack_color,
                            (self.width // 2, self.height // 2), (self.width * 2 // 3, self.height), 2)
            
        if self.hp <= 1:
            pygame.draw.line(image, crack_color,
                            (0, self.height // 3), (self.width, self.height // 3), 2)
            pygame.draw.line(image, crack_color,
                            (0, self.height * 2 // 3), (self.width, self.height * 2 // 3), 2)
            
        pygame.draw.rect(image, (200, 150, 80), (0, 0, self.width, 4))
        pygame.draw.rect(image, (150, 100, 50), (0, self.height - 4, self.width, 4))
        
        return image
    
    def hit(self) -> Optional[str]:
        if self.is_hit:
            return None
            
        self.is_hit = True
        
        if self.type == QUESTION_BLOCK and not self.is_empty:
            self.is_empty = True
            return self.content
            
        elif self.type == DESTRUCTIBLE_BRICK:
            self.hp -= 1
            self.load_image()
            return "damage"
            
        elif self.type == BRICK:
            pass
            
        return None
    
    def is_destroyed(self) -> bool:
        if self.type == DESTRUCTIBLE_BRICK:
            return self.hp <= 0
        return False
    
    def get_bounce_velocity(self, current_velocity: float) -> float:
        if self.bounce_multiplier > 1.0:
            if current_velocity >= 0:
                return -abs(current_velocity) * self.bounce_multiplier
            else:
                return current_velocity * self.bounce_multiplier
        return current_velocity
    
    def apply_friction(self, velocity_x: float, delta_time: float = 1.0) -> float:
        if self.friction < 1.0:
            return velocity_x
        else:
            if velocity_x > 0:
                return max(0, velocity_x - PLAYER_DECELERATION)
            elif velocity_x < 0:
                return min(0, velocity_x + PLAYER_DECELERATION)
        return velocity_x
    
    def update(self):
        if self.type == QUESTION_BLOCK and not self.is_empty:
            self.animation_timer += 1
            if self.animation_timer >= 20:
                self.animation_frame = (self.animation_frame + 1) % 2
                self.animation_timer = 0
                
                if self.animation_frame == 0:
                    self.image = self.create_tile_image(YELLOW, ORANGE)
                else:
                    self.image = self.create_tile_image(ORANGE, YELLOW)
                    
        elif self.is_empty:
            self.image = self.create_tile_image(GRAY, BLACK)
            
        if self.type in [BOUNCY_BLOCK, SPRING_BLOCK]:
            self.animation_timer += 1
            if self.animation_timer % 5 == 0:
                self.wobble_offset += self.wobble_direction
                if abs(self.wobble_offset) > 3:
                    self.wobble_direction *= -1
                    
        if self.type == BOUNCY_BLOCK and self.wobble_offset != 0:
            pass
