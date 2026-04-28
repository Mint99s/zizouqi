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

# 单位基础属性 - 平衡性调整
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
        'skill_damage': 30,  # 从40降低
        'skill_cooldown': 7,  # 从5增加
        'description': '近战单位，攻击力强'
    },
    'archer': {
        'name': '弓箭手',
        'cost': 3,
        'hp': 60,
        'attack': 25,  # 从30降低
        'defense': 5,
        'speed': 4,
        'range': 4,
        'skill': '多重射击',
        'skill_damage': 35,  # 从50降低
        'skill_cooldown': 8,  # 从6增加
        'description': '远程单位，射程远'
    },
    'mage': {
        'name': '法师',
        'cost': 4,
        'hp': 50,
        'attack': 30,  # 从35降低
        'defense': 3,
        'speed': 3,
        'range': 3,
        'skill': '火球术',
        'skill_damage': 50,  # 从70降低
        'skill_cooldown': 9,  # 从7增加
        'description': '魔法单位，伤害高'
    },
    'tank': {
        'name': '坦克',
        'cost': 4,
        'hp': 120,  # 从150降低
        'attack': 12,  # 从15降低
        'defense': 20,  # 从25降低
        'speed': 2,
        'range': 1,
        'skill': '嘲讽',
        'skill_damage': 0,
        'skill_cooldown': 10,  # 从8增加
        'description': '防御单位，生命值高'
    },
    'assassin': {
        'name': '刺客',
        'cost': 5,
        'hp': 60,  # 从70降低
        'attack': 35,  # 从45降低
        'defense': 5,
        'speed': 6,  # 从8降低
        'range': 1,
        'skill': '背刺',
        'skill_damage': 60,  # 从90降低
        'skill_cooldown': 8,  # 从6增加
        'description': '敏捷单位，暴击率高'
    },
}

# 敌人波次配置 - 平衡性调整（增加敌人数量，降低奖励）
ENEMY_WAVES = [
    {
        'wave': 1,
        'enemies': [
            {'type': 'goblin', 'count': 5},  # 从3增加到5
        ],
        'reward': 5  # 从10降低
    },
    {
        'wave': 2,
        'enemies': [
            {'type': 'goblin', 'count': 6},  # 从4增加到6
            {'type': 'orc', 'count': 2},     # 从1增加到2
        ],
        'reward': 8  # 从15降低
    },
    {
        'wave': 3,
        'enemies': [
            {'type': 'orc', 'count': 5},     # 从3增加到5
            {'type': 'goblin', 'count': 4},  # 从2增加到4
        ],
        'reward': 10  # 从20降低
    },
    {
        'wave': 4,
        'enemies': [
            {'type': 'skeleton', 'count': 6},  # 从4增加到6
            {'type': 'orc', 'count': 3},       # 从2增加到3
        ],
        'reward': 12  # 从25降低
    },
    {
        'wave': 5,
        'enemies': [
            {'type': 'skeleton', 'count': 7},  # 从5增加到7
            {'type': 'demon', 'count': 2},     # 从1增加到2
        ],
        'reward': 15  # 从30降低
    },
    {
        'wave': 6,
        'enemies': [
            {'type': 'demon', 'count': 5},     # 从3增加到5
            {'type': 'skeleton', 'count': 5},  # 从3增加到5
        ],
        'reward': 18  # 从35降低
    },
    {
        'wave': 7,
        'enemies': [
            {'type': 'demon', 'count': 6},     # 从4增加到6
            {'type': 'orc', 'count': 4},       # 从2增加到4
        ],
        'reward': 20  # 从40降低
    },
    {
        'wave': 8,
        'enemies': [
            {'type': 'dragon', 'count': 2},    # 从1增加到2
            {'type': 'demon', 'count': 4},     # 从2增加到4
        ],
        'reward': 25  # 从50降低
    },
    {
        'wave': 9,
        'enemies': [
            {'type': 'dragon', 'count': 3},     # 从2增加到3
            {'type': 'skeleton', 'count': 6},   # 从4增加到6
        ],
        'reward': 30  # 从60降低
    },
    {
        'wave': 10,
        'enemies': [
            {'type': 'dragon', 'count': 5},    # 从3增加到5
            {'type': 'demon', 'count': 5},     # 从3增加到5
        ],
        'reward': 50  # 从100降低
    },
]

# 敌人属性 - 平衡性调整（大幅增强敌人，添加技能）
ENEMY_STATS = {
    'goblin': {
        'name': '哥布林',
        'hp': 80,      # 从50增加
        'attack': 22,  # 从15增加
        'defense': 8,  # 从5增加
        'speed': 6,    # 从5增加
        'range': 1,
        'reward': 1,   # 从2降低
        # 添加技能
        'skill': '群体攻击',
        'skill_damage': 15,
        'skill_cooldown': 5,
    },
    'orc': {
        'name': '兽人',
        'hp': 130,     # 从80增加
        'attack': 30,  # 从20增加
        'defense': 18, # 从10增加
        'speed': 4,    # 从3增加
        'range': 1,
        'reward': 2,   # 从3降低
        # 添加技能
        'skill': '狂暴打击',
        'skill_damage': 25,
        'skill_cooldown': 6,
    },
    'skeleton': {
        'name': '骷髅兵',
        'hp': 100,     # 从60增加
        'attack': 28,  # 从18增加
        'defense': 6,  # 从3增加
        'speed': 5,    # 从4增加
        'range': 2,
        'reward': 2,   # 从3降低
        # 添加技能
        'skill': '骨矛',
        'skill_damage': 20,
        'skill_cooldown': 5,
    },
    'demon': {
        'name': '恶魔',
        'hp': 160,     # 从100增加
        'attack': 40,  # 从25增加
        'defense': 20, # 从12增加
        'speed': 5,    # 从4增加
        'range': 2,
        'reward': 3,   # 从5降低
        # 添加技能
        'skill': '暗影冲击',
        'skill_damage': 35,
        'skill_cooldown': 6,
    },
    'dragon': {
        'name': '龙',
        'hp': 350,     # 从200增加
        'attack': 60,  # 从40增加
        'defense': 30, # 从20增加
        'speed': 4,    # 从3增加
        'range': 3,
        'reward': 5,   # 从10降低
        # 添加技能
        'skill': '龙息',
        'skill_damage': 50,
        'skill_cooldown': 7,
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
    # 玩家技能
    '冲锋': (255, 100, 100),
    '多重射击': (100, 255, 100),
    '火球术': (255, 150, 50),
    '嘲讽': (150, 150, 255),
    '背刺': (200, 100, 200),
    # 敌人技能
    '群体攻击': (150, 200, 100),
    '狂暴打击': (200, 100, 50),
    '骨矛': (200, 200, 200),
    '暗影冲击': (100, 50, 150),
    '龙息': (255, 100, 0),
    '普通攻击': (150, 150, 150),
}

# 战斗配置 - 加快战斗速度
BATTLE_TICK_RATE = 200  # 毫秒（从500降低到200，加快战斗）
