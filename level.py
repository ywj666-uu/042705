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
        
        self.destructible_blocks = pygame.sprite.Group()
        self.bouncy_blocks = pygame.sprite.Group()
        self.ice_blocks = pygame.sprite.Group()
        self.spring_blocks = pygame.sprite.Group()
        
        self.camera_x = 0
        self.camera_y = 0
        self.camera_speed = 0
        
        self.background_color = (135, 206, 235)
        
        self.load_level()
        
    def load_level(self):
        for row_index, row in enumerate(self.level_data):
            for col_index, tile in enumerate(row):
                x = col_index * self.tile_size
                y = row_index * self.tile_size
                
                if tile == "G":
                    ground_tile = Tile(x, y, self.tile_size, self.tile_size, GROUND)
                    self.tiles.add(ground_tile)
                    
                elif tile == "B":
                    brick = Tile(x, y, self.tile_size, self.tile_size, BRICK)
                    self.tiles.add(brick)
                    self.bricks.add(brick)
                    
                elif tile == "Q":
                    question = Tile(x, y, self.tile_size, self.tile_size, QUESTION_BLOCK, content=COIN)
                    self.tiles.add(question)
                    self.question_blocks.add(question)
                    
                elif tile == "M":
                    question = Tile(x, y, self.tile_size, self.tile_size, QUESTION_BLOCK, content=MUSHROOM)
                    self.tiles.add(question)
                    self.question_blocks.add(question)
                    
                elif tile == "P":
                    pipe = Tile(x, y, self.tile_size * 2, self.tile_size * 2, PIPE)
                    self.tiles.add(pipe)
                    self.pipes.add(pipe)
                    
                elif tile == "D":
                    destructible = Tile(x, y, self.tile_size, self.tile_size, DESTRUCTIBLE_BRICK)
                    self.tiles.add(destructible)
                    self.destructible_blocks.add(destructible)
                    self.bricks.add(destructible)
                    
                elif tile == "J":
                    bouncy = Tile(x, y, self.tile_size, self.tile_size, BOUNCY_BLOCK)
                    self.tiles.add(bouncy)
                    self.bouncy_blocks.add(bouncy)
                    
                elif tile == "I":
                    ice = Tile(x, y, self.tile_size, self.tile_size, ICE_BLOCK)
                    self.tiles.add(ice)
                    self.ice_blocks.add(ice)
                    
                elif tile == "S":
                    spring = Tile(x, y, self.tile_size, self.tile_size, SPRING_BLOCK)
                    self.tiles.add(spring)
                    self.spring_blocks.add(spring)
                    
    def update_camera(self, player):
        target_x = player.rect.centerx - SCREEN_WIDTH // 2
        
        if target_x < 0:
            target_x = 0
        elif target_x > self.width - SCREEN_WIDTH:
            target_x = self.width - SCREEN_WIDTH
            
        self.camera_x += (target_x - self.camera_x) * 0.1
        
    def draw(self, screen, player):
        screen.fill(self.background_color)
        
        for tile in self.tiles:
            if (tile.rect.right > self.camera_x and 
                tile.rect.left < self.camera_x + SCREEN_WIDTH and
                tile.rect.bottom > self.camera_y and 
                tile.rect.top < self.camera_y + SCREEN_HEIGHT):
                screen.blit(tile.image, (tile.rect.x - self.camera_x, tile.rect.y - self.camera_y))
                
        screen.blit(player.image, (player.rect.x - self.camera_x, player.rect.y - self.camera_y))
        
    def update(self, player):
        self.update_camera(player)
        
        for tile in self.tiles:
            tile.update()
            
    def get_visible_tiles(self):
        visible_tiles = []
        for tile in self.tiles:
            if (tile.rect.right > self.camera_x and 
                tile.rect.left < self.camera_x + SCREEN_WIDTH and
                tile.rect.bottom > self.camera_y and 
                tile.rect.top < self.camera_y + SCREEN_HEIGHT):
                visible_tiles.append(tile)
        return visible_tiles


def create_sample_level():
    tile_size = 40
    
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
        "    BBBB   BBBB    BB  D D    ",
        "                              ",
        "       S    J     I           ",
        "                              ",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
    ]
    
    extended_data = []
    for row in level_data:
        extended_data.append(row + row + row + row)
        
    return Level(extended_data, tile_size)
