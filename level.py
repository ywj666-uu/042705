import pygame
from settings import *
from tile import Tile


class Level:
    def __init__(self, level_data, tile_size):
        self.tile_size = tile_size
        self.level_data = level_data
        self.width = len(level_data[0]) * tile_size
        self.height = len(level_data) * tile_size
        
        self.tiles = pygame.sprite.Group()
        self.pipes = pygame.sprite.Group()
        self.question_blocks = pygame.sprite.Group()
        self.bricks = pygame.sprite.Group()
        
        self.camera_x = 0
        self.camera_y = 0
        self.camera_speed = 0
        
        self.background_color = (135, 206, 235)  # 天空蓝
        
        self.load_level()
        
    def load_level(self):
        for row_index, row in enumerate(self.level_data):
            for col_index, tile in enumerate(row):
                x = col_index * self.tile_size
                y = row_index * self.tile_size
                
                if tile == "G":  # 地面
                    ground_tile = Tile(x, y, self.tile_size, self.tile_size, GROUND)
                    self.tiles.add(ground_tile)
                    
                elif tile == "B":  # 砖块
                    brick = Tile(x, y, self.tile_size, self.tile_size, BRICK)
                    self.tiles.add(brick)
                    self.bricks.add(brick)
                    
                elif tile == "Q":  # 问号块（含金币）
                    question = Tile(x, y, self.tile_size, self.tile_size, QUESTION_BLOCK, content=COIN)
                    self.tiles.add(question)
                    self.question_blocks.add(question)
                    
                elif tile == "M":  # 问号块（含蘑菇）
                    question = Tile(x, y, self.tile_size, self.tile_size, QUESTION_BLOCK, content=MUSHROOM)
                    self.tiles.add(question)
                    self.question_blocks.add(question)
                    
                elif tile == "P":  # 管道
                    # 管道通常是2x2的
                    pipe = Tile(x, y, self.tile_size * 2, self.tile_size * 2, PIPE)
                    self.tiles.add(pipe)
                    self.pipes.add(pipe)
                    
    def update_camera(self, player):
        # 摄像机跟随玩家，但有边界限制
        target_x = player.rect.centerx - SCREEN_WIDTH // 2
        
        # 限制摄像机边界
        if target_x < 0:
            target_x = 0
        elif target_x > self.width - SCREEN_WIDTH:
            target_x = self.width - SCREEN_WIDTH
            
        # 平滑摄像机移动
        self.camera_x += (target_x - self.camera_x) * 0.1
        
    def draw(self, screen, player):
        # 填充背景色
        screen.fill(self.background_color)
        
        # 绘制所有瓦片（应用摄像机偏移）
        for tile in self.tiles:
            # 只绘制屏幕可见范围内的瓦片
            if (tile.rect.right > self.camera_x and 
                tile.rect.left < self.camera_x + SCREEN_WIDTH and
                tile.rect.bottom > self.camera_y and 
                tile.rect.top < self.camera_y + SCREEN_HEIGHT):
                screen.blit(tile.image, (tile.rect.x - self.camera_x, tile.rect.y - self.camera_y))
                
        # 绘制玩家（应用摄像机偏移）
        screen.blit(player.image, (player.rect.x - self.camera_x, player.rect.y - self.camera_y))
        
    def update(self, player):
        # 更新摄像机
        self.update_camera(player)
        
        # 更新所有瓦片（比如问号块的动画）
        for tile in self.tiles:
            tile.update()
            
    def get_visible_tiles(self):
        # 返回屏幕可见范围内的瓦片
        visible_tiles = []
        for tile in self.tiles:
            if (tile.rect.right > self.camera_x and 
                tile.rect.left < self.camera_x + SCREEN_WIDTH and
                tile.rect.bottom > self.camera_y and 
                tile.rect.top < self.camera_y + SCREEN_HEIGHT):
                visible_tiles.append(tile)
        return visible_tiles


# 示例关卡数据
def create_sample_level():
    tile_size = 40
    
    # 简单的关卡设计
    # G = 地面, B = 砖块, Q = 问号块(金币), M = 问号块(蘑菇), P = 管道, " " = 空白
    level_data = [
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "                              ",
        "       Q   QM Q               ",
        "                              ",
        "                              ",
        "    BBBB   BBBB    BB         ",
        "                              ",
        "                              ",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ]
    
    # 扩展关卡长度
    extended_data = []
    for row in level_data:
        extended_data.append(row + row + row + row)
        
    return Level(extended_data, tile_size)
