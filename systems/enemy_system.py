import pygame
from typing import Dict, Any, Optional, List, Tuple
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    EnemyComponent,
    AIComponent,
    CollisionComponent,
    RenderComponent,
)
from ecs.event_bus import EnemyDefeatEvent
from settings import *


class EnemySystem(System):
    def __init__(self):
        super().__init__(SystemPriority.GAMEPLAY.value)
        self._level_tiles: List[Any] = []
        self._enemy_entities: List[str] = []
        
    def on_initialize(self):
        pass
        
    def set_level_tiles(self, tiles: List[Any]):
        self._level_tiles = tiles
        
    def add_enemy_entity(self, entity_id: str):
        if entity_id not in self._enemy_entities:
            self._enemy_entities.append(entity_id)
            
    def remove_enemy_entity(self, entity_id: str):
        if entity_id in self._enemy_entities:
            self._enemy_entities.remove(entity_id)
            
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
            
        for entity_id in self._enemy_entities:
            entity = self._world.get_entity(entity_id)
            if entity and entity.is_alive():
                self._process_enemy(entity)
                
    def _process_enemy(self, entity: Entity):
        transform = entity.get_component(TransformComponent)
        physics = entity.get_component(PhysicsComponent)
        enemy = entity.get_component(EnemyComponent)
        ai = entity.get_component(AIComponent)
        collision = entity.get_component(CollisionComponent)
        render = entity.get_component(RenderComponent)
        
        if not all([transform, physics, enemy]):
            return
            
        if enemy.is_dead and not enemy.is_shell:
            enemy.death_timer += 1
            if enemy.death_timer >= ENEMY_DEATH_DURATION:
                entity.destroy()
                if entity.entity_id in self._enemy_entities:
                    self._enemy_entities.remove(entity.entity_id)
            return
            
        if enemy.is_shell and enemy.shell_velocity != 0:
            physics.velocity_x = enemy.shell_velocity
            transform.x += physics.velocity_x
            return
            
        if ai:
            self._apply_ai_behavior(entity, transform, physics, ai, enemy)
            
        physics.velocity_y += PLAYER_GRAVITY * ENEMY_GRAVITY_MULTIPLIER
        if physics.velocity_y > PLAYER_MAX_FALL_SPEED * ENEMY_MAX_FALL_SPEED_MULTIPLIER:
            physics.velocity_y = PLAYER_MAX_FALL_SPEED * ENEMY_MAX_FALL_SPEED_MULTIPLIER
            
        transform.y += physics.velocity_y
        transform.x += physics.velocity_x
        
        if render:
            render.animation_timer += 1
            if render.animation_timer >= render.animation_speed:
                render.animation_timer = 0
                render.animation_frame = (render.animation_frame + 1) % 2
                
    def _apply_ai_behavior(self, entity: Entity, transform: TransformComponent,
                           physics: PhysicsComponent, ai: AIComponent, enemy: EnemyComponent):
        if ai.ai_type == "patrol":
            if ai.direction == "left":
                physics.velocity_x = -ai.speed
                enemy.direction = "left"
            else:
                physics.velocity_x = ai.speed
                enemy.direction = "right"
                
        elif ai.ai_type == "chase":
            pass
            
    def kill_enemy(self, entity: Entity, defeat_type: str = "stomp"):
        transform = entity.get_component(TransformComponent)
        enemy = entity.get_component(EnemyComponent)
        
        if not enemy:
            return
            
        enemy.is_dead = True
        enemy.death_timer = 0
        
        if transform and self._event_bus:
            self._event_bus.emit(EnemyDefeatEvent(
                enemy_type=enemy.enemy_type,
                enemy_x=transform.x,
                enemy_y=transform.y,
                defeat_type=defeat_type,
                score=100 if defeat_type == "stomp" else 500
            ))
            
    def activate_shell(self, entity: Entity):
        enemy = entity.get_component(EnemyComponent)
        physics = entity.get_component(PhysicsComponent)
        
        if not enemy or not physics:
            return
            
        enemy.is_shell = True
        enemy.shell_velocity = ENEMY_SPEED * 3
        physics.velocity_x = enemy.shell_velocity
        
    def stop_shell(self, entity: Entity):
        enemy = entity.get_component(EnemyComponent)
        physics = entity.get_component(PhysicsComponent)
        
        if not enemy or not physics:
            return
            
        enemy.shell_velocity = 0
        physics.velocity_x = 0
        
    def get_all_enemies(self) -> List[Entity]:
        result = []
        for entity_id in self._enemy_entities:
            entity = self._world.get_entity(entity_id)
            if entity and entity.is_alive():
                result.append(entity)
        return result
