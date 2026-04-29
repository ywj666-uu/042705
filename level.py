import pygame
from settings import *
from tile import Tile
from typing import Dict, List, Any, Optional, Tuple
import random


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
        
        self.zones: List[Dict[str, Any]] = []
        self.generated_level = None
        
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
    
    def remove_tile(self, tile):
        self.tiles.remove(tile)
        if tile in self.bricks:
            self.bricks.remove(tile)
        if tile in self.question_blocks:
            self.question_blocks.remove(tile)
        if tile in self.destructible_blocks:
            self.destructible_blocks.remove(tile)
        if tile in self.bouncy_blocks:
            self.bouncy_blocks.remove(tile)
        if tile in self.ice_blocks:
            self.ice_blocks.remove(tile)
        if tile in self.spring_blocks:
            self.spring_blocks.remove(tile)
        if tile in self.pipes:
            self.pipes.remove(tile)


class ProceduralLevel(Level):
    def __init__(self, generated_level, world_state_manager=None, difficulty_ai=None):
        self._generated_level_temp = generated_level
        self.world_state = world_state_manager
        self.difficulty_ai = difficulty_ai
        
        tile_size = generated_level.tile_size
        width = generated_level.width
        height = generated_level.height
        
        dummy_data = [[" " for _ in range(width)] for _ in range(height)]
        
        super().__init__(dummy_data, tile_size)
        
        self.generated_level = self._generated_level_temp
        del self._generated_level_temp
        
        self.width = width * tile_size
        self.height = height * tile_size
        
        self.zones = generated_level.zones
        
        self._build_level()
        
    def _build_level(self):
        from procgen import TileModificationType
        
        tile_type_map = {
            "ground": GROUND,
            "brick": BRICK,
            "question_block": QUESTION_BLOCK,
            "bouncy_block": BOUNCY_BLOCK,
            "ice_block": ICE_BLOCK,
            "spring_block": SPRING_BLOCK,
            "destructible_brick": DESTRUCTIBLE_BRICK,
        }
        
        for tile_placement in self.generated_level.tiles:
            x = tile_placement.x * self.tile_size
            y = tile_placement.y * self.tile_size
            
            if self.world_state:
                if self.world_state.is_tile_destroyed(tile_placement.x, tile_placement.y):
                    continue
                    
            tile_type = tile_type_map.get(tile_placement.tile_type, GROUND)
            
            if tile_type == GROUND:
                tile = Tile(x, y, self.tile_size, self.tile_size, GROUND)
                self.tiles.add(tile)
                
            elif tile_type == BRICK:
                tile = Tile(x, y, self.tile_size, self.tile_size, BRICK)
                self.tiles.add(tile)
                self.bricks.add(tile)
                
            elif tile_type == QUESTION_BLOCK:
                content = tile_placement.content if hasattr(tile_placement, 'content') else None
                tile = Tile(x, y, self.tile_size, self.tile_size, QUESTION_BLOCK, content=content)
                self.tiles.add(tile)
                self.question_blocks.add(tile)
                
            elif tile_type == BOUNCY_BLOCK:
                tile = Tile(x, y, self.tile_size, self.tile_size, BOUNCY_BLOCK)
                self.tiles.add(tile)
                self.bouncy_blocks.add(tile)
                
            elif tile_type == ICE_BLOCK:
                tile = Tile(x, y, self.tile_size, self.tile_size, ICE_BLOCK)
                self.tiles.add(tile)
                self.ice_blocks.add(tile)
                
            elif tile_type == SPRING_BLOCK:
                tile = Tile(x, y, self.tile_size, self.tile_size, SPRING_BLOCK)
                self.tiles.add(tile)
                self.spring_blocks.add(tile)
                
            elif tile_type == DESTRUCTIBLE_BRICK:
                tile = Tile(x, y, self.tile_size, self.tile_size, DESTRUCTIBLE_BRICK)
                self.tiles.add(tile)
                self.destructible_blocks.add(tile)
                self.bricks.add(tile)
                
    def get_enemy_placements(self) -> List:
        return self.generated_level.enemies if self.generated_level else []
    
    def get_item_placements(self) -> List:
        return self.generated_level.items if self.generated_level else []
    
    def get_player_start(self) -> Tuple[int, int]:
        if self.generated_level:
            x = self.generated_level.player_start[0] * self.tile_size
            y = self.generated_level.player_start[1] * self.tile_size
            return (x, y)
        return (0, 0)
    
    def get_goal_position(self) -> Tuple[int, int]:
        if self.generated_level:
            x = self.generated_level.goal_position[0] * self.tile_size
            y = self.generated_level.goal_position[1] * self.tile_size
            return (x, y)
        return (self.width - self.tile_size, 0)
    
    def record_tile_destruction(self, tile):
        if not self.world_state:
            return
            
        tile_x = tile.rect.x // self.tile_size
        tile_y = tile.rect.y // self.tile_size
        
        from procgen import TileModificationType
        self.world_state.record_tile_modification(
            x=tile_x,
            y=tile_y,
            tile_type=tile.type,
            modification_type=TileModificationType.DESTROYED
        )
        
        if self.difficulty_ai:
            world_modifier = self.world_state.get_danger_modifier() if self.world_state else 1.0
            self.difficulty_ai.set_world_state_modifier(world_modifier)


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


