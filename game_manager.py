import pygame
from settings import *


class GameManager:
    def __init__(self):
        self.game_state = MENU
        
        self.score = 0
        self.lives = 3
        self.coins = 0
        self.time = 300  # 关卡时间限制（秒）
        self.time_counter = 0
        
        self.world = "1-1"
        
        # 字体设置
        self.font = None
        self.large_font = None
        
        # 音效管理
        self.sounds = {}
        self.music_playing = False
        
        self.init_fonts()
        # self.init_sounds()  # 暂时注释，避免没有音效文件时出错
        
    def init_fonts(self):
        # 尝试使用系统字体
        try:
            self.font = pygame.font.SysFont("Arial", 24)
            self.large_font = pygame.font.SysFont("Arial", 48)
        except:
            # 如果系统字体不可用，使用默认字体
            self.font = pygame.font.Font(None, 24)
            self.large_font = pygame.font.Font(None, 48)
            
    def init_sounds(self):
        # 这里可以添加音效文件的加载
        # 由于没有实际的音效文件，我们暂时跳过
        pass
        
    def play_sound(self, sound_name):
        if sound_name in self.sounds:
            self.sounds[sound_name].play()
            
    def start_game(self):
        self.game_state = PLAYING
        self.reset_level()
        
    def reset_level(self):
        self.time = 300
        self.time_counter = 0
        
    def update(self):
        if self.game_state == PLAYING:
            self.time_counter += 1
            if self.time_counter >= FPS:
                self.time_counter = 0
                self.time -= 1
                
                if self.time <= 0:
                    self.game_over()
                    
    def add_score(self, points):
        self.score += points
        
    def add_coin(self):
        self.coins += 1
        self.score += 200
        
        # 每收集100个金币，增加一条生命
        if self.coins >= 100:
            self.coins = 0
            self.add_life()
            
    def add_life(self):
        self.lives += 1
        # 播放音效
        self.play_sound("life_up")
        
    def lose_life(self):
        self.lives -= 1
        
        if self.lives <= 0:
            self.game_over()
        else:
            # 可以在这里添加重置关卡的逻辑
            pass
            
    def game_over(self):
        self.game_state = GAME_OVER
        
    def level_complete(self):
        self.game_state = LEVEL_COMPLETE
        # 计算时间奖励
        time_bonus = self.time * 50
        self.add_score(time_bonus)
        
    def pause_game(self):
        if self.game_state == PLAYING:
            self.game_state = PAUSED
        elif self.game_state == PAUSED:
            self.game_state = PLAYING
            
    def render_hud(self, screen):
        # 渲染HUD（抬头显示）
        score_text = self.font.render(f"SCORE: {self.score}", True, WHITE)
        lives_text = self.font.render(f"LIVES: {self.lives}", True, WHITE)
        coins_text = self.font.render(f"COINS: {self.coins}", True, WHITE)
        time_text = self.font.render(f"TIME: {self.time}", True, WHITE)
        world_text = self.font.render(f"WORLD: {self.world}", True, WHITE)
        
        # 定位文本
        screen.blit(score_text, (20, 20))
        screen.blit(lives_text, (20, 50))
        screen.blit(coins_text, (200, 20))
        screen.blit(time_text, (400, 20))
        screen.blit(world_text, (600, 20))
        
    def render_menu(self, screen):
        # 渲染菜单界面
        title = self.large_font.render("SUPER MARIO", True, RED)
        instructions = self.font.render("Press SPACE to Start", True, WHITE)
        controls = self.font.render("Arrow Keys to Move, Space to Jump", True, WHITE)
        
        # 定位文本
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        instructions_rect = instructions.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        controls_rect = controls.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        screen.blit(title, title_rect)
        screen.blit(instructions, instructions_rect)
        screen.blit(controls, controls_rect)
        
    def render_game_over(self, screen):
        # 渲染游戏结束界面
        game_over_text = self.large_font.render("GAME OVER", True, RED)
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        restart_text = self.font.render("Press SPACE to Restart", True, WHITE)
        
        # 定位文本
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        screen.blit(game_over_text, game_over_rect)
        screen.blit(score_text, score_rect)
        screen.blit(restart_text, restart_rect)
        
    def render_level_complete(self, screen):
        # 渲染关卡完成界面
        complete_text = self.large_font.render("LEVEL COMPLETE!", True, GREEN)
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        next_level_text = self.font.render("Press SPACE for Next Level", True, WHITE)
        
        # 定位文本
        complete_rect = complete_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        next_level_rect = next_level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        screen.blit(complete_text, complete_rect)
        screen.blit(score_text, score_rect)
        screen.blit(next_level_text, next_level_rect)
        
    def render_paused(self, screen):
        # 渲染暂停界面
        paused_text = self.large_font.render("PAUSED", True, YELLOW)
        resume_text = self.font.render("Press P to Resume", True, WHITE)
        
        # 定位文本
        paused_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        
        screen.blit(paused_text, paused_rect)
        screen.blit(resume_text, resume_rect)
        
    def handle_input(self, keys):
        # 处理游戏状态相关的输入
        if self.game_state == MENU:
            if keys[pygame.K_SPACE]:
                self.start_game()
                
        elif self.game_state == GAME_OVER:
            if keys[pygame.K_SPACE]:
                self.__init__()  # 重置游戏
                
        elif self.game_state == LEVEL_COMPLETE:
            if keys[pygame.K_SPACE]:
                self.game_state = MENU
                
        elif self.game_state == PLAYING or self.game_state == PAUSED:
            if keys[pygame.K_p]:
                self.pause_game()
