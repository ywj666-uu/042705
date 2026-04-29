import pygame
import random
import sys
from typing import Dict, Any, Optional, List, Tuple

from settings import *
from game_manager import GameManager
from physics import FixedTimestepLoop

from ecs import World, EventBus, EventType
from ecs.component import (
    TransformComponent,
    PhysicsComponent,
    InputComponent,
    PlayerComponent,
    EnemyComponent,
)
from ecs.event_bus import (
    PlayerJumpEvent,
    PlayerLandEvent,
    PlayerDeathEvent,
    EnemyDefeatEvent,
    CoinCollectEvent,
    PowerupCollectEvent,
    TileDestroyEvent,
    ZoneEnterEvent,
)

from systems import (
    InputSystem,
    PhysicsSystem,
    RenderSystem,
    AISystem,
    AnimationSystem,
    LifetimeSystem,
    PlayerControlSystem,
    EnemySystem,
    CollisionSystem,
)

from services import (
    SoundService,
    ParticleService,
    ProcGenService,
    LevelService,
    InputService,
)

from entity_factory import EntityFactory
from level import Level, create_sample_level, create_procedural_level, ProceduralLevel


class ECSGame:
    def __init__(self, use_procedural: bool = True, seed: Optional[int] = None):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(f"{TITLE} - ECS Mode")
        
        self.clock = pygame.time.Clock()
        
        self.use_procedural = use_procedural
        self.game_seed = seed if seed is not None else random.randint(0, 1000000)
        
        self.game_manager = GameManager()
        self.physics_loop = FixedTimestepLoop()
        
        self.world: Optional[World] = None
        self.event_bus: Optional[EventBus] = None
        
        self.sound_service: Optional[SoundService] = None
        self.particle_service: Optional[ParticleService] = None
        self.procgen_service: Optional[ProcGenService] = None
        self.level_service: Optional[LevelService] = None
        self.input_service: Optional[InputService] = None
        
        self.entity_factory: Optional[EntityFactory] = None
        
        self.player_entity_id: Optional[str] = None
        self.enemy_entity_ids: List[str] = []
        
        self.current_level: Optional[Level] = None
        self.level_tiles: List[Any] = []
        
        self.running = True
        
    def initialize(self):
        self.world = World()
        self.event_bus = EventBus()
        
        self.sound_service = SoundService()
        self.particle_service = ParticleService()
        self.procgen_service = ProcGenService(self.game_seed)
        self.level_service = LevelService()
        self.input_service = InputService()
        
        self.sound_service.initialize()
        self.particle_service.initialize()
        self.procgen_service.initialize()
        self.level_service.initialize()
        self.input_service.initialize()
        
        self.entity_factory = EntityFactory(self.world)
        
        self._setup_systems()
        self._setup_event_listeners()
        
        self.world.initialize()
        
        self._load_level()
        
        self._create_player()
        self._create_enemies()
        
    def _setup_systems(self):
        if not self.world:
            return
            
        input_system = InputSystem(self.input_service)
        player_control_system = PlayerControlSystem(self.sound_service, self.particle_service)
        physics_system = PhysicsSystem()
        collision_system = CollisionSystem(self.sound_service, self.particle_service)
        ai_system = AISystem(self.sound_service, self.particle_service)
        enemy_system = EnemySystem()
        animation_system = AnimationSystem()
        lifetime_system = LifetimeSystem()
        render_system = RenderSystem()
        
        self.world.add_system(input_system)
        self.world.add_system(player_control_system)
        self.world.add_system(physics_system)
        self.world.add_system(collision_system)
        self.world.add_system(ai_system)
        self.world.add_system(enemy_system)
        self.world.add_system(animation_system)
        self.world.add_system(lifetime_system)
        self.world.add_system(render_system)
        
    def _setup_event_listeners(self):
        if not self.event_bus:
            return
            
        self.event_bus.subscribe(PlayerJumpEvent, self._on_player_jump)
        self.event_bus.subscribe(PlayerLandEvent, self._on_player_land)
        self.event_bus.subscribe(PlayerDeathEvent, self._on_player_death)
        self.event_bus.subscribe(EnemyDefeatEvent, self._on_enemy_defeat)
        self.event_bus.subscribe(CoinCollectEvent, self._on_coin_collect)
        self.event_bus.subscribe(PowerupCollectEvent, self._on_powerup_collect)
        self.event_bus.subscribe(TileDestroyEvent, self._on_tile_destroy)
        self.event_bus.subscribe(ZoneEnterEvent, self._on_zone_enter)
        
    def _load_level(self):
        if not self.level_service:
            return
            
        if self.use_procedural and self.procgen_service:
            self.current_level = create_procedural_level(
                seed=self.game_seed,
                world_state_manager=self.procgen_service.get_world_state(),
                difficulty_ai=self.procgen_service.get_difficulty_ai(),
                width=150,
                height=15,
                tile_size=40
            )
        else:
            self.current_level = create_sample_level()
            
        self.level_service.load_level(self.current_level)
        
        self._gather_level_tiles()
        
    def _gather_level_tiles(self):
        self.level_tiles = []
        
        if not self.current_level:
            return
            
        if hasattr(self.current_level, 'tiles'):
            for tile in self.current_level.tiles:
                self.level_tiles.append(tile)
                
        if hasattr(self.current_level, 'bricks'):
            for tile in self.current_level.bricks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
        if hasattr(self.current_level, 'question_blocks'):
            for tile in self.current_level.question_blocks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
        if hasattr(self.current_level, 'bouncy_blocks'):
            for tile in self.current_level.bouncy_blocks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
        if hasattr(self.current_level, 'ice_blocks'):
            for tile in self.current_level.ice_blocks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
        if hasattr(self.current_level, 'spring_blocks'):
            for tile in self.current_level.spring_blocks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
        if hasattr(self.current_level, 'destructible_blocks'):
            for tile in self.current_level.destructible_blocks:
                if tile not in self.level_tiles:
                    self.level_tiles.append(tile)
                    
    def _create_player(self):
        if not self.world or not self.entity_factory:
            return
            
        player_start_x = 100.0
        player_start_y = 400.0
        
        if self.current_level and hasattr(self.current_level, 'get_player_start'):
            start_pos = self.current_level.get_player_start()
            if start_pos:
                player_start_x = float(start_pos[0])
                player_start_y = float(start_pos[1] - 100)
                
        player_entity = self.entity_factory.create_player_entity(player_start_x, player_start_y)
        self.player_entity_id = player_entity.entity_id
        
        input_system = self.world.get_system(InputSystem)
        if input_system:
            input_system.register_player_entity(player_entity)
            
        collision_system = self.world.get_system(CollisionSystem)
        if collision_system:
            collision_system.set_player_entity(player_entity.entity_id)
            
    def _create_enemies(self):
        if not self.world or not self.entity_factory:
            return
            
        self.enemy_entity_ids.clear()
        
        if self.current_level and hasattr(self.current_level, 'get_enemy_placements'):
            placements = self.current_level.get_enemy_placements()
            tile_size = getattr(self.current_level, 'tile_size', 40)
            
            for placement in placements:
                x = placement.x * tile_size
                y = placement.y * tile_size
                enemy_type = placement.enemy_type
                
                enemy_entity = self.entity_factory.create_enemy_entity(float(x), float(y), enemy_type)
                self.enemy_entity_ids.append(enemy_entity.entity_id)
                
                collision_system = self.world.get_system(CollisionSystem)
                if collision_system:
                    collision_system.add_enemy_entity(enemy_entity.entity_id)
                    
                enemy_system = self.world.get_system(EnemySystem)
                if enemy_system:
                    enemy_system.add_enemy_entity(enemy_entity.entity_id)
                    
        else:
            for i, (x, y, enemy_type) in enumerate([
                (300.0, 480.0, GOOMBA),
                (500.0, 480.0, GOOMBA),
                (700.0, 470.0, KOOPA),
            ]):
                enemy_entity = self.entity_factory.create_enemy_entity(x, y, enemy_type)
                self.enemy_entity_ids.append(enemy_entity.entity_id)
                
                collision_system = self.world.get_system(CollisionSystem)
                if collision_system:
                    collision_system.add_enemy_entity(enemy_entity.entity_id)
                    
                enemy_system = self.world.get_system(EnemySystem)
                if enemy_system:
                    enemy_system.add_enemy_entity(enemy_entity.entity_id)
                    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
    def _on_player_jump(self, event: PlayerJumpEvent):
        if self.game_manager:
            pass
            
    def _on_player_land(self, event: PlayerLandEvent):
        pass
        
    def _on_player_death(self, event: PlayerDeathEvent):
        if self.game_manager:
            self.game_manager.lose_life()
            
    def _on_enemy_defeat(self, event: EnemyDefeatEvent):
        if self.game_manager:
            self.game_manager.add_score(event.score)
            
    def _on_coin_collect(self, event: CoinCollectEvent):
        if self.game_manager:
            self.game_manager.add_coin()
            
    def _on_powerup_collect(self, event: PowerupCollectEvent):
        if self.game_manager:
            self.game_manager.add_score(event.score)
            
    def _on_tile_destroy(self, event: TileDestroyEvent):
        if self.current_level and hasattr(self.current_level, 'record_tile_destruction'):
            for tile in self.level_tiles:
                if hasattr(tile, 'rect'):
                    tile_grid_x = tile.rect.x // getattr(self.current_level, 'tile_size', 40)
                    tile_grid_y = tile.rect.y // getattr(self.current_level, 'tile_size', 40)
                    
                    if tile_grid_x == event.grid_x and tile_grid_y == event.grid_y:
                        self.current_level.record_tile_destruction(tile)
                        break
                        
    def _on_zone_enter(self, event: ZoneEnterEvent):
        pass
        
    def physics_update(self):
        if not self.world:
            return
            
        if self.game_manager.game_state != PLAYING:
            return
            
        self.world.update(1.0)
        
        if self.current_level:
            player_entity = self.world.get_entity(self.player_entity_id) if self.player_entity_id else None
            if player_entity:
                transform = player_entity.get_component(TransformComponent)
                if transform:
                    if hasattr(self.current_level, 'update_camera'):
                        class MockPlayer:
                            def __init__(self, rect):
                                self.rect = rect
                                
                        mock_rect = pygame.Rect(int(transform.x), int(transform.y), 
                                               int(transform.width), int(transform.height))
                        mock_player = MockPlayer(mock_rect)
                        self.current_level.update_camera(mock_player)
                        
        if self.particle_service:
            self.particle_service.update(1.0)
            
    def game_state_update(self):
        self.game_manager.update()
        
    def render(self):
        if not self.world:
            return
            
        if self.game_manager.game_state == MENU:
            self.screen.fill(BLACK)
            self.game_manager.render_menu(self.screen)
            
            if hasattr(self.game_manager, 'font'):
                mode_text = "ECS ARCHITECTURE MODE"
                mode_color = (100, 255, 200)
                mode_display = self.game_manager.font.render(mode_text, True, mode_color)
                mode_rect = mode_display.get_rect(center=(SCREEN_WIDTH // 2, 100))
                self.screen.blit(mode_display, mode_rect)
                
                seed_text = self.game_manager.font.render(
                    f"Seed: {self.game_seed}", True, (200, 200, 200)
                )
                self.screen.blit(seed_text, (20, 20))
                
        elif self.game_manager.game_state == PLAYING or self.game_manager.game_state == PAUSED:
            if self.current_level:
                player_entity = self.world.get_entity(self.player_entity_id) if self.player_entity_id else None
                if player_entity:
                    transform = player_entity.get_component(TransformComponent)
                    if transform:
                        class MockPlayer:
                            def __init__(self, rect):
                                self.rect = rect
                                
                        mock_rect = pygame.Rect(int(transform.x), int(transform.y), 
                                               int(transform.width), int(transform.height))
                        mock_player = MockPlayer(mock_rect)
                        self.current_level.draw(self.screen, mock_player)
                        
            if self.particle_service and self.current_level:
                camera_x = getattr(self.current_level, 'camera_x', 0)
                camera_y = getattr(self.current_level, 'camera_y', 0)
                self.particle_service.render_all(self.screen, (int(camera_x), int(camera_y)))
                
            render_system = self.world.get_system(RenderSystem)
            if render_system and self.current_level:
                camera_x = getattr(self.current_level, 'camera_x', 0)
                camera_y = getattr(self.current_level, 'camera_y', 0)
                render_system.render(self.screen, (int(camera_x), int(camera_y)))
                
            self.game_manager.render_hud(self.screen)
            
            if self.game_manager.game_state == PAUSED:
                self.game_manager.render_paused(self.screen)
                
        elif self.game_manager.game_state == GAME_OVER:
            self.screen.fill(BLACK)
            self.game_manager.render_game_over(self.screen)
            
        elif self.game_manager.game_state == LEVEL_COMPLETE:
            self.screen.fill(BLACK)
            self.game_manager.render_level_complete(self.screen)
            
        pygame.display.flip()
        
    def run(self):
        self.initialize()
        
        while self.running:
            current_time = pygame.time.get_ticks() / 1000.0
            
            self.handle_events()
            
            self.physics_loop.start_frame(current_time)
            
            steps_taken = self.physics_loop.step_physics(self.physics_update)
            
            self.game_state_update()
            
            self.render()
            
            self.clock.tick(FPS)
            
        if self.world:
            self.world.cleanup()
            
        pygame.quit()


def run_ecs():
    import sys
    use_procedural = True
    seed = None
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--classic":
            use_procedural = False
        elif sys.argv[1].isdigit():
            seed = int(sys.argv[1])
            
    game = ECSGame(use_procedural=use_procedural, seed=seed)
    game.run()


if __name__ == "__main__":
    run_ecs()
