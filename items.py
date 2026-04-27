import pygame
from settings import *


class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type):
        super().__init__()
        self.type = item_type
        self.direction = "right"
        self.velocity_x = 2
        self.velocity_y = 0
        self.is_active = True
        self.is_collected = False
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.life_timer = 0
        
        self.load_images()
        self.update_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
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
            # 金币有闪烁动画
            image_key = f"walk_{self.animation_frame + 1}" if self.animation_frame > 0 else "default"
        else:
            image_key = "default"
            
        self.image = self.images.get(image_key, self.images["default"])
        
    def update(self, level):
        if self.is_collected:
            return
            
        if self.type == COIN:
            # 金币会闪烁然后消失
            self.life_timer += 1
            self.animation_timer += 1
            
            if self.animation_timer >= 10:
                self.animation_frame = (self.animation_frame + 1) % 3
                self.animation_timer = 0
                
            if self.life_timer >= 120:
                self.kill()
                
            self.update_image()
            return
            
        # 其他道具的移动逻辑
        self.apply_gravity()
        self.handle_movement()
        self.handle_animation()
        self.check_collisions(level)
        self.update_image()
        
    def apply_gravity(self):
        self.velocity_y += PLAYER_GRAVITY * 0.8
        if self.velocity_y > PLAYER_MAX_FALL_SPEED * 0.8:
            self.velocity_y = PLAYER_MAX_FALL_SPEED * 0.8
            
    def handle_movement(self):
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        
    def handle_animation(self):
        if self.type != COIN:
            self.animation_timer += 1
            if self.animation_timer >= 15:
                self.animation_frame = (self.animation_frame + 1) % 2
                self.animation_timer = 0
                
    def check_collisions(self, level):
        # 水平碰撞检测
        self.rect.x += self.velocity_x
        horizontal_collisions = pygame.sprite.spritecollide(self, level.tiles, False)
        
        for tile in horizontal_collisions:
            if self.velocity_x > 0:
                self.rect.right = tile.rect.left
                self.change_direction()
            elif self.velocity_x < 0:
                self.rect.left = tile.rect.right
                self.change_direction()
                
        # 垂直碰撞检测
        self.rect.y += self.velocity_y
        vertical_collisions = pygame.sprite.spritecollide(self, level.tiles, False)
        
        for tile in vertical_collisions:
            if self.velocity_y > 0:
                self.rect.bottom = tile.rect.top
                self.velocity_y = 0
            elif self.velocity_y < 0:
                self.rect.top = tile.rect.bottom
                self.velocity_y = 0
                
    def change_direction(self):
        if self.direction == "left":
            self.direction = "right"
            self.velocity_x = 2
        else:
            self.direction = "left"
            self.velocity_x = -2
            
    def collect(self, player):
        if self.is_collected:
            return
            
        self.is_collected = True
        
        if self.type == MUSHROOM:
            player.power_up(MUSHROOM)
        elif self.type == FIRE_FLOWER:
            player.power_up(FIRE_FLOWER)
        elif self.type == STAR:
            player.is_invincible = True
            player.invincible_timer = 600  # 10秒无敌
        elif self.type == COIN:
            # 金币收集，增加分数
            pass
            
        self.kill()
        
        return self.type
