import pygame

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

# 玩家设置
PLAYER_SPEED = 5
PLAYER_JUMP_SPEED = -15
PLAYER_GRAVITY = 0.8
PLAYER_MAX_FALL_SPEED = 15

# 玩家状态
PLAYER_STATE_SMALL = "small"
PLAYER_STATE_BIG = "big"
PLAYER_STATE_FIRE = "fire"

# 敌人设置
ENEMY_SPEED = 2
GOOMBA = "goomba"
KOOPA = "koopa"

# 道具设置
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

# 初始化pygame mixer
pygame.mixer.init()

# 音频设置
SOUND_EFFECTS_VOLUME = 0.7
MUSIC_VOLUME = 0.5
