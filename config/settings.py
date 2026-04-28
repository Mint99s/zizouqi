# -*- coding: utf-8 -*-
"""
游戏核心配置和常量定义
"""

import pygame

# 屏幕配置
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
BACKGROUND_COLOR = (30, 30, 40)
UI_BACKGROUND_COLOR = (40, 40, 50)
BORDER_COLOR = (80, 80, 100)

# 棋盘配置 - 上下布局
# 准备阶段棋盘：8列 x 8行（上下各4行）
BOARD_ROWS = 8
BOARD_COLS = 8
CELL_SIZE = 65
BOARD_X = (SCREEN_WIDTH - BOARD_COLS * CELL_SIZE) // 2
BOARD_Y = 100
CELL_COLOR_LIGHT = (180, 230, 180)
CELL_COLOR_DARK = (140, 190, 140)
CELL_SELECTED_COLOR = (255, 200, 100)
CELL_HIGHLIGHT_COLOR = (150, 200, 255)

# 战斗区域配置 - 上下布局
# 战斗棋盘：10列 x 12行（上下各6行）
BATTLE_BOARD_ROWS = 12
BATTLE_BOARD_COLS = 10
BATTLE_CELL_SIZE = 50
BATTLE_BOARD_X = (SCREEN_WIDTH - BATTLE_BOARD_COLS * BATTLE_CELL_SIZE) // 2
BATTLE_BOARD_Y = 100

# 单位配置
UNIT_SIZE = 60
UNIT_COLORS = {
    'warrior': (200, 100, 100),
    'archer': (100, 200, 100),
    'mage': (100, 100, 200),
    'tank': (150, 150, 150),
    'assassin': (180, 100, 180),
}

# 敌人单位颜色
ENEMY_COLORS = {
    'goblin': (100, 150, 100),
    'orc': (80, 120, 80),
    'skeleton': (200, 200, 200),
    'demon': (200, 50, 50),
    'dragon': (255, 100, 0),
}

# 单位基础属性
UNIT_STATS = {
    'warrior': {
        'name': '战士',
        'cost': 3,
        'hp': 100,
        'attack': 25,
        'defense': 15,
        'speed': 5,
        'range': 1,
        'skill': '冲锋',
        'skill_damage': 40,
        'skill_cooldown': 5,
        'description': '近战单位，攻击力强'
    },
    'archer': {
        'name': '弓箭手',
        'cost': 3,
        'hp': 60,
        'attack': 30,
        'defense': 5,
        'speed': 4,
        'range': 4,
        'skill': '多重射击',
        'skill_damage': 50,
        'skill_cooldown': 6,
        'description': '远程单位，射程远'
    },
    'mage': {
        'name': '法师',
        'cost': 4,
        'hp': 50,
        'attack': 35,
        'defense': 3,
        'speed': 3,
        'range': 3,
        'skill': '火球术',
        'skill_damage': 70,
        'skill_cooldown': 7,
        'description': '魔法单位，伤害高'
    },
    'tank': {
        'name': '坦克',
        'cost': 4,
        'hp': 150,
        'attack': 15,
        'defense': 25,
        'speed': 2,
        'range': 1,
        'skill': '嘲讽',
        'skill_damage': 0,
        'skill_cooldown': 8,
        'description': '防御单位，生命值高'
    },
    'assassin': {
        'name': '刺客',
        'cost': 5,
        'hp': 70,
        'attack': 45,
        'defense': 5,
        'speed': 8,
        'range': 1,
        'skill': '背刺',
        'skill_damage': 90,
        'skill_cooldown': 6,
        'description': '敏捷单位，暴击率高'
    },
}

