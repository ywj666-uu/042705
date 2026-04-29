import pygame
from typing import Dict, Any, Optional, List
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    InputComponent,
    PlayerComponent,
    RenderComponent,
)
from ecs.event_bus import (
    Event,
    PlayerJumpEvent,
    PlayerLandEvent,
    PlayerDeathEvent,
    ZoneEnterEvent,
)
from settings import *
from services.sound_service import SoundService
from services.particle_service import ParticleService


class PlayerControlSystem(System):
    def __init__(self, 
                 sound_service: Optional[SoundService] = None,
                 particle_service: Optional[ParticleService] = None):
        super().__init__(SystemPriority.GAMEPLAY.value - 5)
        self._sound_service = sound_service
        self._particle_service = particle_service
        self._level_service = None
        
    def on_initialize(self):
        if self._sound_service and not self._sound_service.is_initialized:
            self._sound_service.initialize()
        if self._particle_service and not self._particle_service.is_initialized:
            self._particle_service.initialize()
            
    def set_sound_service(self, service: SoundService):
        self._sound_service = service
        
    def set_particle_service(self, service: ParticleService):
        self._particle_service = service
        
    def set_level_service(self, service):
        self._level_service = service
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
        
        entities = self._world.get_entities_with_components(
            TransformComponent,
            PhysicsComponent,
            InputComponent,
            PlayerComponent
        )
        
        for entity in entities:
            self._process_player_entity(entity, delta_time)
            
    def _process_player_entity(self, entity: Entity, delta_time: float):
        transform = entity.get_component(TransformComponent)
        physics = entity.get_component(PhysicsComponent)
        input_comp = entity.get_component(InputComponent)
        player = entity.get_component(PlayerComponent)
        render = entity.get_component(RenderComponent)
        
        if not all([transform, physics, input_comp, player]):
            return
        
        if player.is_dead:
            physics.velocity_y += PLAYER_GRAVITY * physics.gravity_scale
            if physics.velocity_y > PLAYER_MAX_FALL_SPEED:
                physics.velocity_y = PLAYER_MAX_FALL_SPEED
            transform.y += physics.velocity_y
            return
        
        if player.is_invincible:
            player.invincible_timer -= 1
            if player.invincible_timer <= 0:
                player.is_invincible = False
                
        move_speed = PLAYER_SPEED
        if input_comp.run:
            move_speed = PLAYER_RUN_SPEED
            
        friction = PLAYER_FRICTION_NORMAL
        if input_comp.jump:
            friction = PLAYER_FRICTION_AIR
            
        physics.friction = friction
        
        player.is_skidding = False
        
        if input_comp.left:
            physics.velocity_x = max(physics.velocity_x - PLAYER_ACCELERATION, -move_speed)
            player.direction = "left"
            player.is_running = True
        elif input_comp.right:
            physics.velocity_x = min(physics.velocity_x + PLAYER_ACCELERATION, move_speed)
            player.direction = "right"
            player.is_running = True
        else:
            if physics.velocity_x > 0:
                physics.velocity_x = max(physics.velocity_x - friction, 0)
                player.is_skidding = physics.velocity_x > PLAYER_SPEED * 0.3
            elif physics.velocity_x < 0:
                physics.velocity_x = min(physics.velocity_x + friction, 0)
                player.is_skidding = physics.velocity_x < -PLAYER_SPEED * 0.3
            else:
                player.is_running = False
                
        if physics.velocity_x > 0:
            player.direction = "right"
        elif physics.velocity_x < 0:
            player.direction = "left"
            
        if input_comp.jump_just_pressed:
            if physics.on_ground:
                physics.velocity_y = -PLAYER_JUMP_VELOCITY
                player.is_jumping = True
                
                if self._event_bus:
                    self._event_bus.emit(PlayerJumpEvent(
                        player_x=transform.x,
                        player_y=transform.y,
                        jump_height=PLAYER_JUMP_VELOCITY,
                        perfect=False
                    ))
                    
                if self._sound_service:
                    self._sound_service.play_jump()
                    
                if self._particle_service:
                    self._particle_service.emit_jump_trail(
                        transform.x + transform.width / 2,
                        transform.y + transform.height
                    )
                    
        if physics.on_ground and physics.velocity_y >= 0:
            player.is_jumping = False
            
        if not player.previous_grounded and physics.on_ground:
            player.just_landed = True
            
            if abs(physics.velocity_x) > PLAYER_SPEED * 0.5:
                if self._sound_service:
                    self._sound_service.play_land()
                    
            if self._particle_service:
                self._particle_service.emit_land_dust(
                    transform.x + transform.width / 2,
                    transform.y + transform.height
                )
        else:
            player.just_landed = False
            
        player.previous_grounded = physics.on_ground
        
        if physics.velocity_y > 0:
            pass
        elif physics.velocity_y < 0 and not input_comp.jump:
            physics.velocity_y += PLAYER_GRAVITY * 0.5
            
        physics.velocity_y += PLAYER_GRAVITY * physics.gravity_scale
        if physics.velocity_y > PLAYER_MAX_FALL_SPEED:
            physics.velocity_y = PLAYER_MAX_FALL_SPEED
            
        transform.x += physics.velocity_x
        transform.y += physics.velocity_y
        
        if player.is_skidding:
            player.skid_frame += 1
        else:
            player.skid_frame = 0
            
    def handle_player_death(self, entity: Entity, cause: str = "unknown"):
        transform = entity.get_component(TransformComponent)
        player = entity.get_component(PlayerComponent)
        
        if player:
            player.is_dead = True
            if transform and self._event_bus:
                self._event_bus.emit(PlayerDeathEvent(
                    player_x=transform.x,
                    player_y=transform.y,
                    cause=cause
                ))
                
            if self._sound_service:
                self._sound_service.play_death()
                
            if self._particle_service and transform:
                self._particle_service.emit_death(
                    transform.x + transform.width / 2,
                    transform.y + transform.height / 2
                )
