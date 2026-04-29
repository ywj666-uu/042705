import pygame
from settings import *
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class CollisionResult:
    collided: bool = False
    side: CollisionSide = CollisionSide.NONE
    tile: Optional[Any] = None
    penetration_depth: float = 0.0


@dataclass
class PhysicsFrameResult:
    x_collision: CollisionResult
    y_collision: CollisionResult
    physics_state: PhysicsState


class FloatReducer:
    @staticmethod
    def reduce(value: float, precision: int = FLOAT_PRECISION) -> float:
        return round(value * precision) / precision
    
    @staticmethod
    def reduce_rect(rect: pygame.Rect, precision: int = FLOAT_PRECISION) -> pygame.Rect:
        return pygame.Rect(
            round(rect.x * precision) / precision,
            round(rect.y * precision) / precision,
            rect.width,
            rect.height
        )


class CollisionPredictor:
    @staticmethod
    def predict_collision_side(velocity: float, is_vertical: bool) -> CollisionSide:
        if is_vertical:
            if velocity > 0:
                return CollisionSide.BOTTOM
            elif velocity < 0:
                return CollisionSide.TOP
        else:
            if velocity > 0:
                return CollisionSide.RIGHT
            elif velocity < 0:
                return CollisionSide.LEFT
        return CollisionSide.NONE
    
    @staticmethod
    def predict_position(rect: pygame.Rect, velocity: float, is_vertical: bool) -> pygame.Rect:
        predicted = rect.copy()
        if is_vertical:
            predicted.y += velocity
        else:
            predicted.x += velocity
        return predicted
    
    @staticmethod
    def check_predicted_collision(
        current_rect: pygame.Rect,
        velocity: float,
        is_vertical: bool,
        tile_rect: pygame.Rect
    ) -> Optional[CollisionSide]:
        predicted_rect = CollisionPredictor.predict_position(current_rect, velocity, is_vertical)
        
        if not predicted_rect.colliderect(tile_rect):
            return None
        
        predicted_side = CollisionPredictor.predict_collision_side(velocity, is_vertical)
        
        if is_vertical:
            if predicted_side == CollisionSide.BOTTOM:
                if current_rect.bottom <= tile_rect.top + COLLISION_PRECISION:
                    return CollisionSide.BOTTOM
            elif predicted_side == CollisionSide.TOP:
                if current_rect.top >= tile_rect.bottom - COLLISION_PRECISION:
                    return CollisionSide.TOP
        else:
            if predicted_side == CollisionSide.RIGHT:
                if current_rect.right <= tile_rect.left + COLLISION_PRECISION:
                    return CollisionSide.RIGHT
            elif predicted_side == CollisionSide.LEFT:
                if current_rect.left >= tile_rect.right - COLLISION_PRECISION:
                    return CollisionSide.LEFT
        
        return None


