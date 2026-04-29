import random
import math
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum, auto

from .noise import NoiseMapGenerator, PerlinNoise2D, CellularAutomata
from .difficulty_ai import AdaptiveDifficultyAI, DifficultyLevel


class ZoneType(Enum):
    SAFE = "safe"
    NORMAL = "normal"
    DANGER = "danger"
    REWARD = "reward"
    BOSS = "boss"


@dataclass
class TilePlacement:
    x: int
    y: int
    tile_type: str
    content: Optional[str] = None
    hp: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnemyPlacement:
    x: int
    y: int
    enemy_type: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ItemPlacement:
    x: int
    y: int
    item_type: str
    guaranteed: bool = False


@dataclass
class GeneratedLevel:
    seed: int
    width: int
    height: int
    tile_size: int
    
    tiles: List[TilePlacement]
    enemies: List[EnemyPlacement]
    items: List[ItemPlacement]
    
    zones: List[Dict[str, Any]]
    player_start: Tuple[int, int]
    goal_position: Tuple[int, int]


class PlatformPattern:
    FLAT = "flat"
    ASCENDING = "ascending"
    DESCENDING = "descending"
    STAIRS = "stairs"
    GAPS = "gaps"
    MAZE = "maze"


class LevelGenerator:
    DEFAULT_ZONE_SIZE = 20
    MIN_PLATFORM_LENGTH = 3
    MAX_PLATFORM_LENGTH = 10
    
    def __init__(self, seed: Optional[int] = None):
        self.seed = seed if seed is not None else random.randint(0, 1000000)
        self._random = random.Random(self.seed)
        
        self._noise_terrain = NoiseMapGenerator(self.seed, use_simplex=True)
        self._noise_items = NoiseMapGenerator(self.seed + 1000, use_simplex=False)
        self._noise_enemies = NoiseMapGenerator(self.seed + 2000, use_simplex=True)
        
        self._cellular = CellularAutomata(self.seed)
        
        self._difficulty_ai: Optional[AdaptiveDifficultyAI] = None
        self._world_state_modifier = 1.0
        
    def set_difficulty_ai(self, ai: AdaptiveDifficultyAI):
        self._difficulty_ai = ai
        
    def set_world_state_modifier(self, modifier: float):
        self._world_state_modifier = modifier
        
    def generate(self, width: int = 200, height: int = 15, tile_size: int = 40) -> GeneratedLevel:
        tiles: List[TilePlacement] = []
        enemies: List[EnemyPlacement] = []
        items: List[ItemPlacement] = []
        zones: List[Dict[str, Any]] = []
        
        zone_count = width // self.DEFAULT_ZONE_SIZE
        if zone_count == 0:
            zone_count = 1
            
        base_height = height - 2
        ground_map = self._generate_ground_terrain(width, base_height)
        
        current_x = 0
        for zone_idx in range(zone_count):
            zone_x_start = current_x
            zone_x_end = min(current_x + self.DEFAULT_ZONE_SIZE, width)
            actual_zone_width = zone_x_end - zone_x_start
            
            if actual_zone_width <= 0:
                break
                
            zone_type = self._determine_zone_type(zone_idx, zone_count)
            
            zone_ground = ground_map[zone_x_start:zone_x_end]
            zone_data = self._generate_zone(
                zone_idx, zone_x_start, actual_zone_width, height,
                zone_type, zone_ground
            )
            
            tiles.extend(zone_data["tiles"])
            enemies.extend(zone_data["enemies"])
            items.extend(zone_data["items"])
            
            zones.append({
                "id": f"zone_{zone_idx}",
                "type": zone_type.value,
                "x_start": zone_x_start,
                "x_end": zone_x_end,
                "danger_level": zone_data.get("danger_level", 0.5),
                "metadata": zone_data.get("metadata", {})
            })
            
            current_x = zone_x_end
            
        start_y = self._find_safe_ground(ground_map, 0, min(10, width - 1))
        goal_y = self._find_safe_ground(ground_map, max(0, width - 15), width - 1)
        
        level = GeneratedLevel(
            seed=self.seed,
            width=width,
            height=height,
            tile_size=tile_size,
            tiles=tiles,
            enemies=enemies,
            items=items,
            zones=zones,
            player_start=(0, start_y),
            goal_position=(width - 2, goal_y)
        )
        
        return level
    
    def _generate_ground_terrain(self, width: int, base_height: int) -> List[int]:
        heights = []
        scale = 0.08
        octaves = 3
        
        for x in range(width):
            noise_val = self._noise_terrain._noise.normalized_noise(x * scale, 0, octaves)
            
            height_variation = int(noise_val * 4 - 2)
            
            if self._difficulty_ai:
                params = self._difficulty_ai.get_parameters()
                gap_chance = 0.05 * params.gap_frequency * self._world_state_modifier
            else:
                gap_chance = 0.05
                
            if x > 5 and x < width - 5:
                if self._random.random() < gap_chance:
                    heights.append(0)
                    continue
                    
            final_height = max(0, base_height + height_variation)
            heights.append(int(final_height))
            
        return heights
    
    def _find_safe_ground(self, ground_map: List[int], start_x: int, end_x: int) -> int:
        for x in range(start_x, min(end_x + 1, len(ground_map))):
            if ground_map[x] > 0:
                return ground_map[x]
        return len(ground_map) - 2
    
    def _determine_zone_type(self, zone_idx: int, total_zones: int) -> ZoneType:
        if zone_idx == 0:
            return ZoneType.SAFE
            
        if zone_idx >= total_zones - 1:
            return ZoneType.REWARD
            
        if self._difficulty_ai:
            difficulty = self._difficulty_ai.get_difficulty_level()
            if difficulty == DifficultyLevel.NIGHTMARE:
                return ZoneType.DANGER
            elif difficulty == DifficultyLevel.EXPERT:
                return self._random.choice([ZoneType.DANGER, ZoneType.NORMAL])
            elif difficulty == DifficultyLevel.HARD:
                return ZoneType.NORMAL
                
        if zone_idx % 4 == 3:
            return ZoneType.REWARD
            
        if zone_idx % 3 == 2:
            return ZoneType.DANGER
            
        return ZoneType.NORMAL
    
    def _generate_zone(self, zone_idx: int, x_start: int, width: int, total_height: int,
                       zone_type: ZoneType, ground_heights: List[int]) -> Dict[str, Any]:
        tiles: List[TilePlacement] = []
        enemies: List[EnemyPlacement] = []
        items: List[ItemPlacement] = []
        
        danger_level = 0.3 if zone_type == ZoneType.SAFE else 0.7 if zone_type == ZoneType.DANGER else 0.5
        
        local_x = 0
        for ground_h in ground_heights:
            world_x = x_start + local_x
            
            if ground_h > 0:
                ground_tile = TilePlacement(
                    x=world_x, y=ground_h, tile_type="ground"
                )
                tiles.append(ground_tile)
                
                for fill_y in range(ground_h + 1, total_height):
                    fill_tile = TilePlacement(
                        x=world_x, y=fill_y, tile_type="ground"
                    )
                    tiles.append(fill_tile)
                
            local_x += 1
                
        if zone_type != ZoneType.SAFE:
            platform_data = self._generate_platforms(
                x_start, width, total_height, ground_heights, zone_type
            )
            tiles.extend(platform_data["tiles"])
            items.extend(platform_data.get("items", []))
            
        if zone_type != ZoneType.SAFE:
            enemy_data = self._generate_enemies(
                x_start, width, ground_heights, zone_type
            )
            enemies.extend(enemy_data)
            
        if zone_type == ZoneType.REWARD:
            reward_items = self._generate_rewards(
                x_start, width, ground_heights
            )
            items.extend(reward_items)
            
        return {
            "tiles": tiles,
            "enemies": enemies,
            "items": items,
            "danger_level": danger_level,
            "metadata": {"zone_type": zone_type.value}
        }
    
    def _generate_platforms(self, x_start: int, width: int, total_height: int,
                         ground_heights: List[int], zone_type: ZoneType) -> Dict:
        tiles: List[TilePlacement] = []
        items: List[ItemPlacement] = []
        
        ground_heights_filtered = [h for h in ground_heights if h > 0]
        if not ground_heights_filtered:
            return {"tiles": tiles, "items": items}
            
        min_platform_height = min(ground_heights_filtered)
        platform_y = min_platform_height - self._random.randint(2, 4)
        
        num_platforms = 1 if zone_type == ZoneType.NORMAL else (2 if zone_type == ZoneType.DANGER else 3)
        
        for _ in range(num_platforms):
            platform_length = self._random.randint(
                self.MIN_PLATFORM_LENGTH, self.MAX_PLATFORM_LENGTH
            )
            platform_x_local = self._random.randint(0, max(0, width - platform_length))
            
            platform_y_variation = platform_y + self._random.randint(-1, 1)
            
            for i in range(platform_length):
                world_x = x_start + platform_x_local + i
                
                if platform_x_local + i < len(ground_heights):
                    tile_type = self._choose_platform_tile(zone_type)
                    
                    tile = TilePlacement(
                        x=world_x,
                        y=platform_y_variation,
                        tile_type=tile_type
                    )
                    
                    if tile_type == "question_block":
                        tile.content = self._choose_block_content(zone_type)
                        
                    tiles.append(tile)
                    
                    if self._random.random() < 0.3 and tile_type in ["question_block", "brick"]:
                        item_x = world_x
                        item_y = platform_y_variation - 1
                        item_type = self._choose_item_type(zone_type)
                        items.append(ItemPlacement(item_x, item_y, item_type, guaranteed=False))
                        
        return {
            "tiles": tiles,
            "items": items
        }
    
    def _choose_platform_tile(self, zone_type: ZoneType) -> str:
        if zone_type == ZoneType.DANGER:
            choices = ["brick", "question_block", "bouncy_block", "destructible_brick"]
            weights = [0.4, 0.2, 0.2, 0.2]
            return self._random.choices(choices, weights=weights)[0]
        elif zone_type == ZoneType.REWARD:
            choices = ["question_block", "brick"]
            weights = [0.7, 0.3]
            return self._random.choices(choices, weights=weights)[0]
        else:
            choices = ["brick", "question_block"]
            weights = [0.6, 0.4]
            return self._random.choices(choices, weights=weights)[0]
            
    def _choose_block_content(self, zone_type: ZoneType) -> Optional[str]:
        if zone_type == ZoneType.REWARD:
            choices = ["coin", "mushroom", "fire_flower"]
            weights = [0.5, 0.3, 0.2]
            return self._random.choices(choices, weights=weights)[0]
        else:
            choices = [None, "coin", "mushroom"]
            weights = [0.4, 0.5, 0.1]
            return self._random.choices(choices, weights=weights)[0]
            
    def _choose_item_type(self, zone_type: ZoneType) -> str:
        if zone_type == ZoneType.REWARD:
            choices = ["coin", "mushroom", "fire_flower"]
            weights = [0.6, 0.25, 0.15]
            return self._random.choices(choices, weights=weights)[0]
        else:
            return "coin"
            
    def _generate_enemies(self, x_start: int, width: int, ground_heights: List[int],
                          zone_type: ZoneType) -> List[EnemyPlacement]:
        enemies: List[EnemyPlacement] = []
        
        if self._difficulty_ai:
            params = self._difficulty_ai.get_parameters()
            base_chance = 0.15 * params.enemy_spawn_rate * self._world_state_modifier
        else:
            base_chance = 0.15
            
        if zone_type == ZoneType.DANGER:
            base_chance *= 1.5
        elif zone_type == ZoneType.REWARD:
            base_chance *= 0.5
            
        for local_x in range(width):
            world_x = x_start + local_x
            
            if local_x < len(ground_heights) and ground_heights[local_x] > 0:
                if self._random.random() < base_chance:
                    enemy_y = ground_heights[local_x] - 1
                    
                    enemy_type = self._choose_enemy_type(zone_type)
                    
                    enemies.append(EnemyPlacement(
                        x=world_x,
                        y=enemy_y,
                        enemy_type=enemy_type
                    ))
                    
        return enemies
    
    def _choose_enemy_type(self, zone_type: ZoneType) -> str:
        if zone_type == ZoneType.DANGER:
            choices = ["goomba", "koopa"]
            weights = [0.6, 0.4]
            return self._random.choices(choices, weights=weights)[0]
        else:
            return "goomba"
            
    def _generate_rewards(self, x_start: int, width: int,
                         ground_heights: List[int]) -> List[ItemPlacement]:
        items: List[ItemPlacement] = []
        
        reward_count = self._random.randint(2, 5)
        
        for _ in range(reward_count):
            if width > 0:
                local_x = self._random.randint(0, width - 1)
                world_x = x_start + local_x
                
                if local_x < len(ground_heights) and ground_heights[local_x] > 0:
                    item_y = ground_heights[local_x] - self._random.randint(2, 5)
                    
                    choices = ["coin", "mushroom", "fire_flower", "star"]
                    weights = [0.5, 0.25, 0.15, 0.1]
                    item_type = self._random.choices(choices, weights=weights)[0]
                    
                    items.append(ItemPlacement(
                        x=world_x,
                        y=item_y,
                        item_type=item_type,
                        guaranteed=True
                    ))
                    
        return items
    
    def regenerate(self, seed: Optional[int] = None, width: int = 200,
                   height: int = 15, tile_size: int = 40) -> GeneratedLevel:
        if seed is not None:
            self.seed = seed
        else:
            self.seed = random.randint(0, 1000000)
            
        self._random = random.Random(self.seed)
        self._noise_terrain = NoiseMapGenerator(self.seed, use_simplex=True)
        self._noise_items = NoiseMapGenerator(self.seed + 1000, use_simplex=False)
        self._noise_enemies = NoiseMapGenerator(self.seed + 2000, use_simplex=True)
        self._cellular = CellularAutomata(self.seed)
        
        return self.generate(width, height, tile_size)
    
    def generate_seed(self) -> int:
        return random.randint(0, 1000000)


_level_generator_instance: Optional[LevelGenerator] = None


def get_level_generator() -> LevelGenerator:
    global _level_generator_instance
    if _level_generator_instance is None:
        _level_generator_instance = LevelGenerator()
    return _level_generator_instance


def reset_level_generator(seed: Optional[int] = None):
    global _level_generator_instance
    _level_generator_instance = LevelGenerator(seed)
    return _level_generator_instance
