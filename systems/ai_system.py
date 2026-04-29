import pygame
from typing import Dict, Any, Optional, List, Tuple
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    AIComponent,
    EnemyComponent,
    CollisionComponent,
)
from ecs.event_bus import EnemyDefeatEvent
from settings import *
from services.sound_service import SoundService
from services.particle_service import ParticleService


class AISystem(System):
    def __init__(self, 
                 sound_service: Optional[SoundService] = None,
                 particle_service: Optional[ParticleService] = None):
        super().__init__(SystemPriority.AI.value)
        self._sound_service = sound_service
        self._particle_service = particle_service
        self._level_tiles: List[Any] = []
        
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
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
            
        entities = self._world.get_entities_with_components(
            TransformComponent,
            PhysicsComponent,
            AIComponent,
            EnemyComponent
        )
        
        for entity in entities:
            self._process_ai(entity)
            
    def _process_ai(self, entity: Entity):
        transform = entity.get_component(TransformComponent)
        physics = entity.get_component(PhysicsComponent)
        ai = entity.get_component(AIComponent)
        enemy = entity.get_component(EnemyComponent)
        
        if not all([transform, physics, ai, enemy]):
            return
            
        if enemy.is_dead and not enemy.is_shell:
            enemy.death_timer += 1
            if enemy.death_timer >= ENEMY_DEATH_DURATION:
                entity.destroy()
            return
            
        if enemy.is_shell and enemy.shell_velocity != 0:
            physics.velocity_x = enemy.shell_velocity
            transform.x += physics.velocity_x
            return
            
        if ai.ai_type == "patrol":
            self._patrol_behavior(entity, transform, physics, ai, enemy)
            
        elif ai.ai_type == "chase":
            self._chase_behavior(entity, transform, physics, ai, enemy)
            
        elif ai.ai_type == "stationary":
            pass
            
        physics.velocity_y += PLAYER_GRAVITY * ENEMY_GRAVITY_MULTIPLIER
        if physics.velocity_y > PLAYER_MAX_FALL_SPEED * ENEMY_MAX_FALL_SPEED_MULTIPLIER:
            physics.velocity_y = PLAYER_MAX_FALL_SPEED * ENEMY_MAX_FALL_SPEED_MULTIPLIER
            
        transform.y += physics.velocity_y
        transform.x += physics.velocity_x
        
    def _patrol_behavior(self, entity: Entity, transform: TransformComponent,
                          physics: PhysicsComponent, ai: AIComponent, enemy: EnemyComponent):
        if ai.direction == "left":
            physics.velocity_x = -ai.speed
            if transform.x <= ai.patrol_left:
                ai.direction = "right"
        else:
            physics.velocity_x = ai.speed
            if transform.x >= ai.patrol_right:
                ai.direction = "left"
                
    def _chase_behavior(self, entity: Entity, transform: TransformComponent,
                         physics: PhysicsComponent, ai: AIComponent, enemy: EnemyComponent):
        pass
        
    def handle_stomp(self, entity: Entity) -> bool:
        transform = entity.get_component(TransformComponent)
        enemy = entity.get_component(EnemyComponent)
        physics = entity.get_component(PhysicsComponent)
        
        if not transform or not enemy or not physics:
            return False
            
        if enemy.is_shell and enemy.shell_velocity == 0:
            enemy.shell_velocity = ENEMY_SPEED * 3
            physics.velocity_x = enemy.shell_velocity
            
            if self._sound_service:
                self._sound_service.play_stomp()
                
            if transform and self._event_bus:
                self._event_bus.emit(EnemyDefeatEvent(
                    enemy_type=enemy.enemy_type,
                    enemy_x=transform.x,
                    enemy_y=transform.y,
                    defeat_type="shell_activate",
                    score=500
                ))
            return True
            
        enemy.is_stomped = True
        enemy.is_dead = True
        enemy.death_timer = 0
        
        if self._sound_service:
            self._sound_service.play_stomp()
            
        if transform and self._event_bus:
            self._event_bus.emit(EnemyDefeatEvent(
                enemy_type=enemy.enemy_type,
                enemy_x=transform.x,
                enemy_y=transform.y,
                defeat_type="stomp",
                score=100
            ))
            
        if self._particle_service and transform:
            self._particle_service.emit_impact(
                transform.x + transform.width / 2,
                transform.y,
                color=YELLOW
            )
            
        return True
        
    def handle_hit(self, entity: Entity):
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
                defeat_type="hit",
                score=500
            ))
