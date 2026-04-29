import pygame
from typing import Dict, Any, Optional, List, Tuple
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    CollisionComponent,
    PlayerComponent,
    EnemyComponent,
)
from ecs.event_bus import (
    EnemyDefeatEvent,
    CoinCollectEvent,
    PowerupCollectEvent,
    TileDestroyEvent,
)
from settings import *
from services.sound_service import SoundService
from services.particle_service import ParticleService


class CollisionSystem(System):
    def __init__(self,
                 sound_service: Optional[SoundService] = None,
                 particle_service: Optional[ParticleService] = None):
        super().__init__(SystemPriority.COLLISION.value)
        self._sound_service = sound_service
        self._particle_service = particle_service
        self._level_tiles: List[Any] = []
        self._enemy_entities: List[str] = []
        self._player_entity: Optional[str] = None
        
    def on_initialize(self):
        if self._sound_service and not self._sound_service.is_initialized:
            self._sound_service.initialize()
        if self._particle_service and not self._particle_service.is_initialized:
            self._particle_service.initialize()
            
    def set_sound_service(self, service: SoundService):
        self._sound_service = service
        
    def set_particle_service(self, service: ParticleService):
        self._particle_service = service
        
    def set_level_tiles(self, tiles: List[Any]):
        self._level_tiles = tiles
        
    def set_player_entity(self, entity_id: str):
        self._player_entity = entity_id
        
    def add_enemy_entity(self, entity_id: str):
        if entity_id not in self._enemy_entities:
            self._enemy_entities.append(entity_id)
            
    def remove_enemy_entity(self, entity_id: str):
        if entity_id in self._enemy_entities:
            self._enemy_entities.remove(entity_id)
            
    def update(self, delta_time: float = 1.0):
        if not self._world or not self._player_entity:
            return
            
        self._check_player_tile_collisions()
        self._check_player_enemy_collisions()
        self._check_enemy_enemy_collisions()
        self._check_enemy_tile_collisions()
        
    def _check_player_tile_collisions(self):
        if not self._player_entity:
            return
            
        entity = self._world.get_entity(self._player_entity)
        if entity:
            transform = entity.get_component(TransformComponent)
            physics = entity.get_component(PhysicsComponent)
            collision = entity.get_component(CollisionComponent)
            
            if transform and physics and collision:
                self._resolve_entity_tile_collisions(entity, transform, physics, collision)
                    
    def _check_enemy_tile_collisions(self):
        for entity_id in self._enemy_entities:
            entity = self._world.get_entity(entity_id)
            if entity:
                transform = entity.get_component(TransformComponent)
                physics = entity.get_component(PhysicsComponent)
                collision = entity.get_component(CollisionComponent)
                
                if transform and physics and collision:
                    self._resolve_entity_tile_collisions(entity, transform, physics, collision)
                    
    def _resolve_entity_tile_collisions(self, entity: Entity, transform: TransformComponent,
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
                    
                    if self._sound_service:
                        self._sound_service.play_bounce()
                        
                    if self._particle_service and transform:
                        self._particle_service.emit_impact(
                            transform.x + transform.width / 2,
                            transform.y + transform.height,
                            color=(255, 100, 150)
                        )
                            
            elif min_overlap == overlap_bottom and physics.velocity_y < 0:
                transform.y = tile_rect.bottom
                physics.velocity_y = 0
                collision.last_collision_y = {'side': 'top', 'tile': tile}
                    
    def _check_player_enemy_collisions(self):
        if not self._player_entity:
            return
            
        player_entity = self._world.get_entity(self._player_entity)
        if not player_entity:
            return
            
        player_transform = player_entity.get_component(TransformComponent)
        player_physics = player_entity.get_component(PhysicsComponent)
        player_comp = player_entity.get_component(PlayerComponent)
        
        if not player_transform or not player_physics or not player_comp:
            return
            
        player_rect = player_transform.rect
        
        for entity_id in self._enemy_entities:
            enemy_entity = self._world.get_entity(entity_id)
            if not enemy_entity:
                continue
                
            enemy_transform = enemy_entity.get_component(TransformComponent)
            enemy_physics = enemy_entity.get_component(PhysicsComponent)
            enemy_comp = enemy_entity.get_component(EnemyComponent)
            enemy_collision = enemy_entity.get_component(CollisionComponent)
            
            if not enemy_transform or not enemy_comp:
                continue
                
            enemy_rect = enemy_transform.rect
            
            if not player_rect.colliderect(enemy_rect):
                continue
                
            if player_physics.velocity_y > 0 and player_rect.bottom < enemy_rect.top + 20:
                if enemy_comp.is_shell and enemy_comp.shell_velocity == 0:
                    enemy_comp.shell_velocity = ENEMY_SPEED * 3
                    if enemy_physics:
                        enemy_physics.velocity_x = enemy_comp.shell_velocity
                        
                    if self._sound_service:
                        self._sound_service.play_stomp()
                        
                    if self._event_bus:
                        self._event_bus.emit(EnemyDefeatEvent(
                            enemy_type=enemy_comp.enemy_type,
                            enemy_x=enemy_transform.x,
                            enemy_y=enemy_transform.y,
                            defeat_type="shell_activate",
                            score=500
                        ))
                elif not enemy_comp.is_dead:
                    enemy_comp.is_dead = True
                    enemy_comp.is_stomped = True
                    player_physics.velocity_y = -PLAYER_JUMP_VELOCITY * 0.5
                    
                    if self._sound_service:
                        self._sound_service.play_stomp()
                        
                    if self._event_bus:
                        self._event_bus.emit(EnemyDefeatEvent(
                            enemy_type=enemy_comp.enemy_type,
                            enemy_x=enemy_transform.x,
                            enemy_y=enemy_transform.y,
                            defeat_type="stomp",
                            score=100
                        ))
                        
                    if self._particle_service:
                        self._particle_service.emit_impact(
                            enemy_transform.x + enemy_transform.width / 2,
                            enemy_transform.y,
                            color=YELLOW
                        )
            else:
                if enemy_comp.is_shell and enemy_comp.shell_velocity != 0:
                    self._handle_shell_collision(enemy_entity, player_entity)
                elif not player_comp.is_invincible and not enemy_comp.is_dead:
                    player_comp.is_invincible = True
                    player_comp.invincible_timer = 120
                    
                    if self._sound_service:
                        self._sound_service.play_hit()
                            
    def _handle_shell_collision(self, shell_entity: Entity, player_entity: Entity):
        shell_transform = shell_entity.get_component(TransformComponent)
        shell_physics = shell_entity.get_component(PhysicsComponent)
        shell_comp = shell_entity.get_component(EnemyComponent)
        
        player_transform = player_entity.get_component(TransformComponent)
        
        if not shell_transform or not shell_physics or not shell_comp or not player_transform:
            return
            
        if player_transform.x < shell_transform.x:
            shell_comp.shell_velocity = abs(shell_comp.shell_velocity)
        else:
            shell_comp.shell_velocity = -abs(shell_comp.shell_velocity)
            
        shell_physics.velocity_x = shell_comp.shell_velocity
        
    def _check_enemy_enemy_collisions(self):
        for i, entity_id1 in enumerate(self._enemy_entities):
            entity1 = self._world.get_entity(entity_id1)
            if not entity1:
                continue
                
            transform1 = entity1.get_component(TransformComponent)
            comp1 = entity1.get_component(EnemyComponent)
            physics1 = entity1.get_component(PhysicsComponent)
            
            if not transform1 or not comp1 or not physics1:
                continue
                
            if comp1.is_shell and comp1.shell_velocity != 0:
                rect1 = transform1.rect
                
                for entity_id2 in self._enemy_entities:
                    if entity_id2 == entity_id1:
                        continue
                        
                    entity2 = self._world.get_entity(entity_id2)
                    if not entity2:
                        continue
                        
                    transform2 = entity2.get_component(TransformComponent)
                    comp2 = entity2.get_component(EnemyComponent)
                    
                    if not transform2 or not comp2:
                        continue
                        
                    if comp2.is_dead:
                        continue
                        
                    rect2 = transform2.rect
                    
                    if rect1.colliderect(rect2):
                        comp2.is_dead = True
                        
                        if self._sound_service:
                            self._sound_service.play_stomp()
                            
                        if self._event_bus:
                            self._event_bus.emit(EnemyDefeatEvent(
                                enemy_type=comp2.enemy_type,
                                enemy_x=transform2.x,
                                enemy_y=transform2.y,
                                defeat_type="shell_kill",
                                score=500
                            ))
                            
    def check_tile_hit(self, tile: Any, from_below: bool = True):
        if self._event_bus:
            transform = None
            if hasattr(tile, 'rect'):
                transform = tile.rect
                
            grid_x = 0
            grid_y = 0
            if transform:
                grid_x = transform.x // 40
                grid_y = transform.y // 40
                
            self._event_bus.emit(TileDestroyEvent(
                tile_type=str(getattr(tile, 'type', 'unknown')),
                tile_x=transform.x if transform else 0,
                tile_y=transform.y if transform else 0,
                grid_x=grid_x,
                grid_y=grid_y
            ))
