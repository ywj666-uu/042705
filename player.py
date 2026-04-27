import pygame
from settings import *
from physics import PhysicsEntity, PhysicsEngine, CollisionSide


class Player(PhysicsEntity):
    def __init__(self, x, y):
        super().__init__(x, y, 20, 20, EntityType.PLAYER)
        
        self.state = PLAYER_STATE_SMALL
        self.direction = "right"
        self.is_jumping = False
        self.is_running = False
        self.is_dead = False
        
        self.animation_frame = 0
        self.animation_timer = 0
        
        self.invincible_timer = 0
        self.is_invincible = False
        
        self.load_images()
        self.update_image()
        
    def load_images(self):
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
            self.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
            self.rect.y += self.velocity_y
            return
            
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
                
        self.handle_input(keys)
        self.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
        self.handle_animation()
        self.update_image()
        
        collision_result = self.check_collisions(level)
        return collision_result
        
    def handle_input(self, keys):
        self.velocity_x = 0
        self.is_running = False
        
        if keys[pygame.K_LEFT]:
            self.set_velocity(vx=-PLAYER_SPEED)
            self.direction = "left"
            self.is_running = True
            
        if keys[pygame.K_RIGHT]:
            self.set_velocity(vx=PLAYER_SPEED)
            self.direction = "right"
            self.is_running = True
            
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if self.on_ground and not self.is_jumping:
                self.jump()
                
    def jump(self):
        self.is_jumping = True
        self.set_velocity(vy=PLAYER_JUMP_SPEED)
        self.on_ground = False
        
    def handle_animation(self):
        if self.is_running:
            self.animation_timer += 1
            if self.animation_timer >= ANIMATION_PLAYER_WALK_INTERVAL:
                self.animation_frame += 1
                self.animation_timer = 0
                
    def check_collisions(self, level):
        x_collision = self.move_x(level.tiles)
        y_collision = self.move_y(level.tiles)
        
        if y_collision.side == CollisionSide.TOP and y_collision.tile is not None:
            tile = y_collision.tile
            if tile.type in [QUESTION_BLOCK, BRICK]:
                tile.hit()
                
        return {
            "x_collision": x_collision,
            "y_collision": y_collision
        }
        
    def power_up(self, power_type):
        if power_type == MUSHROOM and self.state == PLAYER_STATE_SMALL:
            self.state = PLAYER_STATE_BIG
            self.height = 30
            self.rect.height = 30
            self.is_invincible = True
            self.invincible_timer = PLAYER_INVINCIBLE_DURATION
        elif power_type == FIRE_FLOWER:
            if self.state == PLAYER_STATE_SMALL:
                self.state = PLAYER_STATE_BIG
                self.height = 30
                self.rect.height = 30
            self.state = PLAYER_STATE_FIRE
            self.is_invincible = True
            self.invincible_timer = PLAYER_INVINCIBLE_DURATION
            
    def take_damage(self):
        if self.is_invincible:
            return False
            
        if self.state == PLAYER_STATE_SMALL:
            self.die()
            return True
        else:
            self.state = PLAYER_STATE_SMALL
            self.height = 20
            self.rect.height = 20
            self.is_invincible = True
            self.invincible_timer = PLAYER_INVINCIBLE_DURATION
            return True
            
    def die(self):
        self.is_dead = True
        self.set_velocity(vx=0, vy=PLAYER_JUMP_SPEED)
        
    def stomp_bounce(self):
        self.is_jumping = True
        self.set_velocity(vy=PLAYER_STOMP_BOUNCE_SPEED)
