import pygame
from typing import Dict, Any, Optional, List
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    CollisionComponent,
    PlayerComponent,
    EnemyComponent,
)
from ecs.event_bus import (
    Event,
    PlayerJumpEvent,
    PlayerLandEvent,
    EnemyDefeatEvent,
    TileDestroyEvent,
)
from settings import *
from tile import Tile


class PhysicsSystem(System):
    def __init__(self):
        super().__init__(SystemPriority.PHYSICS.value)
        self._level_tiles: List[Any] = []
        self._gravity: float = PLAYER_GRAVITY
        self._max_fall_speed: float = PLAYER_MAX_FALL_SPEED
        
    def on_initialize(self):
        pass
        
    def set_level_tiles(self, tiles: List[Any]):
        self._level_tiles = tiles
        
    def set_gravity(self, gravity: float):
        self._gravity = gravity
        
    def set_max_fall_speed(self, speed: float):
        self._max_fall_speed = speed
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
        
        entities = self._world.get_entities_with_components(
            TransformComponent,
            PhysicsComponent
        )
        
        for entity in entities:
            self._apply_physics(entity)
            
    def _apply_physics(self, entity: Entity):
        transform = entity.get_component(TransformComponent)
        physics = entity.get_component(PhysicsComponent)
        collision = entity.get_component(CollisionComponent)
        player = entity.get_component(PlayerComponent)
        enemy = entity.get_component(EnemyComponent)
        
        if not transform or not physics:
            return
            
        if physics.is_kinematic:
            return
            
        physics.previous_on_ground = physics.on_ground
        physics.on_ground = False
        
        dx = physics.velocity_x
        dy = physics.velocity_y
        
        new_x = transform.x + dx
        new_y = transform.y + dy
        
        transform.x = new_x
        transform.y = new_y
        
        if collision and collision.solid:
            self._check_collisions(entity, transform, physics, collision)
            
    def _check_collisions(self, entity: Entity, transform: TransformComponent, 
                          physics: PhysicsComponent, collision: CollisionComponent):
        entity_rect = transform.rect
        
        for tile in self._level_tiles:
            if not hasattr(tile, 'rect'):
                continue
                
            tile_rect = tile.rect
            
            if not entity_rect.colliderect(tile_rect):
                continue
                
            overlap_left = entity_rect.right - tile_rect.left
            overlap_right = tile_rect.right - entity_rect.left
            overlap_top = entity_rect.bottom - tile_rect.top
            overlap_bottom = tile_rect.bottom - entity_rect.top
            
            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)
            
            if min_overlap == overlap_left and physics.velocity_x > 0:
                transform.x = tile_rect.left - transform.width
                physics.velocity_x = 0
                collision.last_collision_x = {'side': 'right', 'tile': tile}
                
            elif min_overlap == overlap_right and physics.velocity_x < 0:
                transform.x = tile_rect.right
                physics.velocity_x = 0
                collision.last_collision_x = {'side': 'left', 'tile': tile}
                
            elif min_overlap == overlap_top and physics.velocity_y >= 0:
                transform.y = tile_rect.top - transform.height
                physics.velocity_y = 0
                physics.on_ground = True
                collision.last_collision_y = {'side': 'bottom', 'tile': tile}
                
                if hasattr(tile, 'bounce_multiplier') and tile.bounce_multiplier > 1.0:
                    physics.velocity_y = -PLAYER_JUMP_VELOCITY * tile.bounce_multiplier
                    physics.on_ground = False
                    
            elif min_overlap == overlap_bottom and physics.velocity_y < 0:
                transform.y = tile_rect.bottom
                physics.velocity_y = 0
                collision.last_collision_y = {'side': 'top', 'tile': tile}
                
    def apply_inertia(self, entity: Entity, target_velocity: float, 
                      acceleration: float, friction: float):
        physics = entity.get_component(PhysicsComponent)
        if not physics:
            return
            
        if target_velocity > physics.velocity_x:
            physics.velocity_x = min(physics.velocity_x + acceleration, target_velocity)
        elif target_velocity < physics.velocity_x:
            physics.velocity_x = max(physics.velocity_x - acceleration, target_velocity)
        else:
            if physics.velocity_x > 0:
                physics.velocity_x = max(physics.velocity_x - friction, 0)
            elif physics.velocity_x < 0:
                physics.velocity_x = min(physics.velocity_x + friction, 0)
                
    def apply_gravity(self, entity: Entity, gravity: float = None, max_fall_speed: float = None):
        physics = entity.get_component(PhysicsComponent)
        if not physics:
            return
            
        g = gravity if gravity is not None else self._gravity
        max_speed = max_fall_speed if max_fall_speed is not None else self._max_fall_speed
        
        physics.velocity_y += g * physics.gravity_scale
        if physics.velocity_y > max_speed:
            physics.velocity_y = max_speed
