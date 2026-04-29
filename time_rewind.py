import pygame
from collections import deque
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from settings import *
from physics import FloatReducer


@dataclass
class FrameState:
    frame_number: int
    
    player_x: float
    player_y: float
    player_vx: float
    player_vy: float
    player_state: str
    player_is_dead: bool
    player_is_invincible: bool
    player_invincible_timer: int
    player_direction: str
    player_is_jumping: bool
    player_physics_state: PhysicsState
    
    camera_x: float
    camera_y: float
    
    score: int
    lives: int
    coins: int
    game_time: int
    
    enemies_data: List[Dict[str, Any]]
    items_data: List[Dict[str, Any]]
    tiles_data: List[Dict[str, Any]]


class TimeRewindManager:
    def __init__(self, game):
        self.game = game
        
        self.state = RewindState.RECORDING
        self.max_frames = REWIND_MAX_FRAMES
        
        self.frame_buffer = deque(maxlen=self.max_frames)
        self.frame_counter = 0
        
        self.rewind_index = 0
        self.rewind_speed = REWIND_SPEED_MULTIPLIER
        
        self.cooldown_timer = 0
        self.is_available = True
        
        self.rewind_surface = None
        self._init_rewind_surface()
        
    def _init_rewind_surface(self):
        self.rewind_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self.rewind_surface.fill(REWIND_COLOR)
        
    def can_rewind(self) -> bool:
        return (self.state == RewindState.RECORDING and 
                self.is_available and 
                len(self.frame_buffer) > 1 and
                self.cooldown_timer <= 0)
    
    def start_rewind(self) -> bool:
        if not self.can_rewind():
            return False
            
        self.state = RewindState.REWINDING
        self.rewind_index = len(self.frame_buffer) - 1
        return True
    
    def stop_rewind(self):
        if self.state == RewindState.REWINDING:
            self.state = RewindState.RECORDING
            self.cooldown_timer = REWIND_COOLDOWN
            self.is_available = False
            
            if self.rewind_index < len(self.frame_buffer) - 1:
                target_frame = self.frame_buffer[self.rewind_index]
                self._restore_frame(target_frame)
                
            self.frame_buffer = deque(list(self.frame_buffer)[:self.rewind_index + 1], maxlen=self.max_frames)
            
    def _capture_player_state(self) -> Dict[str, Any]:
        if self.game.player is None:
            return {}
            
        player = self.game.player
        return {
            'x': FloatReducer.reduce(player._x if hasattr(player, '_x') else float(player.rect.x)),
            'y': FloatReducer.reduce(player._y if hasattr(player, '_y') else float(player.rect.y)),
            'vx': FloatReducer.reduce(player.velocity_x),
            'vy': FloatReducer.reduce(player.velocity_y),
            'state': player.state,
            'is_dead': player.is_dead,
            'is_invincible': player.is_invincible,
            'invincible_timer': getattr(player, 'invincible_timer', 0),
            'direction': player.direction,
            'is_jumping': getattr(player, 'is_jumping', False),
            'physics_state': player.physics_state if hasattr(player, 'physics_state') else PhysicsState.FALLING
        }
    
    def _capture_enemies_state(self) -> List[Dict[str, Any]]:
        if self.game.enemies is None:
            return []
            
        enemies_data = []
        for enemy in self.game.enemies:
            enemies_data.append({
                'x': FloatReducer.reduce(enemy._x if hasattr(enemy, '_x') else float(enemy.rect.x)),
                'y': FloatReducer.reduce(enemy._y if hasattr(enemy, '_y') else float(enemy.rect.y)),
                'vx': FloatReducer.reduce(enemy.velocity_x),
                'vy': FloatReducer.reduce(enemy.velocity_y),
                'type': enemy.type,
                'is_dead': enemy.is_dead,
                'is_shell': getattr(enemy, 'is_shell', False),
                'shell_velocity': getattr(enemy, 'shell_velocity', 0),
                'direction': enemy.direction
            })
        return enemies_data
    
    def _capture_items_state(self) -> List[Dict[str, Any]]:
        if self.game.items is None:
            return []
            
        items_data = []
        for item in self.game.items:
            items_data.append({
                'x': FloatReducer.reduce(item._x if hasattr(item, '_x') else float(item.rect.x)),
                'y': FloatReducer.reduce(item._y if hasattr(item, '_y') else float(item.rect.y)),
                'vx': FloatReducer.reduce(item.velocity_x),
                'vy': FloatReducer.reduce(item.velocity_y),
                'type': item.type,
                'is_collected': item.is_collected,
                'direction': item.direction
            })
        return items_data
    
    def _capture_tiles_state(self) -> List[Dict[str, Any]]:
        if self.game.level is None:
            return []
            
        tiles_data = []
        for tile in self.game.level.question_blocks:
            tiles_data.append({
                'x': tile.rect.x,
                'y': tile.rect.y,
                'type': tile.type,
                'is_hit': tile.is_hit,
                'is_empty': tile.is_empty,
                'content': tile.content
            })
        return tiles_data
    
    def capture_frame(self):
        if self.state != RewindState.RECORDING:
            return
            
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1
            if self.cooldown_timer <= 0:
                self.is_available = True
                
        player_data = self._capture_player_state()
        if not player_data:
            return
            
        frame = FrameState(
            frame_number=self.frame_counter,
            
            player_x=player_data.get('x', 0),
            player_y=player_data.get('y', 0),
            player_vx=player_data.get('vx', 0),
            player_vy=player_data.get('vy', 0),
            player_state=player_data.get('state', PLAYER_STATE_SMALL),
            player_is_dead=player_data.get('is_dead', False),
            player_is_invincible=player_data.get('is_invincible', False),
            player_invincible_timer=player_data.get('invincible_timer', 0),
            player_direction=player_data.get('direction', 'right'),
            player_is_jumping=player_data.get('is_jumping', False),
            player_physics_state=player_data.get('physics_state', PhysicsState.FALLING),
            
            camera_x=getattr(self.game.level, 'camera_x', 0) if self.game.level else 0,
            camera_y=getattr(self.game.level, 'camera_y', 0) if self.game.level else 0,
            
            score=getattr(self.game.game_manager, 'score', 0),
            lives=getattr(self.game.game_manager, 'lives', 3),
            coins=getattr(self.game.game_manager, 'coins', 0),
            game_time=getattr(self.game.game_manager, 'time', 300),
            
            enemies_data=self._capture_enemies_state(),
            items_data=self._capture_items_state(),
            tiles_data=self._capture_tiles_state()
        )
        
        self.frame_buffer.append(frame)
        self.frame_counter += 1
        
    def _restore_frame(self, frame: FrameState):
        if self.game.player is not None:
            self.game.player._x = frame.player_x
            self.game.player._y = frame.player_y
            self.game.player.rect.x = int(frame.player_x)
            self.game.player.rect.y = int(frame.player_y)
            self.game.player.velocity_x = frame.player_vx
            self.game.player.velocity_y = frame.player_vy
            self.game.player.state = frame.player_state
            self.game.player.is_dead = frame.player_is_dead
            self.game.player.is_invincible = frame.player_is_invincible
            self.game.player.invincible_timer = frame.player_invincible_timer
            self.game.player.direction = frame.player_direction
            self.game.player.is_jumping = frame.player_is_jumping
            
            if hasattr(self.game.player, '_physics_state'):
                self.game.player._physics_state = frame.player_physics_state
                
            if frame.player_state == PLAYER_STATE_BIG:
                self.game.player.height = 30
                self.game.player.rect.height = 30
            else:
                self.game.player.height = 20
                self.game.player.rect.height = 20
                
        if self.game.level is not None:
            self.game.level.camera_x = frame.camera_x
            self.game.level.camera_y = frame.camera_y
            
        if self.game.game_manager is not None:
            self.game.game_manager.score = frame.score
            self.game.game_manager.lives = frame.lives
            self.game.game_manager.coins = frame.coins
            self.game.game_manager.time = frame.game_time
            
    def _restore_preview(self, frame: FrameState):
        if self.game.player is not None:
            self.game.player._x = frame.player_x
            self.game.player._y = frame.player_y
            self.game.player.rect.x = int(frame.player_x)
            self.game.player.rect.y = int(frame.player_y)
            self.game.player.direction = frame.player_direction
            
        if self.game.level is not None:
            self.game.level.camera_x = frame.camera_x
            self.game.level.camera_y = frame.camera_y
            
    def update_rewind(self):
        if self.state != RewindState.REWINDING:
            return
            
        for _ in range(self.rewind_speed):
            if self.rewind_index > 0:
                self.rewind_index -= 1
                
                if 0 <= self.rewind_index < len(self.frame_buffer):
                    frame = self.frame_buffer[self.rewind_index]
                    self._restore_preview(frame)
            else:
                self.stop_rewind()
                break
                
    def update(self):
        if self.state == RewindState.RECORDING:
            self.capture_frame()
        elif self.state == RewindState.REWINDING:
            self.update_rewind()
            
    def draw_rewind_overlay(self, screen: pygame.Surface):
        if self.state == RewindState.REWINDING:
            screen.blit(self.rewind_surface, (0, 0))
            
            if hasattr(self.game.game_manager, 'font'):
                rewind_text = self.game.game_manager.font.render("<<< REWINDING >>>", True, WHITE)
                text_rect = rewind_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                screen.blit(rewind_text, text_rect)
                
    def get_rewind_progress(self) -> float:
        if len(self.frame_buffer) == 0:
            return 0.0
        return 1.0 - (self.rewind_index / len(self.frame_buffer)) if self.state == RewindState.REWINDING else 0.0
        
    def is_rewinding(self) -> bool:
        return self.state == RewindState.REWINDING
        
    def get_buffer_size(self) -> int:
        return len(self.frame_buffer)
