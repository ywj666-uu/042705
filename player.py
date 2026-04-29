import pygame
from settings import *
from physics import PhysicsEntity, PhysicsEngine, CollisionSide, FloatReducer
from typing import Optional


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
        
        self._target_velocity_x = 0.0
        self._current_friction = 1.0
        self._is_skidding = False
        self._skid_frame = 0
        
        self._previous_grounded = False
        self._just_landed = False
        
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
            "jump_left": self.create_image(20, 20, BLUE),
            "skid_right": self.create_image(20, 20, (255, 100, 100)),
            "skid_left": self.create_image(20, 20, (100, 100, 255))
        }
        
        self.big_images = {
            "idle_right": self.create_image(20, 30, RED),
            "idle_left": self.create_image(20, 30, BLUE),
            "walk_right_1": self.create_image(20, 30, ORANGE),
            "walk_right_2": self.create_image(20, 30, YELLOW),
            "walk_left_1": self.create_image(20, 30, GREEN),
            "walk_left_2": self.create_image(20, 30, BROWN),
            "jump_right": self.create_image(20, 30, RED),
            "jump_left": self.create_image(20, 30, BLUE),
            "skid_right": self.create_image(20, 30, (255, 100, 100)),
            "skid_left": self.create_image(20, 30, (100, 100, 255))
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
        
        if self._is_skidding:
            image_key = f"skid_{self.direction}"
        elif self.is_jumping:
            image_key = "jump_right" if self.direction == "right" else "jump_left"
        elif self.is_running:
            walk_index = int(self.animation_frame) % 2 + 1
            image_key = f"walk_{self.direction}_{walk_index}"
        else:
            image_key = f"idle_{self.direction}"
            
        if image_key in self.images:
            self.image = self.images[image_key]
        else:
            self.image = self.images[f"idle_{self.direction}"]
        
    def update(self, keys, level):
        if self.is_dead:
            self.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
            self._apply_displacement_y()
            return
            
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
                
        self._previous_grounded = self.on_ground
        
        self.handle_input(keys)
        self.apply_inertia()
        self.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
        self.handle_animation()
        self.update_image()
        
        collision_result = self.check_collisions(level)
        self._check_landing()
        
        return collision_result
        
    def handle_input(self, keys):
        self._target_velocity_x = 0.0
        input_left = keys[pygame.K_LEFT]
        input_right = keys[pygame.K_RIGHT]
        
        if input_left:
            self._target_velocity_x = -PLAYER_SPEED
            if not input_right:
                self.direction = "left"
                
        if input_right:
            self._target_velocity_x = PLAYER_SPEED
            if not input_left:
                self.direction = "right"
                
        if input_left or input_right:
            self.is_running = True
        else:
            self.is_running = False
            
        if keys[pygame.K_SPACE] or keys[pygame.K_UP]:
            if self.on_ground and not self.is_jumping:
                self.jump()
                
    def apply_inertia(self):
        if not INERTIA_ENABLED:
            self.velocity_x = self._target_velocity_x
            self._is_skidding = False
            return
            
        if self._target_velocity_x == 0 and abs(self.velocity_x) > COLLISION_PRECISION:
            if self.velocity_x > 0:
                self.velocity_x = max(0, self.velocity_x - PLAYER_DECELERATION)
            else:
                self.velocity_x = min(0, self.velocity_x + PLAYER_DECELERATION)
            return
            
        if self._target_velocity_x != 0:
            if (self.velocity_x > 0 and self._target_velocity_x < 0) or \
               (self.velocity_x < 0 and self._target_velocity_x > 0):
                if abs(self.velocity_x) > PLAYER_SKID_THRESHOLD * PLAYER_SPEED:
                    self._is_skidding = True
                    if self.velocity_x > 0:
                        self.velocity_x = max(0, self.velocity_x - PLAYER_DECELERATION * 2)
                    else:
                        self.velocity_x = min(0, self.velocity_x + PLAYER_DECELERATION * 2)
                    return
                    
            self._is_skidding = False
            
            if self.on_ground:
                acceleration = PLAYER_ACCELERATION
            else:
                acceleration = PLAYER_ACCELERATION * PLAYER_AIR_CONTROL
                
            if self.velocity_x < self._target_velocity_x:
                self.velocity_x = min(self._target_velocity_x, self.velocity_x + acceleration)
            elif self.velocity_x > self._target_velocity_x:
                self.velocity_x = max(self._target_velocity_x, self.velocity_x - acceleration)
                
        self._apply_surface_friction()
        
    def _apply_surface_friction(self):
        if not self.on_ground:
            return
            
        if abs(self.velocity_x) < 0.1:
            self._is_skidding = False
            return
            
        if self._current_friction < 1.0:
            self._is_skidding = False
            
    def _check_landing(self):
        if self.on_ground and not self._previous_grounded:
            self._just_landed = True
            self.is_jumping = False
        else:
            self._just_landed = False
            
    def just_landed(self) -> bool:
        return self._just_landed
        
    def is_skidding(self) -> bool:
        return self._is_skidding
        
    def jump(self):
        self.is_jumping = True
        self.set_velocity(vy=PLAYER_JUMP_SPEED)
        self.on_ground = False
        
    def bounce(self, bounce_multiplier: float = BOUNCY_MULTIPLIER):
        if self.velocity_y > 0:
            new_velocity = -abs(self.velocity_y) * bounce_multiplier
            self.set_velocity(vy=new_velocity)
            self.is_jumping = True
            self.on_ground = False
            
    def handle_animation(self):
        if self.is_running:
            self.animation_timer += 1
            if self.animation_timer >= ANIMATION_PLAYER_WALK_INTERVAL:
                self.animation_frame += 1
                self.animation_timer = 0
                
        if self._is_skidding:
            self._skid_frame += 1
            
    def check_collisions(self, level):
        x_collision = self.move_x(level.tiles)
        y_collision = self.move_y(level.tiles)
        
        self._current_friction = 1.0
        
        if y_collision.side == CollisionSide.BOTTOM and y_collision.tile is not None:
            tile = y_collision.tile
            
            if hasattr(tile, 'bounce_multiplier') and tile.bounce_multiplier > 1.0:
                self.bounce(tile.bounce_multiplier)
                y_collision.side = CollisionSide.NONE
                
            if hasattr(tile, 'friction'):
                self._current_friction = tile.friction
                
        if y_collision.side == CollisionSide.TOP and y_collision.tile is not None:
            tile = y_collision.tile
            if tile.type in [QUESTION_BLOCK, BRICK, DESTRUCTIBLE_BRICK]:
                result = tile.hit()
                
                if result and hasattr(tile, 'is_destroyed') and tile.is_destroyed():
                    if hasattr(level, 'tiles'):
                        level.tiles.remove(tile)
                    if hasattr(level, 'bricks'):
                        level.bricks.remove(tile)
                        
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
