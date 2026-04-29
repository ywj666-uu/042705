import pygame
from typing import Dict, Any, Optional, List
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    RenderComponent,
    PlayerComponent,
    EnemyComponent,
)
from settings import *


class AnimationSystem(System):
    def __init__(self):
        super().__init__(SystemPriority.ANIMATION.value)
        
    def on_initialize(self):
        pass
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
            
        entities = self._world.get_entities_with_components(
            TransformComponent,
            RenderComponent
        )
        
        for entity in entities:
            self._update_entity_animation(entity)
            
    def _update_entity_animation(self, entity: Entity):
        render = entity.get_component(RenderComponent)
        player = entity.get_component(PlayerComponent)
        enemy = entity.get_component(EnemyComponent)
        
        if not render:
            return
            
        render.animation_timer += 1
        
        if player:
            self._update_player_animation(entity, render, player)
        elif enemy:
            self._update_enemy_animation(entity, render, enemy)
            
    def _update_player_animation(self, entity: Entity, render: RenderComponent, player: PlayerComponent):
        animation_key = ""
        
        if player.is_dead:
            render.flip_x = False
            return
            
        if player.is_skidding:
            animation_key = f"skid_{player.direction}"
            render.animation_frame = 0
        elif player.is_jumping:
            animation_key = f"jump_{player.direction}"
            render.animation_frame = 0
        elif abs(render.current_animation) > PLAYER_SPEED * 0.1:
            if render.animation_timer >= render.animation_speed:
                render.animation_timer = 0
                render.animation_frame = (render.animation_frame + 1) % 2
            animation_key = f"walk_{player.direction}_{render.animation_frame + 1}"
        else:
            animation_key = f"idle_{player.direction}"
            render.animation_frame = 0
            
        render.current_animation = animation_key
        
    def _update_enemy_animation(self, entity: Entity, render: RenderComponent, enemy: EnemyComponent):
        if enemy.is_dead and not enemy.is_shell:
            render.current_animation = "dead"
            return
            
        if enemy.is_shell:
            render.current_animation = "shell"
            return
            
        render.current_animation = f"walk_{enemy.direction}"
        
        if render.animation_timer >= render.animation_speed:
            render.animation_timer = 0
            render.animation_frame = (render.animation_frame + 1) % 2
