import pygame
from settings import *


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.state = PLAYER_STATE_SMALL
        self.direction = "right"
        self.is_jumping = False
        self.is_running = False
        self.is_dead = False
        
        self.velocity_x = 0
        self.velocity_y = 0
        
        self.animation_frame = 0
        self.animation_timer = 0
        
        self.invincible_timer = 0
        self.is_invincible = False
        
        self.load_images()
        self.update_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.ground_tile = None
        self.on_ground = False
        
    def load_images(self):
        # 小玛丽图像
        self.small_images = {
            "idle_right": self.create_image(20, 20, RED),
            "idle_left": self.create_image(20, 20, BLUE),
            "walk_right_1": self.create_image(20, 20, ORANGE),
            "walk_right_2": self.create_image(20, 20, YELLOW),
            "walk_left_1": self.create_image(20, 20, GREEN),
            "walk_left_2": self.create_image(20, 20, BROWN),
            "jump_right": self.create_image(20, 20, RED),
            "jump_left": self.create_image(20, 20, BLUE)
        }
        
        # 大玛丽图像
        self.big_images = {
            "idle_right": self.create_image(20, 30, RED),
            "idle_left": self.create_image(20, 30, BLUE),
            "walk_right_1": self.create_image(20, 30, ORANGE),
            "walk_right_2": self.create_image(20, 30, YELLOW),
            "walk_left_1": self.create_image(20, 30, GREEN),
            "walk_left_2": self.create_image(20, 30, BROWN),
            "jump_right": self.create_image(20, 30, RED),
            "jump_left": self.create_image(20, 30, BLUE)
        }
        
        self.images = self.small_images
        
    def create_image(self, width, height, color):
        image = pygame.Surface([width, height])
        image.fill(color)
        image.set_colorkey(BLACK)
        return image
    
    def update_image(self):
        if self.is_dead:
            self.image = self.create_image(20, 20, GRAY)
            return
            
        if self.state == PLAYER_STATE_BIG:
            self.images = self.big_images
        else:
            self.images = self.small_images
            
        image_key = ""
        
        if self.is_jumping:
            image_key = "jump_right" if self.direction == "right" else "jump_left"
        elif self.is_running:
            walk_index = int(self.animation_frame) % 2 + 1
            image_key = f"walk_{self.direction}_{walk_index}"
        else:
            image_key = f"idle_{self.direction}"
            
        self.image = self.images[image_key]
        
    def update(self, keys, level):
        if self.is_dead:
            self.velocity_y += PLAYER_GRAVITY
            self.rect.y += self.velocity_y
            return
            
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
                
        self.handle_input(keys)
        self.apply_gravity()
        self.handle_animation()
        self.update_image()
        self.check_collisions(level)
        
    def handle_input(self, keys):
        self.velocity_x = 0
        self.is_running = False
        
        if keys[pygame.K_LEFT]:
            self.velocity_x = -PLAYER_SPEED
            self.direction = "left"
            self.is_running = True
            
        if keys[pygame.K_RIGHT]:
            self.velocity_x = PLAYER_SPEED
            self.direction = "right"
            self.is_running = True
            
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if self.on_ground and not self.is_jumping:
                self.jump()
                
    def jump(self):
        self.is_jumping = True
        self.velocity_y = PLAYER_JUMP_SPEED
        self.on_ground = False
        
    def apply_gravity(self):
        if not self.on_ground:
            self.velocity_y += PLAYER_GRAVITY
            if self.velocity_y > PLAYER_MAX_FALL_SPEED:
                self.velocity_y = PLAYER_MAX_FALL_SPEED
                
    def handle_animation(self):
        if self.is_running:
            self.animation_timer += 1
            if self.animation_timer >= 10:
                self.animation_frame += 1
                self.animation_timer = 0
                
    def check_collisions(self, level):
        self.on_ground = False
        self.ground_tile = None
        
        # 水平移动和碰撞
        self.rect.x += self.velocity_x
        horizontal_collisions = pygame.sprite.spritecollide(self, level.tiles, False)
        
        for tile in horizontal_collisions:
            if self.velocity_x > 0:
                self.rect.right = tile.rect.left
            elif self.velocity_x < 0:
                self.rect.left = tile.rect.right
                
        # 垂直移动和碰撞
        self.rect.y += self.velocity_y
        vertical_collisions = pygame.sprite.spritecollide(self, level.tiles, False)
        
        for tile in vertical_collisions:
            if self.velocity_y > 0:
                self.rect.bottom = tile.rect.top
                self.velocity_y = 0
                self.on_ground = True
                self.is_jumping = False
                self.ground_tile = tile
            elif self.velocity_y < 0:
                self.rect.top = tile.rect.bottom
                self.velocity_y = 0
                # 顶砖块
                if tile.type in [QUESTION_BLOCK, BRICK]:
                    tile.hit()
                    
    def power_up(self, power_type):
        if power_type == MUSHROOM and self.state == PLAYER_STATE_SMALL:
            self.state = PLAYER_STATE_BIG
            self.rect.height = 30
            self.is_invincible = True
            self.invincible_timer = 120
        elif power_type == FIRE_FLOWER:
            if self.state == PLAYER_STATE_SMALL:
                self.state = PLAYER_STATE_BIG
            self.state = PLAYER_STATE_FIRE
            self.is_invincible = True
            self.invincible_timer = 120
            
    def take_damage(self):
        if self.is_invincible:
            return
            
        if self.state == PLAYER_STATE_SMALL:
            self.die()
        else:
            self.state = PLAYER_STATE_SMALL
            self.rect.height = 20
            self.is_invincible = True
            self.invincible_timer = 120
            
    def die(self):
        self.is_dead = True
        self.velocity_y = PLAYER_JUMP_SPEED
        self.velocity_x = 0
