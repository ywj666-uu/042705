import pygame
from settings import *
from physics import PhysicsEntity, PhysicsEngine, CollisionSide


class Enemy(PhysicsEntity):
    def __init__(self, x, y, enemy_type=GOOMBA):
        if enemy_type == GOOMBA:
            initial_width = 20
            initial_height = 20
        else:
            initial_width = 20
            initial_height = 30
            
        super().__init__(x, y, initial_width, initial_height, EntityType.ENEMY)
        
        self.type = enemy_type
        self.direction = "left"
        self.set_velocity(vx=-ENEMY_SPEED)
        
        self.is_dead = False
        self.is_stomped = False
        self.is_shell = False
        self.shell_velocity = 0
        
        self.animation_frame = 0
        self.animation_timer = 0
        self.death_timer = 0
        
        self.enemy_gravity = PLAYER_GRAVITY * ENEMY_GRAVITY_MULTIPLIER
        self.enemy_max_fall_speed = PLAYER_MAX_FALL_SPEED * ENEMY_MAX_FALL_SPEED_MULTIPLIER
        
        self.load_images()
        self.update_image()
        
    def load_images(self):
        if self.type == GOOMBA:
            self.images = {
                "walk_left": self.create_enemy_image(20, 20, BROWN),
                "walk_right": self.create_enemy_image(20, 20, BROWN),
                "dead": self.create_enemy_image(20, 10, GRAY)
            }
        elif self.type == KOOPA:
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
            if self.death_timer >= ENEMY_DEATH_DURATION:
                self.kill()
            return
            
        if self.is_shell:
            self.apply_gravity(self.enemy_gravity, self.enemy_max_fall_speed)
            self.check_collisions(level)
            self.apply_shell_movement()
            return
            
        self.apply_gravity(self.enemy_gravity, self.enemy_max_fall_speed)
        self.handle_animation()
        self.check_collisions(level)
        self.update_image()
        
    def apply_shell_movement(self):
        if self.shell_velocity != 0:
            original_velocity = self.velocity_x
            self.set_velocity(vx=self.shell_velocity)
            
    def handle_animation(self):
        self.animation_timer += 1
        if self.animation_timer >= ANIMATION_ENEMY_WALK_INTERVAL:
            self.animation_frame = (self.animation_frame + 1) % 2
            self.animation_timer = 0
            
    def check_collisions(self, level):
        x_collision = self.move_x(level.tiles)
        y_collision = self.move_y(level.tiles)
        
        if x_collision.collided:
            self.change_direction()
            
        return {
            "x_collision": x_collision,
            "y_collision": y_collision
        }
                
    def change_direction(self):
        if self.direction == "left":
            self.direction = "right"
            self.set_velocity(vx=ENEMY_SPEED)
        else:
            self.direction = "left"
            self.set_velocity(vx=-ENEMY_SPEED)
            
    def stomp(self):
        if self.type == KOOPA:
            self.is_shell = True
            self.height = 20
            self.rect.height = 20
            self.is_stomped = True
            self.set_velocity(vx=0)
        else:
            self.is_dead = True
            self.height = 10
            self.rect.height = 10
            self.set_velocity(vx=0, vy=0)
            
    def kick_shell(self, direction):
        if self.is_shell:
            if direction == "right":
                self.shell_velocity = KOOPA_SHELL_SPEED
                self.set_velocity(vx=KOOPA_SHELL_SPEED)
            else:
                self.shell_velocity = -KOOPA_SHELL_SPEED
                self.set_velocity(vx=-KOOPA_SHELL_SPEED)
            
    def collide_with_player(self, player):
        if self.is_dead:
            return False
            
        if PhysicsEngine.is_stomp_attack(player, self):
            self.stomp()
            player.stomp_bounce()
            return True
            
        if self.is_shell and self.shell_velocity == 0:
            self.kick_shell(player.direction)
            return True
            
        player.take_damage()
        return False
