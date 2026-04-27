import pygame
from enum import Enum, auto

# 游戏基本设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "超级玛丽"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)

# 物理引擎枚举
class CollisionSide(Enum):
    LEFT = auto()
    RIGHT = auto()
    TOP = auto()
    BOTTOM = auto()
    NONE = auto()

class EntityType(Enum):
    PLAYER = auto()
    ENEMY = auto()
    ITEM = auto()

class PhysicsState(Enum):
    GROUND = auto()
    JUMPING = auto()
    FALLING = auto()

# 玩家设置
PLAYER_SPEED = 5
PLAYER_JUMP_SPEED = -15
PLAYER_GRAVITY = 0.8
PLAYER_MAX_FALL_SPEED = 15
PLAYER_INVINCIBLE_DURATION = 120
PLAYER_STOMP_BOUNCE_SPEED = -10

# 玩家状态
PLAYER_STATE_SMALL = "small"
PLAYER_STATE_BIG = "big"
PLAYER_STATE_FIRE = "fire"

# 敌人设置
ENEMY_SPEED = 2
ENEMY_GRAVITY_MULTIPLIER = 0.8
ENEMY_MAX_FALL_SPEED_MULTIPLIER = 0.8
ENEMY_DEATH_DURATION = 60
KOOPA_SHELL_SPEED = 8
GOOMBA = "goomba"
KOOPA = "koopa"

# 道具设置
ITEM_SPEED = 2
ITEM_GRAVITY_MULTIPLIER = 0.8
ITEM_MAX_FALL_SPEED_MULTIPLIER = 0.8
COIN_LIFETIME = 120
STAR_INVINCIBLE_DURATION = 600
MUSHROOM = "mushroom"
FIRE_FLOWER = "fire_flower"
COIN = "coin"
STAR = "star"

# 砖块类型
BRICK = "brick"
QUESTION_BLOCK = "question_block"
PIPE = "pipe"
GROUND = "ground"

# 游戏状态
MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
GAME_OVER = "game_over"
LEVEL_COMPLETE = "level_complete"

# 碰撞配置
COLLISION_STOMP_THRESHOLD = 10  # 判定为踩踏的垂直偏移量
COLLISION_PRECISION = 1  # 碰撞检测的精度（像素）
SCREEN_BOUNDS_MARGIN = 100  # 屏幕边界检测的余量
ITEM_SPAWN_OFFSET = 40  # 道具生成时的垂直偏移量

# 固定时间步长配置
PHYSICS_TIMESTEP = 1.0 / 60.0  # 固定60FPS的物理更新
MAX_PHYSICS_STEPS = 5  # 每帧最大物理步数，防止螺旋死亡

# 浮点归约配置
FLOAT_PRECISION = 100  # 精度因子，round(value * 100) / 100

# 动画配置
ANIMATION_PLAYER_WALK_INTERVAL = 10
ANIMATION_ENEMY_WALK_INTERVAL = 15
ANIMATION_ITEM_WALK_INTERVAL = 15
ANIMATION_COIN_INTERVAL = 10

# 初始化pygame mixer
pygame.mixer.init()

# 音频设置
SOUND_EFFECTS_VOLUME = 0.7
MUSIC_VOLUME = 0.5
