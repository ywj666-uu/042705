import pygame
from settings import *
from physics import PhysicsEntity, PhysicsEngine, CollisionSide


class Item(PhysicsEntity):
    def __init__(self, x, y, item_type):
        if item_type == COIN:
            initial_width = 15
            initial_height = 15
        else:
            initial_width = 20
            initial_height = 20
            
        super().__init__(x, y, initial_width, initial_height, EntityType.ITEM)
        
        self.type = item_type
        self.direction = "right"
        self.set_velocity(vx=ITEM_SPEED)
        
        self.is_active = True
        self.is_collected = False
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.life_timer = 0
        
        self.item_gravity = PLAYER_GRAVITY * ITEM_GRAVITY_MULTIPLIER
        self.item_max_fall_speed = PLAYER_MAX_FALL_SPEED * ITEM_MAX_FALL_SPEED_MULTIPLIER
        
        self.load_images()
        self.update_image()
        
    def load_images(self):
        if self.type == MUSHROOM:
            self.images = {
                "default": self.create_item_image(20, 20, RED),
                "walk_1": self.create_item_image(20, 20, ORANGE),
                "walk_2": self.create_item_image(20, 20, YELLOW)
            }
        elif self.type == FIRE_FLOWER:
            self.images = {
                "default": self.create_item_image(20, 20, (255, 100, 0)),
                "walk_1": self.create_item_image(20, 20, (255, 150, 0)),
                "walk_2": self.create_item_image(20, 20, (255, 200, 0))
            }
        elif self.type == COIN:
            self.images = {
                "default": self.create_item_image(15, 15, YELLOW),
                "walk_1": self.create_item_image(15, 15, ORANGE),
                "walk_2": self.create_item_image(15, 15, BROWN)
            }
        elif self.type == STAR:
            self.images = {
                "default": self.create_item_image(20, 20, YELLOW),
                "walk_1": self.create_item_image(20, 20, (255, 255, 150)),
                "walk_2": self.create_item_image(20, 20, (255, 255, 200))
            }
        else:
            self.images = {
                "default": self.create_item_image(20, 20, WHITE),
                "walk_1": self.create_item_image(20, 20, GRAY),
                "walk_2": self.create_item_image(20, 20, BLACK)
            }
            
    def create_item_image(self, width, height, color):
        image = pygame.Surface([width, height])
        image.fill(color)
        image.set_colorkey(BLACK)
        return image
    
    def update_image(self):
        if self.type == COIN:
            image_key = f"walk_{self.animation_frame + 1}" if self.animation_frame > 0 else "default"
        else:
            image_key = "default"
            
        self.image = self.images.get(image_key, self.images["default"])
        
    def update(self, level):
        if self.is_collected:
            return
            
        if self.type == COIN:
            self.life_timer += 1
            self.animation_timer += 1
            
            if self.animation_timer >= ANIMATION_COIN_INTERVAL:
                self.animation_frame = (self.animation_frame + 1) % 3
                self.animation_timer = 0
                
            if self.life_timer >= COIN_LIFETIME:
                self.kill()
                
            self.update_image()
            return
            
        self.apply_gravity(self.item_gravity, self.item_max_fall_speed)
        self.handle_animation()
        self.check_collisions(level)
        self.update_image()
        
    def handle_animation(self):
        if self.type != COIN:
            self.animation_timer += 1
            if self.animation_timer >= ANIMATION_ITEM_WALK_INTERVAL:
                self.animation_frame = (self.animation_frame + 1) % 2
                self.animation_timer = 0
                
    def check_collisions(self, level):
        x_collision = self.move_x(level.tiles)
        y_collision = self.move_y(level.tiles)
        
        if x_collision["collided"]:
            self.change_direction()
            
        return {
            "x_collision": x_collision,
            "y_collision": y_collision
        }
                
    def change_direction(self):
        if self.direction == "left":
            self.direction = "right"
            self.set_velocity(vx=ITEM_SPEED)
        else:
            self.direction = "left"
            self.set_velocity(vx=-ITEM_SPEED)
            
    def collect(self, player):
        if self.is_collected:
            return None
            
        self.is_collected = True
        
        if self.type == MUSHROOM:
            player.power_up(MUSHROOM)
        elif self.type == FIRE_FLOWER:
            player.power_up(FIRE_FLOWER)
        elif self.type == STAR:
            player.is_invincible = True
            player.invincible_timer = STAR_INVINCIBLE_DURATION
        elif self.type == COIN:
            pass
            
        self.kill()
        
        return self.type
