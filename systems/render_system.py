import pygame
from typing import Dict, Any, Optional, List, Tuple
from ecs import System, SystemPriority, Entity
from ecs.component import (
    TransformComponent,
    RenderComponent,
    PlayerComponent,
    EnemyComponent,
)
from settings import *


class RenderSystem(System):
    def __init__(self):
        super().__init__(SystemPriority.RENDER.value)
        self._camera_x: int = 0
        self._camera_y: int = 0
        self._screen_bounds: Tuple[int, int] = (SCREEN_WIDTH, SCREEN_HEIGHT)
        self._camera_margin: int = 200
        
    def on_initialize(self):
        pass
        
    def set_camera(self, x: int, y: int = 0):
        self._camera_x = x
        self._camera_y = y
        
    def set_screen_bounds(self, width: int, height: int):
        self._screen_bounds = (width, height)
        
    def update_camera_follow(self, player_transform: TransformComponent):
        if not player_transform:
            return
            
        target_x = player_transform.x - self._screen_bounds[0] // 2 + player_transform.width // 2
        
        if target_x > self._camera_x + self._camera_margin:
            self._camera_x = target_x - self._camera_margin
        elif target_x < self._camera_x + self._screen_bounds[0] - self._camera_margin:
            pass
        else:
            self._camera_x = max(0, target_x - self._screen_bounds[0] // 2 + player_transform.width // 2)
            
        self._camera_x = max(0, self._camera_x)
        
    def update(self, delta_time: float = 1.0):
        if not self._world:
            return
            
        entities = self._world.get_entities_with_components(
            TransformComponent,
            RenderComponent
        )
        
        for entity in entities:
            self._update_animation(entity)
            
    def _update_animation(self, entity: Entity):
        render = entity.get_component(RenderComponent)
        if not render:
            return
            
        render.animation_timer += 1
        if render.animation_timer >= render.animation_speed:
            render.animation_timer = 0
            if render.animation_frames and render.current_animation in render.animation_frames:
                frames = render.animation_frames[render.current_animation]
                render.animation_frame = (render.animation_frame + 1) % len(frames)
                
    def render(self, surface: pygame.Surface, camera: Any = None):
        if not self._world:
            return
            
        if camera is not None:
            if isinstance(camera, tuple) and len(camera) >= 2:
                self._camera_x, self._camera_y = camera[0], camera[1]
            elif hasattr(camera, 'x') and hasattr(camera, 'y'):
                self._camera_x = int(camera.x)
                self._camera_y = int(camera.y)
                
        entities = self._world.get_entities_with_components(
            TransformComponent,
            RenderComponent
        )
        
        sorted_entities = sorted(
            entities,
            key=lambda e: e.get_component(RenderComponent).layer if e.get_component(RenderComponent) else 0
        )
        
        for entity in sorted_entities:
            self._render_entity(surface, entity)
            
    def _render_entity(self, surface: pygame.Surface, entity: Entity):
        transform = entity.get_component(TransformComponent)
        render = entity.get_component(RenderComponent)
        player = entity.get_component(PlayerComponent)
        enemy = entity.get_component(EnemyComponent)
        
        if not transform or not render:
            return
            
        if not render.visible:
            return
            
        screen_x = int(transform.x - self._camera_x)
        screen_y = int(transform.y - self._camera_y)
        
        if (screen_x < -SCREEN_BOUNDS_MARGIN or screen_x > SCREEN_WIDTH + SCREEN_BOUNDS_MARGIN or
            screen_y < -SCREEN_BOUNDS_MARGIN or screen_y > SCREEN_HEIGHT + SCREEN_BOUNDS_MARGIN):
            return
            
        image = render.image
        
        if render.animation_frames and render.current_animation in render.animation_frames:
            frames = render.animation_frames[render.current_animation]
            if frames and render.animation_frame < len(frames):
                image = frames[render.animation_frame]
                
        if image:
            if render.flip_x or render.flip_y:
                image = pygame.transform.flip(image, render.flip_x, render.flip_y)
                
            if transform.scale_x != 1.0 or transform.scale_y != 1.0:
                new_width = int(transform.width * transform.scale_x)
                new_height = int(transform.height * transform.scale_y)
                image = pygame.transform.scale(image, (new_width, new_height))
                
            surface.blit(image, (screen_x, screen_y))
            
    def get_camera_position(self) -> Tuple[int, int]:
        return (self._camera_x, self._camera_y)
