import pygame
from typing import Dict, Any, Optional, List, Tuple
from ecs import (
    World,
    Entity,
    TransformComponent,
    PhysicsComponent,
    InputComponent,
    PlayerComponent,
    EnemyComponent,
    AIComponent,
    CollisionComponent,
    RenderComponent,
    TagComponent,
)
from settings import *


class EntityFactory:
    def __init__(self, world: Optional[World] = None):
        self._world = world
        
    def set_world(self, world: World):
        self._world = world
        
    def create_image(self, width: int, height: int, color: Tuple[int, int, int]) -> pygame.Surface:
        image = pygame.Surface([width, height])
        image.fill(color)
        image.set_colorkey(BLACK)
        return image
        
    def create_player_entity(self, x: float, y: float, world: Optional[World] = None) -> Entity:
        target_world = world or self._world
        if not target_world:
            raise ValueError("No world specified")
            
        entity = target_world.create_entity()
        
        entity.add_component(TransformComponent(
            x=x, y=y, width=20, height=20
        ))
        
        entity.add_component(PhysicsComponent(
            velocity_x=0.0,
            velocity_y=0.0,
            gravity_scale=1.0,
            friction=PLAYER_FRICTION_NORMAL,
            bounciness=0.0,
            mass=1.0,
            is_kinematic=False,
            is_trigger=False
        ))
        
        entity.add_component(InputComponent(
            left=False,
            right=False,
            up=False,
            down=False,
            jump=False,
            run=False,
            rewind=False
        ))
        
        entity.add_component(PlayerComponent(
            state="small",
            is_jumping=False,
            is_running=False,
            is_dead=False,
            is_invincible=False,
            invincible_timer=0,
            direction="right"
        ))
        
        entity.add_component(CollisionComponent(
            solid=True,
            collision_layer=1,
            collision_mask=0xFFFFFFFF,
            is_one_way=False,
            can_be_stomped=False,
            can_stomp_others=True
        ))
        
        small_images = {
            "idle_right": self.create_image(20, 20, RED),
            "idle_left": self.create_image(20, 20, BLUE),
            "walk_right_1": self.create_image(20, 20, ORANGE),
            "walk_right_2": self.create_image(20, 20, YELLOW),
            "walk_left_1": self.create_image(20, 20, GREEN),
            "walk_left_2": self.create_image(20, 20, BROWN),
            "jump_right": self.create_image(20, 20, RED),
            "jump_left": self.create_image(20, 20, BLUE),
            "skid_right": self.create_image(20, 20, (255, 100, 100)),
            "skid_left": self.create_image(20, 20, (100, 100, 255)),
        }
        
        big_images = {
            "idle_right": self.create_image(20, 30, RED),
            "idle_left": self.create_image(20, 30, BLUE),
            "walk_right_1": self.create_image(20, 30, ORANGE),
            "walk_right_2": self.create_image(20, 30, YELLOW),
            "walk_left_1": self.create_image(20, 30, GREEN),
            "walk_left_2": self.create_image(20, 30, BROWN),
            "jump_right": self.create_image(20, 30, RED),
            "jump_left": self.create_image(20, 30, BLUE),
            "skid_right": self.create_image(20, 30, (255, 100, 100)),
            "skid_left": self.create_image(20, 30, (100, 100, 255)),
        }
        
        entity.add_component(RenderComponent(
            image=small_images["idle_right"],
            color=RED,
            visible=True,
            layer=0,
            animation_frames={**small_images, **big_images},
            current_animation="idle_right",
            animation_frame=0,
            animation_timer=0,
            animation_speed=5
        ))
        
        entity.add_component(TagComponent(
            tags=["player", "character", "controllable"]
        ))
        
        for component_type in entity.component_types:
            target_world.entities.register_component(entity, component_type)
            
        return entity
        
    def create_enemy_entity(self, x: float, y: float, enemy_type: str = "goomba",
                            world: Optional[World] = None) -> Entity:
        target_world = world or self._world
        if not target_world:
            raise ValueError("No world specified")
            
        entity = target_world.create_entity()
        
        width, height = 20, 20
        if enemy_type == KOOPA:
            height = 30
            
        entity.add_component(TransformComponent(
            x=x, y=y, width=width, height=height
        ))
        
        entity.add_component(PhysicsComponent(
            velocity_x=-ENEMY_SPEED,
            velocity_y=0.0,
            gravity_scale=ENEMY_GRAVITY_MULTIPLIER,
            friction=1.0,
            bounciness=0.0,
            mass=1.0,
            is_kinematic=False,
            is_trigger=False
        ))
        
        entity.add_component(EnemyComponent(
            enemy_type=enemy_type,
            is_dead=False,
            is_stomped=False,
            is_shell=False,
            shell_velocity=0.0,
            death_timer=0
        ))
        
        entity.add_component(AIComponent(
            ai_type="patrol",
            state="idle",
            direction="left",
            patrol_left=x - 100,
            patrol_right=x + 100,
            speed=ENEMY_SPEED,
            detection_range=100.0,
            target=None,
            state_timer=0,
            state_duration=60
        ))
        
        entity.add_component(CollisionComponent(
            solid=True,
            collision_layer=2,
            collision_mask=0xFFFFFFFF,
            is_one_way=False,
            can_be_stomped=True,
            can_stomp_others=False
        ))
        
        images = {}
        if enemy_type == GOOMBA:
            images = {
                "walk_left": self.create_image(20, 20, BROWN),
                "walk_right": self.create_image(20, 20, BROWN),
                "dead": self.create_image(20, 10, GRAY),
            }
        elif enemy_type == KOOPA:
            images = {
                "walk_left": self.create_image(20, 30, GREEN),
                "walk_right": self.create_image(20, 30, GREEN),
                "shell": self.create_image(20, 20, YELLOW),
                "dead": self.create_image(20, 20, GRAY),
            }
        else:
            images = {
                "walk_left": self.create_image(20, 20, RED),
                "walk_right": self.create_image(20, 20, RED),
                "dead": self.create_image(20, 20, GRAY),
            }
            
        entity.add_component(RenderComponent(
            image=images.get("walk_left", self.create_image(20, 20, RED)),
            color=BROWN if enemy_type == GOOMBA else (GREEN if enemy_type == KOOPA else RED),
            visible=True,
            layer=0,
            animation_frames=images,
            current_animation="walk_left",
            animation_frame=0,
            animation_timer=0,
            animation_speed=8
        ))
        
        entity.add_component(TagComponent(
            tags=["enemy", f"enemy_{enemy_type}", "character"]
        ))
        
        for component_type in entity.component_types:
            target_world.entities.register_component(entity, component_type)
            
        return entity
        
    def create_item_entity(self, x: float, y: float, item_type: str,
                          world: Optional[World] = None) -> Entity:
        target_world = world or self._world
        if not target_world:
            raise ValueError("No world specified")
            
        entity = target_world.create_entity()
        
        entity.add_component(TransformComponent(
            x=x, y=y, width=20, height=20
        ))
        
        entity.add_component(PhysicsComponent(
            velocity_x=0.0,
            velocity_y=0.0,
            gravity_scale=1.0 if item_type in [MUSHROOM, FIRE_FLOWER] else 0.0,
            friction=1.0,
            bounciness=0.0,
            mass=0.5,
            is_kinematic=False,
            is_trigger=True
        ))
        
        color = YELLOW if item_type == COIN else (
            RED if item_type == MUSHROOM else (
                ORANGE if item_type == FIRE_FLOWER else GREEN
            )
        )
        
        entity.add_component(RenderComponent(
            image=self.create_image(20, 20, color),
            color=color,
            visible=True,
            layer=0
        ))
        
        entity.add_component(TagComponent(
            tags=["item", f"item_{item_type}", "collectible"]
        ))
        
        for component_type in entity.component_types:
            target_world.entities.register_component(entity, component_type)
            
        return entity
        
    def create_particle_entity(self, x: float, y: float, 
                                color: Tuple[int, int, int],
                                lifetime: int = 30,
                                velocity_x: float = 0.0,
                                velocity_y: float = 0.0,
                                world: Optional[World] = None) -> Entity:
        target_world = world or self._world
        if not target_world:
            raise ValueError("No world specified")
            
        entity = target_world.create_entity()
        
        entity.add_component(TransformComponent(
            x=x, y=y, width=4, height=4
        ))
        
        entity.add_component(PhysicsComponent(
            velocity_x=velocity_x,
            velocity_y=velocity_y,
            gravity_scale=0.1,
            friction=0.95,
            bounciness=0.0,
            mass=0.1,
            is_kinematic=False,
            is_trigger=True
        ))
        
        entity.add_component(RenderComponent(
            image=self.create_image(4, 4, color),
            color=color,
            visible=True,
            layer=10
        ))
        
        entity.add_component(TagComponent(
            tags=["particle", "visual", "temporary"]
        ))
        
        for component_type in entity.component_types:
            target_world.entities.register_component(entity, component_type)
            
        return entity
