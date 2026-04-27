import pygame
from settings import *


class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, tile_type, content=None):
        super().__init__()
        self.type = tile_type
        self.content = content
        self.is_hit = False
        self.is_empty = False
        
        self.width = width
        self.height = height
        
        self.load_image()
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.animation_frame = 0
        self.animation_timer = 0
        
    def load_image(self):
        if self.type == GROUND:
            self.image = self.create_tile_image(BROWN, GREEN)
        elif self.type == BRICK:
            self.image = self.create_tile_image(ORANGE, BROWN)
        elif self.type == QUESTION_BLOCK:
            self.image = self.create_tile_image(YELLOW, ORANGE)
        elif self.type == PIPE:
            self.image = self.create_pipe_image()
        else:
            self.image = pygame.Surface([self.width, self.height])
            self.image.fill(WHITE)
            
    def create_tile_image(self, primary_color, secondary_color):
        image = pygame.Surface([self.width, self.height])
        image.fill(primary_color)
        
        # 添加一些纹理效果
        pygame.draw.rect(image, secondary_color, (0, 0, self.width, 5))
        pygame.draw.rect(image, secondary_color, (0, self.height - 5, self.width, 5))
        
        return image
    
    def create_pipe_image(self):
        image = pygame.Surface([self.width, self.height])
        image.fill(GREEN)
        
        # 管道顶部
        pygame.draw.rect(image, (0, 200, 0), (0, 0, self.width, 20))
        
        # 管道纹理
        pygame.draw.rect(image, (0, 150, 0), (10, 20, 5, self.height - 20))
        pygame.draw.rect(image, (0, 150, 0), (self.width - 15, 20, 5, self.height - 20))
        
        return image
    
    def hit(self):
        if self.is_hit:
            return
            
        self.is_hit = True
        
        if self.type == QUESTION_BLOCK and not self.is_empty:
            self.is_empty = True
            # 触发内容显示逻辑
            return self.content
        elif self.type == BRICK:
            # 普通砖块被顶后可能会有金币或者直接变成空砖块
            pass
            
    def update(self):
        if self.type == QUESTION_BLOCK and not self.is_empty:
            self.animation_timer += 1
            if self.animation_timer >= 20:
                self.animation_frame = (self.animation_frame + 1) % 2
                self.animation_timer = 0
                
                # 简单的闪烁动画效果
                if self.animation_frame == 0:
                    self.image = self.create_tile_image(YELLOW, ORANGE)
                else:
                    self.image = self.create_tile_image(ORANGE, YELLOW)
        elif self.is_empty:
            # 空的问号块变成灰色
            self.image = self.create_tile_image(GRAY, BLACK)
