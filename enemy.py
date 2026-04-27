import pygame
from settings import *


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type=GOOMBA):
        super().__init__()
        self.type = enemy_type
        self.direction = "left"
        self.velocity_x = -ENEMY_SPEED
        self.velocity_y = 0
        self.is_dead = False
        self.is_stomped = False
        self.is_shell = False
        self.shell_velocity = 0
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.death_timer = 0
        
        self.load_images()
        self.update_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.width = self.rect.width
        self.height = self.rect.height
        
    def load_images(self):
        if self.type == GOOMBA:
            # Goomba 图像
            self.images = {
                "walk_left": self.create_enemy_image(20, 20, BROWN),
                "walk_right": self.create_enemy_image(20, 20, BROWN),
                "dead": self.create_enemy_image(20, 10, GRAY)
            }
        elif self.type == KOOPA:
            # Koopa 图像
            self.images = {
                "walk_left": self.create_enemy_image(20, 30, GREEN),
                "walk_right": self.create_enemy_image(20, 30, GREEN),
                "shell": self.create_enemy_image(20, 20, YELLOW),
                "dead": self.create_enemy_image(20, 20, GRAY)
            }
        else:
            self.images = {
                "walk_left": self.create_enemy_image(20, 20, RED),
                "walk_right": self.create_enemy_image(20, 20, RED),
                "dead": self.create_enemy_image(20, 20, GRAY)
            }
            
    def create_enemy_image(self, width, height, color):
        image = pygame.Surface([width, height])
        image.fill(color)
        image.set_colorkey(BLACK)
        return image
    
    def update_image(self):
        if self.is_dead and not self.is_shell:
            self.image = self.images["dead"]
            return
            
        if self.is_shell:
            self.image = self.images["shell"]
            return
            
        image_key = f"walk_{self.direction}"
        self.image = self.images[image_key]
        
    def update(self, level):
        if self.is_dead and not self.is_shell:
            self.death_timer += 1
            if self.death_timer >= 60:
                self.kill()
            return
            
        if self.is_shell:
            self.apply_gravity()
            self.check_collisions(level)
            self.rect.x += self.shell_velocity
            self.check_collisions(level)
            return
            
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
            self.velocity_x = ENEMY_SPEED
        else:
            self.direction = "left"
            self.velocity_x = -ENEMY_SPEED
            
    def stomp(self):
        if self.type == KOOPA:
            self.is_shell = True
            self.rect.height = 20
            self.is_stomped = True
        else:
            self.is_dead = True
            self.rect.height = 10
            self.velocity_x = 0
            self.velocity_y = 0
            
    def kick_shell(self, direction):
        if self.is_shell:
            self.shell_velocity = 8 if direction == "right" else -8
            
    def collide_with_player(self, player):
        if self.is_dead:
            return False
            
        # 检测玩家是否从上方踩踏敌人
        if player.velocity_y > 0 and player.rect.bottom <= self.rect.top + 10:
            self.stomp()
            player.jump()  # 玩家踩踏后小跳一下
            return True  # 表示成功踩踏
            
        # 否则玩家受到伤害
        player.take_damage()
        return False
