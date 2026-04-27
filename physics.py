import pygame
from settings import *
from abc import ABC, abstractmethod


class PhysicsEntity(pygame.sprite.Sprite, ABC):
    def __init__(self, x, y, width, height, entity_type):
        super().__init__()
        self.entity_type = entity_type
        
        self.velocity_x = 0
        self.velocity_y = 0
        
        self.width = width
        self.height = height
        
        self.on_ground = False
        self.ground_tile = None
        
        self.image = None
        self.rect = pygame.Rect(x, y, width, height)
        
    @abstractmethod
    def load_images(self):
        pass
    
    @abstractmethod
    def update_image(self):
        pass
    
    def apply_gravity(self, gravity, max_fall_speed):
        if not self.on_ground:
            self.velocity_y += gravity
            if self.velocity_y > max_fall_speed:
                self.velocity_y = max_fall_speed
                
    def set_velocity(self, vx=None, vy=None):
        if vx is not None:
            self.velocity_x = vx
        if vy is not None:
            self.velocity_y = vy
            
    def add_velocity(self, vx=0, vy=0):
        self.velocity_x += vx
        self.velocity_y += vy
        
    def move_x(self, tiles):
        self.on_ground = False
        self.ground_tile = None
        
        self.rect.x += self.velocity_x
        
        collision_info = {
            "collided": False,
            "side": CollisionSide.NONE,
            "tile": None
        }
        
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                collision_info["collided"] = True
                collision_info["tile"] = tile
                
                if self.velocity_x > 0:
                    collision_info["side"] = CollisionSide.RIGHT
                    self.rect.right = tile.rect.left
                    self.velocity_x = 0
                elif self.velocity_x < 0:
                    collision_info["side"] = CollisionSide.LEFT
                    self.rect.left = tile.rect.right
                    self.velocity_x = 0
                    
        return collision_info
    
    def move_y(self, tiles):
        self.rect.y += self.velocity_y
        
        collision_info = {
            "collided": False,
            "side": CollisionSide.NONE,
            "tile": None
        }
        
        for tile in tiles:
            if self.rect.colliderect(tile.rect):
                collision_info["collided"] = True
                collision_info["tile"] = tile
                
                if self.velocity_y > 0:
                    collision_info["side"] = CollisionSide.BOTTOM
                    self.rect.bottom = tile.rect.top
                    self.velocity_y = 0
                    self.on_ground = True
                    self.ground_tile = tile
                elif self.velocity_y < 0:
                    collision_info["side"] = CollisionSide.TOP
                    self.rect.top = tile.rect.bottom
                    self.velocity_y = 0
                    
        return collision_info
    
    def check_collision_with(self, other_entity):
        return self.rect.colliderect(other_entity.rect)
    
    def get_collision_side(self, other_rect):
        if not self.rect.colliderect(other_rect):
            return CollisionSide.NONE
        
        overlap_left = self.rect.right - other_rect.left
        overlap_right = other_rect.right - self.rect.left
        overlap_top = self.rect.bottom - other_rect.top
        overlap_bottom = other_rect.bottom - self.rect.top
        
        min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
        
        if min_overlap == overlap_top:
            return CollisionSide.TOP
        elif min_overlap == overlap_bottom:
            return CollisionSide.BOTTOM
        elif min_overlap == overlap_left:
            return CollisionSide.LEFT
        else:
            return CollisionSide.RIGHT
        
    def resolve_collision(self, other_rect, collision_side):
        if collision_side == CollisionSide.LEFT:
            self.rect.right = other_rect.left
            self.velocity_x = 0
        elif collision_side == CollisionSide.RIGHT:
            self.rect.left = other_rect.right
            self.velocity_x = 0
        elif collision_side == CollisionSide.TOP:
            self.rect.bottom = other_rect.top
            self.velocity_y = 0
            self.on_ground = True
        elif collision_side == CollisionSide.BOTTOM:
            self.rect.top = other_rect.bottom
            self.velocity_y = 0
            

class PhysicsEngine:
    @staticmethod
    def update_entity(entity, level, gravity, max_fall_speed):
        entity.apply_gravity(gravity, max_fall_speed)
        
        x_collision = entity.move_x(level.tiles)
        y_collision = entity.move_y(level.tiles)
        
        return {
            "x_collision": x_collision,
            "y_collision": y_collision
        }
        
    @staticmethod
    def check_entity_collision(entity1, entity2):
        if entity1.check_collision_with(entity2):
            return entity1.get_collision_side(entity2.rect)
        return CollisionSide.NONE
    
    @staticmethod
    def check_group_collision(entity, group):
        collisions = []
        for other in group:
            if entity.check_collision_with(other):
                side = entity.get_collision_side(other.rect)
                collisions.append({
                    "entity": other,
                    "side": side
                })
        return collisions
    
    @staticmethod
    def is_stomp_attack(attacker, victim):
        if attacker.velocity_y <= 0:
            return False
            
        collision_side = attacker.get_collision_side(victim.rect)
        if collision_side != CollisionSide.TOP:
            return False
            
        vertical_offset = attacker.rect.bottom - victim.rect.top
        return vertical_offset <= COLLISION_STOMP_THRESHOLD
    
    @staticmethod
    def get_screen_relative_position(rect, camera_x, camera_y):
        return {
            "x": rect.x - camera_x,
            "y": rect.y - camera_y
        }
        
    @staticmethod
    def is_on_screen(rect, camera_x, camera_y):
        screen_rect = pygame.Rect(camera_x, camera_y, SCREEN_WIDTH, SCREEN_HEIGHT)
        expanded_screen = screen_rect.inflate(SCREEN_BOUNDS_MARGIN * 2, SCREEN_BOUNDS_MARGIN * 2)
        return rect.colliderect(expanded_screen)
