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

# ============================================
# 创新功能配置
# ============================================

# 1. 时空回溯机制配置
class RewindState(Enum):
    DISABLED = auto()
    RECORDING = auto()
    REWINDING = auto()

REWIND_MAX_FRAMES = 300  # 最大记录帧数（5秒 @ 60FPS）
REWIND_SPEED_MULTIPLIER = 3  # 倒带速度倍数
REWIND_KEY = pygame.K_r  # 倒带按键
REWIND_COOLDOWN = 60  # 倒带冷却帧数
REWIND_COLOR = (100, 100, 255, 128)  # 倒带时的屏幕滤镜颜色

# 2. 动态环境互动配置
class DynamicTileType(Enum):
    DESTRUCTIBLE = auto()      # 可破坏砖块
    BOUNCY = auto()            # 弹跳果冻
    ICE = auto()               # 冰面（低摩擦）
    SPRING = auto()            # 弹簧
    MOVING = auto()            # 移动平台

# 动态砖块配置
DESTRUCTIBLE_HP = 2  # 可破坏砖块的生命值
DESTRUCTIBLE_PARTICLE_COUNT = 8  # 破坏时的粒子数量
BOUNCY_MULTIPLIER = 1.5  # 弹跳系数（1.5倍反弹）
ICE_FRICTION = 0.1  # 冰面摩擦系数
SPRING_BOUNCE_MULTIPLIER = 2.0  # 弹簧弹跳系数

# 新增砖块类型
BOUNCY_BLOCK = "bouncy_block"
ICE_BLOCK = "ice_block"
SPRING_BLOCK = "spring_block"
DESTRUCTIBLE_BRICK = "destructible_brick"
MOVING_PLATFORM = "moving_platform"

# 3. 惯性动量系统配置
INERTIA_ENABLED = True  # 是否启用惯性系统
PLAYER_ACCELERATION = 0.8  # 玩家加速度
PLAYER_DECELERATION = 0.5  # 玩家减速度（松开按键时）
PLAYER_AIR_CONTROL = 0.3  # 空中控制系数
PLAYER_MAX_SPEED = PLAYER_SPEED  # 最大速度
PLAYER_SKID_THRESHOLD = 0.3  # 打滑阈值（速度方向与输入方向相反时）

# 4. 粒子特效系统配置
class ParticleType(Enum):
    DUST = auto()           # 落地尘土
    JUMP_TRAIL = auto()     # 跳跃拖尾
    DEBRIS = auto()         # 砖块碎片
    SPARKLE = auto()        # 金币闪光
    IMPACT = auto()         # 撞击粒子
    DEATH = auto()          # 死亡粒子

# 粒子系统配置
PARTICLE_GRAVITY = 0.3  # 粒子重力
PARTICLE_MAX_LIFETIME = 60  # 粒子最大生命周期
PARTICLE_MAX_COUNT = 200  # 最大粒子数量

# 落地尘土
DUST_PARTICLE_COUNT = 5
DUST_PARTICLE_SPEED = 2.0
DUST_PARTICLE_LIFETIME = 20

# 跳跃拖尾
JUMP_PARTICLE_COUNT = 3
JUMP_PARTICLE_SPEED = 1.0
JUMP_PARTICLE_LIFETIME = 15

# 砖块碎片
DEBRIS_PARTICLE_COUNT = 12
DEBRIS_PARTICLE_SPEED = 5.0
DEBRIS_PARTICLE_LIFETIME = 45

# 金币闪光
SPARKLE_PARTICLE_COUNT = 8
SPARKLE_PARTICLE_SPEED = 3.0
SPARKLE_PARTICLE_LIFETIME = 30

# 5. 程序化音效合成系统配置
class SoundType(Enum):
    JUMP = auto()
    LAND = auto()
    STOMP = auto()
    HIT = auto()
    COIN = auto()
    POWERUP = auto()
    DEATH = auto()
    REWIND = auto()
    BOUNCE = auto()
    BREAK = auto()

# 音效生成配置
SAMPLE_RATE = 44100  # 采样率
SAMPLE_WIDTH = 2  # 采样宽度（字节）
MAX_SOUND_DURATION = 2.0  # 最大音效时长

# 音调配置
JUMP_FREQ_START = 300  # 跳跃起始频率
JUMP_FREQ_END = 600    # 跳跃结束频率
JUMP_DURATION = 0.15   # 跳跃音效时长

LAND_FREQ_START = 150  # 落地起始频率
LAND_FREQ_END = 80     # 落地结束频率
LAND_DURATION = 0.1    # 落地音效时长

STOMP_FREQ = 400       # 踩踏频率
STOMP_DURATION = 0.08  # 踩踏音效时长

COIN_FREQ = 880        # 金币频率（A5）
COIN_DURATION = 0.2    # 金币音效时长

POWERUP_FREQ_START = 440  # 强化起始频率
POWERUP_FREQ_END = 880    # 强化结束频率
POWERUP_DURATION = 0.3    # 强化音效时长

REWIND_FREQ = 200      # 倒带频率
REWIND_DURATION = 0.1   # 倒带音效时长

BOUNCE_FREQ = 500      # 弹跳频率
BOUNCE_DURATION = 0.12  # 弹跳音效时长

BREAK_FREQ = 150       # 破坏频率
BREAK_DURATION = 0.2   # 破坏音效时长

# 波形类型
WAVE_SINE = "sine"
WAVE_SQUARE = "square"
WAVE_SAWTOOTH = "sawtooth"
WAVE_TRIANGLE = "triangle"
WAVE_NOISE = "noise"
