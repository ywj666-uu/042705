import pygame
from settings import *
from player import Player
from level import Level, create_sample_level
from enemy import Enemy
from items import Item
from game_manager import GameManager
from physics import FixedTimestepLoop, FloatReducer
from particles import ParticleSystem, ParticleType
from time_rewind import TimeRewindManager
from sound_synthesizer import get_synthesizer, SoundType


class Game:
    def __init__(self):
        pygame.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        
        self.clock = pygame.time.Clock()
        
        self.game_manager = GameManager()
        
        self.player = None
        self.level = None
        self.enemies = None
        self.items = None
        
        self.physics_loop = FixedTimestepLoop()
        
        self.particle_system = ParticleSystem()
        self.synthesizer = get_synthesizer()
        self.time_rewind_manager = None
        
        self._player_jumping_prev = False
        self._player_on_ground_prev = False
        self._player_skidding_prev = False
        
        self.running = True
        
    def init_game(self):
        self.level = create_sample_level()
        self.player = Player(100, 400)
        
        self.enemies = pygame.sprite.Group()
        self.enemies.add(Enemy(300, 480, GOOMBA))
        self.enemies.add(Enemy(500, 480, GOOMBA))
        self.enemies.add(Enemy(700, 470, KOOPA))
        
        self.items = pygame.sprite.Group()
        
        self.time_rewind_manager = TimeRewindManager(self)
        
        self._player_jumping_prev = False
        self._player_on_ground_prev = False
        self._player_skidding_prev = False
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
    def get_keys(self):
        return pygame.key.get_pressed()
    
    def handle_input(self, keys):
        self.game_manager.handle_input(keys)
        
        if keys[REWIND_KEY] and self.time_rewind_manager:
            if self.time_rewind_manager.can_rewind():
                if not self.time_rewind_manager.is_rewinding():
                    self.time_rewind_manager.start_rewind()
                    self.synthesizer.play_rewind()
        else:
            if self.time_rewind_manager and self.time_rewind_manager.is_rewinding():
                self.time_rewind_manager.stop_rewind()
                
    def _handle_particle_effects(self):
        if self.player is None:
            return
            
        if not self._player_jumping_prev and self.player.is_jumping:
            self.particle_system.emit_jump_trail(
                self.player.rect.centerx,
                self.player.rect.bottom
            )
            self.synthesizer.play_jump()
            
        if not self._player_on_ground_prev and self.player.on_ground:
            self.particle_system.emit_land_dust(
                self.player.rect.centerx,
                self.player.rect.bottom
            )
            if abs(self.player.velocity_x) > PLAYER_SPEED * 0.5:
                self.synthesizer.play_land()
                
        if not self._player_skidding_prev and self.player.is_skidding():
            self.particle_system.emit_impact(
                self.player.rect.centerx,
                self.player.rect.bottom,
                color=(255, 150, 50)
            )
            
        self._player_jumping_prev = self.player.is_jumping
        self._player_on_ground_prev = self.player.on_ground
        self._player_skidding_prev = self.player.is_skidding()
        
    def physics_update(self):
        if self.player is None:
            return
            
        if self.game_manager.game_state != PLAYING:
            return
            
        if self.time_rewind_manager and self.time_rewind_manager.is_rewinding():
            self.time_rewind_manager.update()
            return
            
        keys = self.get_keys()
        
        if not self.player.is_dead:
            if self.player.is_invincible:
                self.player.invincible_timer -= 1
                if self.player.invincible_timer <= 0:
                    self.player.is_invincible = False
                    
        self.player.handle_input(keys)
        self.player.apply_inertia()
        self.player.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
        self.player.handle_animation()
        self.player.update_image()
        
        if not self.player.is_dead:
            collision_result = self.player.check_collisions(self.level)
            self.player._check_landing()
            
            y_collision = collision_result.get("y_collision")
            if y_collision and y_collision.tile is not None:
                tile = y_collision.tile
                if hasattr(tile, 'bounce_multiplier') and tile.bounce_multiplier > 1.0:
                    self.synthesizer.play_bounce()
                    self.particle_system.emit_impact(
                        self.player.rect.centerx,
                        self.player.rect.bottom,
                        color=(255, 100, 150)
                    )
                    
                if tile.type == DESTRUCTIBLE_BRICK:
                    if hasattr(tile, 'is_destroyed') and tile.is_destroyed():
                        self.synthesizer.play_break()
                        self.particle_system.emit_brick_debris(
                            tile.rect.centerx,
                            tile.rect.centery,
                            color=ORANGE
                        )
        else:
            self.player.apply_gravity(PLAYER_GRAVITY, PLAYER_MAX_FALL_SPEED)
            self.player._apply_displacement_y()
            
        self.level.update(self.player)
        
        for enemy in self.enemies:
            if not enemy.is_dead or enemy.is_shell:
                enemy.update(self.level)
                
        for item in self.items:
            if not item.is_collected:
                item.update(self.level)
                
        self.particle_system.update()
        
        self.check_player_enemy_collisions()
        self.check_player_item_collisions()
        self.check_enemy_enemy_collisions()
        self.check_block_hits()
        
        if self.time_rewind_manager:
            self.time_rewind_manager.update()
            
        self._handle_particle_effects()
        
        if self.player.rect.y > SCREEN_HEIGHT + SCREEN_BOUNDS_MARGIN:
            self.player.die()
            self.game_manager.lose_life()
            self.synthesizer.play_death()
            self.particle_system.emit_death(
                self.player.rect.centerx,
                self.player.rect.centery
            )
            
        if self.player.is_dead and self.game_manager.lives > 0:
            self.reset_level()
            
    def game_state_update(self):
        if self.player is None and self.game_manager.game_state == PLAYING:
            self.init_game()
            
        self.game_manager.update()
        
    def check_player_enemy_collisions(self):
        for enemy in self.enemies:
            if enemy.is_dead:
                continue
                
            if pygame.sprite.collide_rect(self.player, enemy):
                if enemy.collide_with_player(self.player):
                    self.game_manager.add_score(100)
                    self.synthesizer.play_stomp()
                    self.particle_system.emit_impact(
                        enemy.rect.centerx,
                        enemy.rect.top,
                        color=YELLOW
                    )
                else:
                    if self.player.is_dead:
                        self.game_manager.lose_life()
                        self.synthesizer.play_death()
                        self.particle_system.emit_death(
                            self.player.rect.centerx,
                            self.player.rect.centery
                        )
                    else:
                        self.synthesizer.play_hit()
                        
    def check_player_item_collisions(self):
        collected_items = pygame.sprite.spritecollide(self.player, self.items, False)
        
        for item in collected_items:
            if not item.is_collected:
                item_type = item.collect(self.player)
                
                if item_type == COIN:
                    self.game_manager.add_coin()
                    self.synthesizer.play_coin()
                    self.particle_system.emit_coin_sparkle(
                        self.player.rect.centerx,
                        self.player.rect.centery
                    )
                elif item_type in [MUSHROOM, FIRE_FLOWER, STAR]:
                    self.game_manager.add_score(1000)
                    self.synthesizer.play_powerup()
                    self.particle_system.emit_powerup_sparkle(
                        self.player.rect.centerx,
                        self.player.rect.centery
                    )
                    
    def check_enemy_enemy_collisions(self):
        for enemy in self.enemies:
            if enemy.is_shell and enemy.shell_velocity != 0:
                for other_enemy in self.enemies:
                    if other_enemy != enemy and not other_enemy.is_dead:
                        if pygame.sprite.collide_rect(enemy, other_enemy):
                            other_enemy.is_dead = True
                            self.game_manager.add_score(500)
                            self.synthesizer.play_stomp()
                            
    def check_block_hits(self):
        for tile in self.level.question_blocks:
            if tile.is_hit and not tile.is_empty and tile.content:
                item_x = tile.rect.x
                item_y = tile.rect.y - ITEM_SPAWN_OFFSET
                
                if tile.content == COIN:
                    self.game_manager.add_coin()
                    self.synthesizer.play_coin()
                    self.particle_system.emit_coin_sparkle(
                        tile.rect.centerx,
                        tile.rect.centery
                    )
                elif tile.content == MUSHROOM:
                    mushroom = Item(item_x, item_y, MUSHROOM)
                    self.items.add(mushroom)
                elif tile.content == FIRE_FLOWER:
                    fire_flower = Item(item_x, item_y, FIRE_FLOWER)
                    self.items.add(fire_flower)
                    
                tile.is_empty = True
                
    def reset_level(self):
        self.player = Player(100, 400)
        self.enemies.empty()
        self.items.empty()
        self.particle_system.clear()
        
        self.enemies.add(Enemy(300, 480, GOOMBA))
        self.enemies.add(Enemy(500, 480, GOOMBA))
        self.enemies.add(Enemy(700, 470, KOOPA))
        
        if self.time_rewind_manager:
            self.time_rewind_manager = TimeRewindManager(self)
            
    def render(self):
        if self.game_manager.game_state == MENU:
            self.screen.fill(BLACK)
            self.game_manager.render_menu(self.screen)
            
            if hasattr(self.game_manager, 'font'):
                hint_text = self.game_manager.font.render(
                    "Press R to rewind time", True, (150, 150, 255)
                )
                hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
                self.screen.blit(hint_text, hint_rect)
                
        elif self.game_manager.game_state == PLAYING or self.game_manager.game_state == PAUSED:
            self.level.draw(self.screen, self.player)
            
            for enemy in self.enemies:
                screen_x = FloatReducer.reduce(enemy.rect.x - self.level.camera_x)
                screen_y = FloatReducer.reduce(enemy.rect.y - self.level.camera_y)
                
                if (screen_x > -SCREEN_BOUNDS_MARGIN and screen_x < SCREEN_WIDTH + SCREEN_BOUNDS_MARGIN and
                    screen_y > -SCREEN_BOUNDS_MARGIN and screen_y < SCREEN_HEIGHT + SCREEN_BOUNDS_MARGIN):
                    self.screen.blit(enemy.image, (int(screen_x), int(screen_y)))
                    
            for item in self.items:
                screen_x = FloatReducer.reduce(item.rect.x - self.level.camera_x)
                screen_y = FloatReducer.reduce(item.rect.y - self.level.camera_y)
                
                if (screen_x > -SCREEN_BOUNDS_MARGIN and screen_x < SCREEN_WIDTH + SCREEN_BOUNDS_MARGIN and
                    screen_y > -SCREEN_BOUNDS_MARGIN and screen_y < SCREEN_HEIGHT + SCREEN_BOUNDS_MARGIN):
                    self.screen.blit(item.image, (int(screen_x), int(screen_y)))
                    
            self.particle_system.draw(self.screen, self.level.camera_x, self.level.camera_y)
            
            self.game_manager.render_hud(self.screen)
            
            if self.time_rewind_manager:
                self.time_rewind_manager.draw_rewind_overlay(self.screen)
                
                if hasattr(self.game_manager, 'font'):
                    buffer_size = self.time_rewind_manager.get_buffer_size()
                    rewind_text = self.game_manager.font.render(
                        f"Time Buffer: {buffer_size}/{REWIND_MAX_FRAMES}", True, (100, 200, 100)
                    )
                    self.screen.blit(rewind_text, (20, 80))
                    
                    if self.time_rewind_manager.is_rewinding():
                        rewind_hint = self.game_manager.font.render(
                            "REWINDING... (Release R to stop)", True, (255, 255, 100)
                        )
                        rewind_hint_rect = rewind_hint.get_rect(center=(SCREEN_WIDTH // 2, 100))
                        self.screen.blit(rewind_hint, rewind_hint_rect)
                        
            if INERTIA_ENABLED and hasattr(self.game_manager, 'font'):
                inertia_text = self.game_manager.font.render(
                    "Inertia: ON", True, (150, 255, 150)
                )
                self.screen.blit(inertia_text, (SCREEN_WIDTH - 150, 50))
                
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
        while self.running:
            current_time = pygame.time.get_ticks() / 1000.0
            
            self.handle_events()
            
            keys = self.get_keys()
            self.handle_input(keys)
            
            self.physics_loop.start_frame(current_time)
            
            steps_taken = self.physics_loop.step_physics(self.physics_update)
            
            self.game_state_update()
            
            self.render()
            
            self.clock.tick(FPS)
            
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