class PhysicsEntity(pygame.sprite.Sprite, ABC):
    def __init__(self, x: float, y: float, width: int, height: int, entity_type: EntityType):
        super().__init__()
        self.entity_type = entity_type
        
        self._velocity_x: float = 0.0
        self._velocity_y: float = 0.0
        
        self._x: float = float(x)
        self._y: float = float(y)
        
        self.width: int = width
        self.height: int = height
        
        self._physics_state: PhysicsState = PhysicsState.FALLING
        self._previous_physics_state: PhysicsState = PhysicsState.FALLING
        
        self.ground_tile: Optional[Any] = None
        
        self.image = None
        self.rect = pygame.Rect(int(x), int(y), width, height)
        
    @property
    def velocity_x(self) -> float:
        return self._velocity_x
    
    @velocity_x.setter
    def velocity_x(self, value: float):
        self._velocity_x = FloatReducer.reduce(value)
    
    @property
    def velocity_y(self) -> float:
        return self._velocity_y
    
    @velocity_y.setter
    def velocity_y(self, value: float):
        self._velocity_y = FloatReducer.reduce(value)
    
    @property
    def physics_state(self) -> PhysicsState:
        return self._physics_state
    
    @property
    def on_ground(self) -> bool:
        return self._physics_state == PhysicsState.GROUND
    
    @on_ground.setter
    def on_ground(self, value: bool):
        if value:
            self._physics_state = PhysicsState.GROUND
        else:
            if self._velocity_y < 0:
                self._physics_state = PhysicsState.JUMPING
            else:
                self._physics_state = PhysicsState.FALLING
    
    def _update_physics_state(self):
        self._previous_physics_state = self._physics_state
        
        if self._velocity_y < 0:
            self._physics_state = PhysicsState.JUMPING
        elif self._velocity_y > 0:
            self._physics_state = PhysicsState.FALLING
        else:
            if self._previous_physics_state == PhysicsState.GROUND:
                self._physics_state = PhysicsState.GROUND
            else:
                self._physics_state = PhysicsState.FALLING
    
    @abstractmethod
    def load_images(self):
        pass
    
    @abstractmethod
    def update_image(self):
        pass
    
    def set_velocity(self, vx: Optional[float] = None, vy: Optional[float] = None):
        if vx is not None:
            self.velocity_x = vx
        if vy is not None:
            self.velocity_y = vy
            self._update_physics_state()
    
    def add_velocity(self, vx: float = 0.0, vy: float = 0.0):
        self.velocity_x += vx
        self.velocity_y += vy
        self._update_physics_state()
    
    def apply_gravity(self, gravity: float, max_fall_speed: float):
        if self._physics_state != PhysicsState.GROUND:
            self.velocity_y += gravity
            if self.velocity_y > max_fall_speed:
                self.velocity_y = max_fall_speed
            self._update_physics_state()
    
    def _apply_displacement_x(self):
        self._x += self._velocity_x
        self._x = FloatReducer.reduce(self._x)
        self.rect.x = int(self._x)
    
    def _apply_displacement_y(self):
        self._y += self._velocity_y
        self._y = FloatReducer.reduce(self._y)
        self.rect.y = int(self._y)
    
    def _revert_displacement_x(self, collision_result: CollisionResult):
        if collision_result.side == CollisionSide.RIGHT:
            self._x = collision_result.tile.rect.left - self.width
            self.velocity_x = 0.0
        elif collision_result.side == CollisionSide.LEFT:
            self._x = collision_result.tile.rect.right
            self.velocity_x = 0.0
        
        self._x = FloatReducer.reduce(self._x)
        self.rect.x = int(self._x)
    
    def _revert_displacement_y(self, collision_result: CollisionResult):
        if collision_result.side == CollisionSide.BOTTOM:
            self._y = collision_result.tile.rect.top - self.height
            self.velocity_y = 0.0
            self._physics_state = PhysicsState.GROUND
            self.ground_tile = collision_result.tile
        elif collision_result.side == CollisionSide.TOP:
            self._y = collision_result.tile.rect.bottom
            self.velocity_y = 0.0
        
        self._y = FloatReducer.reduce(self._y)
        self.rect.y = int(self._y)
    
    def _check_x_collision(self, tiles) -> CollisionResult:
        result = CollisionResult()
        
        if abs(self._velocity_x) < COLLISION_PRECISION:
            return result
        
        predicted_side = CollisionPredictor.predict_collision_side(self._velocity_x, is_vertical=False)
        
        for tile in tiles:
            collision_side = CollisionPredictor.check_predicted_collision(
                self.rect, self._velocity_x, is_vertical=False, tile_rect=tile.rect
            )
            
            if collision_side is not None and collision_side == predicted_side:
                result.collided = True
                result.side = collision_side
                result.tile = tile
                
                if collision_side == CollisionSide.RIGHT:
                    result.penetration_depth = self.rect.right + self._velocity_x - tile.rect.left
                elif collision_side == CollisionSide.LEFT:
                    result.penetration_depth = tile.rect.right - (self.rect.left + self._velocity_x)
                
                break
        
        return result
    
    def _check_y_collision(self, tiles) -> CollisionResult:
        result = CollisionResult()
        
        if self._physics_state == PhysicsState.GROUND:
            return result
        
        if abs(self._velocity_y) < COLLISION_PRECISION:
            return result
        
        predicted_side = CollisionPredictor.predict_collision_side(self._velocity_y, is_vertical=True)
        
        for tile in tiles:
            collision_side = CollisionPredictor.check_predicted_collision(
                self.rect, self._velocity_y, is_vertical=True, tile_rect=tile.rect
            )
            
            if collision_side is not None and collision_side == predicted_side:
                result.collided = True
                result.side = collision_side
                result.tile = tile
                
                if collision_side == CollisionSide.BOTTOM:
                    result.penetration_depth = self.rect.bottom + self._velocity_y - tile.rect.top
                elif collision_side == CollisionSide.TOP:
                    result.penetration_depth = tile.rect.bottom - (self.rect.top + self._velocity_y)
                
                break
        
        return result
    
    def move_x(self, tiles) -> CollisionResult:
        self.ground_tile = None
        
        self._apply_displacement_x()
        collision_result = self._check_x_collision(tiles)
        
        if collision_result.collided:
            self._revert_displacement_x(collision_result)
        
        return collision_result
    
    def move_y(self, tiles) -> CollisionResult:
        self._apply_displacement_y()
        collision_result = self._check_y_collision(tiles)
        
        if collision_result.collided:
            self._revert_displacement_y(collision_result)
        
        return collision_result
    
    def physics_update(self, tiles, gravity: float, max_fall_speed: float) -> PhysicsFrameResult:
        self.ground_tile = None
        
        self.apply_gravity(gravity, max_fall_speed)
        
        x_collision = self.move_x(tiles)
        y_collision = self.move_y(tiles)
        
        self._update_physics_state()
        
        return PhysicsFrameResult(
            x_collision=x_collision,
            y_collision=y_collision,
            physics_state=self._physics_state
        )
    
    def check_collision_with(self, other_entity) -> bool:
        return self.rect.colliderect(other_entity.rect)
    
    def get_collision_side(self, other_rect: pygame.Rect) -> CollisionSide:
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