# 敌人波次配置
ENEMY_WAVES = [
    {
        'wave': 1,
        'enemies': [
            {'type': 'goblin', 'count': 3},
        ],
        'reward': 10
    },
    {
        'wave': 2,
        'enemies': [
            {'type': 'goblin', 'count': 4},
            {'type': 'orc', 'count': 1},
        ],
        'reward': 15
    },
    {
        'wave': 3,
        'enemies': [
            {'type': 'orc', 'count': 3},
            {'type': 'goblin', 'count': 2},
        ],
        'reward': 20
    },
    {
        'wave': 4,
        'enemies': [
            {'type': 'skeleton', 'count': 4},
            {'type': 'orc', 'count': 2},
        ],
        'reward': 25
    },
    {
        'wave': 5,
        'enemies': [
            {'type': 'skeleton', 'count': 5},
            {'type': 'demon', 'count': 1},
        ],
        'reward': 30
    },
    {
        'wave': 6,
        'enemies': [
            {'type': 'demon', 'count': 3},
            {'type': 'skeleton', 'count': 3},
        ],
        'reward': 35
    },
    {
        'wave': 7,
        'enemies': [
            {'type': 'demon', 'count': 4},
            {'type': 'orc', 'count': 2},
        ],
        'reward': 40
    },
    {
        'wave': 8,
        'enemies': [
            {'type': 'dragon', 'count': 1},
            {'type': 'demon', 'count': 2},
        ],
        'reward': 50
    },
    {
        'wave': 9,
        'enemies': [
            {'type': 'dragon', 'count': 2},
            {'type': 'skeleton', 'count': 4},
        ],
        'reward': 60
    },
    {
        'wave': 10,
        'enemies': [
            {'type': 'dragon', 'count': 3},
            {'type': 'demon', 'count': 3},
        ],
        'reward': 100
    },
]

# 敌人属性
ENEMY_STATS = {
    'goblin': {
        'name': '哥布林',
        'hp': 50,
        'attack': 15,
        'defense': 5,
        'speed': 5,
        'range': 1,
        'reward': 2
    },
    'orc': {
        'name': '兽人',
        'hp': 80,
        'attack': 20,
        'defense': 10,
        'speed': 3,
        'range': 1,
        'reward': 3
    },
    'skeleton': {
        'name': '骷髅兵',
        'hp': 60,
        'attack': 18,
        'defense': 3,
        'speed': 4,
        'range': 2,
        'reward': 3
    },
    'demon': {
        'name': '恶魔',
        'hp': 100,
        'attack': 25,
        'defense': 12,
        'speed': 4,
        'range': 2,
        'reward': 5
    },
    'dragon': {
        'name': '龙',
        'hp': 200,
        'attack': 40,
        'defense': 20,
        'speed': 3,
        'range': 3,
        'reward': 10
    },
}

# 经济系统配置 - 平衡性调整
INITIAL_GOLD = 20  # 降低初始金币，增加挑战性
INTEREST_RATE = 0.1
MAX_INTEREST = 5
INTEREST_THRESHOLD = 10
WINNING_STREAK_BONUS = [0, 1, 1, 2, 2, 3, 3, 4, 4, 5]
LOSING_STREAK_PENALTY = 1

# 回合基础收入配置
BASE_INCOME_1_2 = 2  # 第1-2回合
BASE_INCOME_3_4 = 3  # 第3-4回合
BASE_INCOME_5_PLUS = 5  # 第5回合及以后

# 商店配置
SHOP_SIZE = 5
SHOP_REFRESH_COST = 2

# 玩家配置
PLAYER_MAX_HP = 100

# 游戏状态
GAME_STATE_PREPARE = 'prepare'
GAME_STATE_BATTLE = 'battle'
GAME_STATE_END = 'end'

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
GOLD = (255, 215, 0)
HP_GREEN = (0, 200, 0)
HP_RED = (200, 0, 0)

# 字体大小
FONT_SMALL = 16
FONT_MEDIUM = 24
FONT_LARGE = 36
FONT_TITLE = 48

# 按钮配置
BUTTON_WIDTH = 150
BUTTON_HEIGHT = 40
BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 160, 210)
BUTTON_TEXT_COLOR = WHITE

# 技能特效颜色
SKILL_EFFECT_COLORS = {
    '冲锋': (255, 100, 100),
    '多重射击': (100, 255, 100),
    '火球术': (255, 150, 50),
    '嘲讽': (150, 150, 255),
    '背刺': (200, 100, 200),
}

# 战斗配置 - 加快战斗速度
BATTLE_TICK_RATE = 200  # 毫秒（从500降低到200，加快战斗）
