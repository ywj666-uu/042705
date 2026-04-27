import pygame
from settings import *
from player import Player
from level import Level, create_sample_level
from enemy import Enemy
from items import Item
from game_manager import GameManager


class Game:
    def __init__(self):
        # 初始化pygame
        pygame.init()
        
        # 设置游戏窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        
        # 设置游戏时钟
        self.clock = pygame.time.Clock()
        
        # 初始化游戏管理器
        self.game_manager = GameManager()
        
        # 游戏对象
        self.player = None
        self.level = None
        self.enemies = None
        self.items = None
        
        # 游戏状态
        self.running = True
        
    def init_game(self):
        # 初始化关卡
        self.level = create_sample_level()
        
        # 初始化玩家
        self.player = Player(100, 400)
        
        # 初始化敌人群组
        self.enemies = pygame.sprite.Group()
        # 添加一些测试敌人
        self.enemies.add(Enemy(300, 480, GOOMBA))
        self.enemies.add(Enemy(500, 480, GOOMBA))
        self.enemies.add(Enemy(700, 470, KOOPA))
        
        # 初始化道具群组
        self.items = pygame.sprite.Group()
        
    def handle_events(self):
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
    def update(self):
        # 获取键盘输入
        keys = pygame.key.get_pressed()
        
        # 更新游戏管理器
        self.game_manager.handle_input(keys)
        
        if self.game_manager.game_state == PLAYING:
            # 更新玩家
            self.player.update(keys, self.level)
            
            # 更新关卡
            self.level.update(self.player)
            
            # 更新敌人
            for enemy in self.enemies:
                enemy.update(self.level)
                
            # 更新道具
            for item in self.items:
                item.update(self.level)
                
            # 检测玩家与敌人的碰撞
            self.check_player_enemy_collisions()
            
            # 检测玩家与道具的碰撞
            self.check_player_item_collisions()
            
            # 检测敌人与敌人的碰撞（比如龟壳碰撞其他敌人）
            self.check_enemy_enemy_collisions()
            
            # 检测顶砖块后道具的生成
            self.check_block_hits()
            
            # 检测玩家是否掉出屏幕
            if self.player.rect.y > SCREEN_HEIGHT + SCREEN_BOUNDS_MARGIN:
                self.player.die()
                self.game_manager.lose_life()
                
            # 如果玩家死亡，重置游戏
            if self.player.is_dead and self.game_manager.lives > 0:
                self.reset_level()
                
        # 更新游戏管理器
        self.game_manager.update()
        
    def check_player_enemy_collisions(self):
        # 检测玩家与敌人的碰撞
        for enemy in self.enemies:
            if enemy.is_dead:
                continue
                
            if pygame.sprite.collide_rect(self.player, enemy):
                # 调用敌人的碰撞处理方法
                if enemy.collide_with_player(self.player):
                    # 成功踩踏敌人
                    self.game_manager.add_score(100)
                    # 播放踩踏音效
                else:
                    # 玩家受到伤害
                    if self.player.is_dead:
                        self.game_manager.lose_life()
                        
    def check_player_item_collisions(self):
        # 检测玩家与道具的碰撞
        collected_items = pygame.sprite.spritecollide(self.player, self.items, False)
        
        for item in collected_items:
            if not item.is_collected:
                item_type = item.collect(self.player)
                
                if item_type == COIN:
                    self.game_manager.add_coin()
                elif item_type in [MUSHROOM, FIRE_FLOWER, STAR]:
                    self.game_manager.add_score(1000)
                    
    def check_enemy_enemy_collisions(self):
        # 检测敌人之间的碰撞（主要是龟壳碰撞其他敌人）
        for enemy in self.enemies:
            if enemy.is_shell and enemy.shell_velocity != 0:
                # 检测移动的龟壳是否碰撞到其他敌人
                for other_enemy in self.enemies:
                    if other_enemy != enemy and not other_enemy.is_dead:
                        if pygame.sprite.collide_rect(enemy, other_enemy):
                            other_enemy.is_dead = True
                            self.game_manager.add_score(500)
                            
    def check_block_hits(self):
        # 检测玩家是否顶了砖块，生成道具
        for tile in self.level.question_blocks:
            if tile.is_hit and not tile.is_empty and tile.content:
                # 生成道具
                item_x = tile.rect.x
                item_y = tile.rect.y - ITEM_SPAWN_OFFSET
                
                if tile.content == COIN:
                    # 金币直接加分
                    self.game_manager.add_coin()
                elif tile.content == MUSHROOM:
                    # 生成蘑菇
                    mushroom = Item(item_x, item_y, MUSHROOM)
                    self.items.add(mushroom)
                elif tile.content == FIRE_FLOWER:
                    # 生成火焰花
                    fire_flower = Item(item_x, item_y, FIRE_FLOWER)
                    self.items.add(fire_flower)
                    
                # 标记砖块为空
                tile.is_empty = True
                
    def reset_level(self):
        # 重置关卡
        self.player = Player(100, 400)
        self.enemies.empty()
        self.items.empty()
        
        # 重新添加敌人
        self.enemies.add(Enemy(300, 480, GOOMBA))
        self.enemies.add(Enemy(500, 480, GOOMBA))
        self.enemies.add(Enemy(700, 470, KOOPA))
        
    def render(self):
        # 渲染游戏画面
        if self.game_manager.game_state == MENU:
            # 渲染菜单
            self.screen.fill(BLACK)
            self.game_manager.render_menu(self.screen)
            
        elif self.game_manager.game_state == PLAYING or self.game_manager.game_state == PAUSED:
            # 渲染游戏世界
            self.level.draw(self.screen, self.player)
            
            # 渲染敌人（应用摄像机偏移）
            for enemy in self.enemies:
                screen_x = enemy.rect.x - self.level.camera_x
                screen_y = enemy.rect.y - self.level.camera_y
                
                # 只渲染屏幕可见范围内的敌人
                if (screen_x > -50 and screen_x < SCREEN_WIDTH + 50 and
                    screen_y > -50 and screen_y < SCREEN_HEIGHT + 50):
                    self.screen.blit(enemy.image, (screen_x, screen_y))
                    
            # 渲染道具（应用摄像机偏移）
            for item in self.items:
                screen_x = item.rect.x - self.level.camera_x
                screen_y = item.rect.y - self.level.camera_y
                
                # 只渲染屏幕可见范围内的道具
                if (screen_x > -50 and screen_x < SCREEN_WIDTH + 50 and
                    screen_y > -50 and screen_y < SCREEN_HEIGHT + 50):
                    self.screen.blit(item.image, (screen_x, screen_y))
                    
            # 渲染HUD
            self.game_manager.render_hud(self.screen)
            
            # 如果是暂停状态，渲染暂停界面
            if self.game_manager.game_state == PAUSED:
                self.game_manager.render_paused(self.screen)
                
        elif self.game_manager.game_state == GAME_OVER:
            # 渲染游戏结束界面
            self.screen.fill(BLACK)
            self.game_manager.render_game_over(self.screen)
            
        elif self.game_manager.game_state == LEVEL_COMPLETE:
            # 渲染关卡完成界面
            self.screen.fill(BLACK)
            self.game_manager.render_level_complete(self.screen)
            
        # 更新显示
        pygame.display.flip()
        
    def run(self):
        # 游戏主循环
        while self.running:
            # 控制帧率
            self.clock.tick(FPS)
            
            # 处理事件
            self.handle_events()
            
            # 如果游戏刚开始，初始化游戏
            if self.player is None and self.game_manager.game_state == PLAYING:
                self.init_game()
                
            # 更新游戏
            self.update()
            
            # 渲染游戏
            self.render()
            
        # 退出pygame
        pygame.quit()
        

if __name__ == "__main__":
    game = Game()
    game.run()