class PhysicsEngine:
    @staticmethod
    def update_entity(entity: PhysicsEntity, level, gravity: float, max_fall_speed: float):
        return entity.physics_update(level.tiles, gravity, max_fall_speed)
    
    @staticmethod
    def check_entity_collision(entity1: PhysicsEntity, entity2: PhysicsEntity) -> CollisionSide:
        if entity1.check_collision_with(entity2):
            return entity1.get_collision_side(entity2.rect)
        return CollisionSide.NONE
    
    @staticmethod
    def check_group_collision(entity: PhysicsEntity, group):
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
    def is_stomp_attack(attacker: PhysicsEntity, victim: PhysicsEntity) -> bool:
        if attacker.velocity_y <= 0:
            return False
        
        if attacker.physics_state != PhysicsState.FALLING:
            return False
        
        collision_side = attacker.get_collision_side(victim.rect)
        if collision_side != CollisionSide.TOP:
            return False
        
        vertical_offset = attacker.rect.bottom - victim.rect.top
        return vertical_offset <= COLLISION_STOMP_THRESHOLD
    
    @staticmethod
    def get_screen_relative_position(rect: pygame.Rect, camera_x: float, camera_y: float):
        return {
            "x": FloatReducer.reduce(rect.x - camera_x),
            "y": FloatReducer.reduce(rect.y - camera_y)
        }
    
    @staticmethod
    def is_on_screen(rect: pygame.Rect, camera_x: float, camera_y: float) -> bool:
        screen_rect = pygame.Rect(camera_x, camera_y, SCREEN_WIDTH, SCREEN_HEIGHT)
        expanded_screen = screen_rect.inflate(SCREEN_BOUNDS_MARGIN * 2, SCREEN_BOUNDS_MARGIN * 2)
        return rect.colliderect(expanded_screen)


class FixedTimestepLoop:
    def __init__(self, timestep: float = PHYSICS_TIMESTEP, max_steps: int = MAX_PHYSICS_STEPS):
        self.timestep = timestep
        self.max_steps = max_steps
        self.accumulator = 0.0
        self.previous_time = None
        
    def start_frame(self, current_time: float):
        if self.previous_time is None:
            self.previous_time = current_time
        
        frame_time = current_time - self.previous_time
        self.previous_time = current_time
        
        if frame_time > 0.25:
            frame_time = 0.25
        
        self.accumulator += frame_time
    
    def should_update_physics(self) -> bool:
        return self.accumulator >= self.timestep
    
    def consume_timestep(self):
        self.accumulator -= self.timestep
    
    def get_alpha(self) -> float:
        return self.accumulator / self.timestep
    
    def step_physics(self, update_callback):
        steps_taken = 0
        
        while self.should_update_physics() and steps_taken < self.max_steps:
            update_callback()
            self.consume_timestep()
            steps_taken += 1
        
        return steps_taken