def create_procedural_level(seed: Optional[int] = None, 
                            world_state_manager=None,
                            difficulty_ai=None,
                            width: int = 150,
                            height: int = 15,
                            tile_size: int = 40):
    from procgen import reset_level_generator
    
    actual_seed = seed if seed is not None else random.randint(0, 1000000)
    
    generator = reset_level_generator(actual_seed)
    
    if difficulty_ai:
        generator.set_difficulty_ai(difficulty_ai)
        
    if world_state_manager:
        world_modifier = world_state_manager.get_danger_modifier()
        generator.set_world_state_modifier(world_modifier)
        
    generated_level = generator.generate(width, height, tile_size)
    
    return ProceduralLevel(generated_level, world_state_manager, difficulty_ai)


class JSONLevel(Level):
    def __init__(self, level_data_obj):
        from level_data import LevelData, LevelDataFactory
        
        self._level_data_obj = level_data_obj
        self._factory = LevelDataFactory()
        
        self.tile_size = level_data_obj.config.tile_size
        self.width = level_data_obj.config.width * self.tile_size
        self.height = level_data_obj.config.height * self.tile_size
        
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
        
        self.background_color = tuple(level_data_obj.config.background_color)
        
        self.zones = self._factory.create_zones(level_data_obj)
        
        self.enemy_placements = level_data_obj.enemies
        self.item_placements = level_data_obj.items
        
        self._load_tiles()
        
    def _load_tiles(self):
        tile_groups = self._factory.create_tiles_by_group(self._level_data_obj)
        
        for tile in tile_groups['all']:
            self.tiles.add(tile)
            
        for tile in tile_groups['ground']:
            pass
            
        for tile in tile_groups['bricks']:
            self.bricks.add(tile)
            
        for tile in tile_groups['question_blocks']:
            self.question_blocks.add(tile)
            
        for tile in tile_groups['bouncy_blocks']:
            self.bouncy_blocks.add(tile)
            
        for tile in tile_groups['ice_blocks']:
            self.ice_blocks.add(tile)
            
        for tile in tile_groups['spring_blocks']:
            self.spring_blocks.add(tile)
            
        for tile in tile_groups['destructible_blocks']:
            self.destructible_blocks.add(tile)
            self.bricks.add(tile)
            
        for tile in tile_groups['pipes']:
            self.pipes.add(tile)
            
    def get_enemy_placements(self) -> List:
        return self.enemy_placements
    
    def get_item_placements(self) -> List:
        return self.item_placements
    
    def get_player_start(self) -> Tuple[int, int]:
        return self._factory.get_start_position(self._level_data_obj)
    
    def get_goal_position(self) -> Tuple[int, int]:
        return self._factory.get_goal_position(self._level_data_obj)
    
    @classmethod
    def from_file(cls, filepath: str):
        from level_data import get_level_factory
        
        factory = get_level_factory()
        level_data = factory.load_from_file(filepath)
        return cls(level_data)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        from level_data import get_level_factory
        
        factory = get_level_factory()
        level_data = factory.load_from_dict(data)
        return cls(level_data)


def create_json_level(filepath: str):
    return JSONLevel.from_file(filepath)


def create_level_from_dict(data: Dict[str, Any]):
    return JSONLevel.from_dict(data)
