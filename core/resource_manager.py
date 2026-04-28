# -*- coding: utf-8 -*-
"""
资源管理器 - 自动生成游戏所需的PNG素材
"""

import os
import pygame
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    UNIT_STATS, ENEMY_STATS, UNIT_COLORS, ENEMY_COLORS,
    SKILL_EFFECT_COLORS, CELL_SIZE, UNIT_SIZE,
    CELL_COLOR_LIGHT, CELL_COLOR_DARK,
    BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_COLOR,
    WHITE, BLACK, GRAY, GOLD, HP_GREEN, HP_RED,
    BORDER_COLOR
)


class ResourceManager:
    """资源管理器类 - 负责生成和管理所有游戏资源"""
    
    def __init__(self, assets_dir):
        """
        初始化资源管理器
        
        Args:
            assets_dir: 资源目录路径
        """
        self.assets_dir = assets_dir
        
        # 创建子目录
        self.unit_dir = os.path.join(assets_dir, 'units')
        self.enemy_dir = os.path.join(assets_dir, 'enemies')
        self.board_dir = os.path.join(assets_dir, 'board')
        self.ui_dir = os.path.join(assets_dir, 'ui')
        self.effects_dir = os.path.join(assets_dir, 'effects')
        
        for directory in [self.unit_dir, self.enemy_dir, self.board_dir, 
                         self.ui_dir, self.effects_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
        
        # 存储已加载的资源
        self.resources = {}
        
    def generate_all_resources(self):
        """生成所有游戏资源"""
        print("正在生成游戏资源...")
        
        # 生成棋盘格子
        self.generate_board_cells()
        
        # 生成玩家单位
        self.generate_player_units()
        
        # 生成敌人单位
        self.generate_enemy_units()
        
        # 生成UI元素
        self.generate_ui_elements()
        
        # 生成技能特效
        self.generate_skill_effects()
        
        print("所有资源生成完成！")
    
    def generate_board_cells(self):
        """生成棋盘格子"""
        # 浅色格子
        light_cell = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(light_cell, CELL_COLOR_LIGHT, (0, 0, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(light_cell, BORDER_COLOR, (0, 0, CELL_SIZE, CELL_SIZE), 2)
        pygame.image.save(light_cell, os.path.join(self.board_dir, 'cell_light.png'))
        
        # 深色格子
        dark_cell = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(dark_cell, CELL_COLOR_DARK, (0, 0, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(dark_cell, BORDER_COLOR, (0, 0, CELL_SIZE, CELL_SIZE), 2)
        pygame.image.save(dark_cell, os.path.join(self.board_dir, 'cell_dark.png'))
        
        # 选中格子
        selected_cell = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(selected_cell, (255, 200, 100, 200), (0, 0, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(selected_cell, (255, 150, 50), (0, 0, CELL_SIZE, CELL_SIZE), 3)
        pygame.image.save(selected_cell, os.path.join(self.board_dir, 'cell_selected.png'))
        
        # 高亮格子（可放置位置）
        highlight_cell = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(highlight_cell, (150, 200, 255, 180), (0, 0, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(highlight_cell, (100, 150, 255), (0, 0, CELL_SIZE, CELL_SIZE), 3)
        pygame.image.save(highlight_cell, os.path.join(self.board_dir, 'cell_highlight.png'))
        
        print("棋盘格子生成完成")
    
    def generate_player_units(self):
        """生成玩家单位"""
        for unit_type, stats in UNIT_STATS.items():
            color = UNIT_COLORS.get(unit_type, (150, 150, 150))
            self._generate_unit_image(unit_type, color, stats['name'], True)
        print("玩家单位生成完成")
    
    def generate_enemy_units(self):
        """生成敌人单位"""
        for enemy_type, stats in ENEMY_STATS.items():
            color = ENEMY_COLORS.get(enemy_type, (100, 100, 100))
            self._generate_unit_image(enemy_type, color, stats['name'], False)
        print("敌人单位生成完成")
    
    def _generate_unit_image(self, unit_type, color, name, is_player):
        """
        生成单个单位图像
        
        Args:
            unit_type: 单位类型
            color: 单位颜色
            name: 单位名称
            is_player: 是否为玩家单位
        """
        size = UNIT_SIZE
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 单位主体（圆形）
        center = (size // 2, size // 2)
        radius = size // 2 - 5
        
        # 绘制阴影
        shadow_color = tuple(max(0, c - 50) for c in color)
        pygame.draw.circle(surface, shadow_color, (center[0] + 3, center[1] + 3), radius)
        
        # 绘制主体
        pygame.draw.circle(surface, color, center, radius)
        
        # 绘制边框
        border_color = tuple(min(255, c + 50) for c in color)
        pygame.draw.circle(surface, border_color, center, radius, 3)
        
        # 玩家单位添加蓝色标识，敌人添加红色标识
        if is_player:
            pygame.draw.circle(surface, (50, 100, 200), center, radius - 8, 2)
        else:
            pygame.draw.circle(surface, (200, 50, 50), center, radius - 8, 2)
        
        # 绘制单位类型标识（简单的图标）
        if 'warrior' in unit_type:
            # 战士：剑图标
            pygame.draw.line(surface, WHITE, (size//2 - 10, size//2 - 15), 
                           (size//2 + 10, size//2 + 15), 4)
            pygame.draw.line(surface, WHITE, (size//2 - 10, size//2 + 15), 
                           (size//2 + 10, size//2 - 15), 4)
        elif 'archer' in unit_type:
            # 弓箭手：弓图标
            pygame.draw.arc(surface, WHITE, (size//2 - 12, size//2 - 15, 24, 30), 
                           -0.5, 3.6, 3)
            pygame.draw.line(surface, WHITE, (size//2, size//2 - 15), 
                           (size//2, size//2 + 15), 2)
        elif 'mage' in unit_type:
            # 法师：星星图标
            points = [
                (size//2, size//2 - 15),
                (size//2 + 5, size//2 - 5),
                (size//2 + 15, size//2 - 5),
                (size//2 + 7, size//2 + 2),
                (size//2 + 10, size//2 + 15),
                (size//2, size//2 + 7),
                (size//2 - 10, size//2 + 15),
                (size//2 - 7, size//2 + 2),
                (size//2 - 15, size//2 - 5),
                (size//2 - 5, size//2 - 5),
            ]
            pygame.draw.polygon(surface, WHITE, points, 2)
        elif 'tank' in unit_type:
            # 坦克：盾牌图标
            pygame.draw.rect(surface, WHITE, (size//2 - 12, size//2 - 12, 24, 24), 3)
            pygame.draw.line(surface, WHITE, (size//2, size//2 - 12), 
                           (size//2, size//2 + 12), 2)
            pygame.draw.line(surface, WHITE, (size//2 - 12, size//2), 
                           (size//2 + 12, size//2), 2)
        elif 'assassin' in unit_type:
            # 刺客：匕首图标
            pygame.draw.polygon(surface, WHITE, [
                (size//2, size//2 - 18),
                (size//2 + 6, size//2 + 10),
                (size//2, size//2 + 5),
                (size//2 - 6, size//2 + 10)
            ], 2)
        else:
            # 其他单位：简单的点
            pygame.draw.circle(surface, WHITE, center, 5)
        
        # 保存图像
        if is_player:
            filepath = os.path.join(self.unit_dir, f'{unit_type}.png')
        else:
            filepath = os.path.join(self.enemy_dir, f'{unit_type}.png')
        
        pygame.image.save(surface, filepath)
    
    def generate_ui_elements(self):
        """生成UI元素"""
        # 生成按钮
        self._generate_button('buy', '购买', (0, 200, 100))
        self._generate_button('refresh', '刷新', (100, 150, 255))
        self._generate_button('start_battle', '开始战斗', (255, 150, 0))
        self._generate_button('next_turn', '下一回合', (0, 200, 200))
        self._generate_button('restart', '重新开始', (200, 100, 100))
        self._generate_button('exit', '退出', (150, 150, 150))
        
        # 生成金币图标
        self._generate_gold_icon()
        
        # 生成生命值条
        self._generate_health_bars()
        
        # 生成商店背景
        self._generate_shop_background()
        
        print("UI元素生成完成")
    
    def _generate_button(self, button_id, text, color):
        """
        生成按钮图像
        
        Args:
            button_id: 按钮ID
            text: 按钮文字
            color: 按钮颜色
        """
        # 普通状态
        surface = pygame.Surface((BUTTON_WIDTH, BUTTON_HEIGHT), pygame.SRCALPHA)
        
        # 绘制按钮主体
        pygame.draw.rect(surface, color, (0, 0, BUTTON_WIDTH, BUTTON_HEIGHT), border_radius=8)
        pygame.draw.rect(surface, tuple(min(255, c + 30) for c in color), 
                        (0, 0, BUTTON_WIDTH, BUTTON_HEIGHT), 2, border_radius=8)
        
        # 保存
        pygame.image.save(surface, os.path.join(self.ui_dir, f'button_{button_id}.png'))
        
        # 悬停状态
        hover_surface = pygame.Surface((BUTTON_WIDTH, BUTTON_HEIGHT), pygame.SRCALPHA)
        hover_color = tuple(min(255, c + 40) for c in color)
        pygame.draw.rect(hover_surface, hover_color, (0, 0, BUTTON_WIDTH, BUTTON_HEIGHT), 
                        border_radius=8)
        pygame.draw.rect(hover_surface, tuple(min(255, c + 50) for c in color), 
                        (0, 0, BUTTON_WIDTH, BUTTON_HEIGHT), 2, border_radius=8)
        pygame.image.save(hover_surface, os.path.join(self.ui_dir, f'button_{button_id}_hover.png'))
    
    def _generate_gold_icon(self):
        """生成金币图标"""
        size = 30
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        center = (size // 2, size // 2)
        radius = size // 2 - 2
        
        # 金币外圈
        pygame.draw.circle(surface, GOLD, center, radius)
        pygame.draw.circle(surface, (200, 165, 0), center, radius, 2)
        
        # 金币内圈
        pygame.draw.circle(surface, (255, 230, 150), center, radius - 4, 2)
        
        # 金币符号
        pygame.draw.circle(surface, (200, 165, 0), center, 6)
        
        pygame.image.save(surface, os.path.join(self.ui_dir, 'gold_icon.png'))
    
    def _generate_health_bars(self):
        """生成生命值条"""
        width = 60
        height = 8
        
        # 背景条
        bg_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surface, (50, 50, 50), (0, 0, width, height))
        pygame.draw.rect(bg_surface, WHITE, (0, 0, width, height), 1)
        pygame.image.save(bg_surface, os.path.join(self.ui_dir, 'hp_bar_bg.png'))
        
        # 绿色生命值条
        green_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(green_surface, HP_GREEN, (0, 0, width, height))
        pygame.image.save(green_surface, os.path.join(self.ui_dir, 'hp_bar_green.png'))
        
        # 红色生命值条
        red_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(red_surface, HP_RED, (0, 0, width, height))
        pygame.image.save(red_surface, os.path.join(self.ui_dir, 'hp_bar_red.png'))
    
    def _generate_shop_background(self):
        """生成商店背景"""
        width = 500
        height = 120
        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 半透明背景
        pygame.draw.rect(surface, (50, 50, 70, 230), (0, 0, width, height), border_radius=10)
        pygame.draw.rect(surface, (80, 80, 120), (0, 0, width, height), 2, border_radius=10)
        
        pygame.image.save(surface, os.path.join(self.ui_dir, 'shop_background.png'))
    
    def generate_skill_effects(self):
        """生成技能特效"""
        for skill_name, color in SKILL_EFFECT_COLORS.items():
            self._generate_skill_effect(skill_name, color)
        print("技能特效生成完成")
    
    def _generate_skill_effect(self, skill_name, color):
        """
        生成技能特效
        
        Args:
            skill_name: 技能名称
            color: 特效颜色
        """
        # 生成不同大小的特效图像
        sizes = [30, 50, 70]
        
        for size in sizes:
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            center = (size // 2, size // 2)
            
            # 同心圆效果
            for i in range(3):
                radius = (size // 2 - 5) * (i + 1) // 3
                alpha = 255 - i * 60
                effect_color = tuple(list(color) + [alpha])
                pygame.draw.circle(surface, effect_color, center, radius, 3)
            
            # 中心点
            pygame.draw.circle(surface, color, center, 5)
            
            # 保存
            filename = f'effect_{skill_name}_{size}.png'.replace(' ', '_')
            pygame.image.save(surface, os.path.join(self.effects_dir, filename))
    
    def load_all_resources(self):
        """加载所有已生成的资源"""
        print("正在加载游戏资源...")
        
        # 初始化pygame（如果还没有初始化）
        if not pygame.get_init():
            pygame.init()
        
        # 加载棋盘格子
        self.resources['board'] = {}
        for cell_type in ['light', 'dark', 'selected', 'highlight']:
            path = os.path.join(self.board_dir, f'cell_{cell_type}.png')
            if os.path.exists(path):
                self.resources['board'][cell_type] = pygame.image.load(path).convert_alpha()
        
        # 加载玩家单位
        self.resources['units'] = {}
        for unit_type in UNIT_STATS.keys():
            path = os.path.join(self.unit_dir, f'{unit_type}.png')
            if os.path.exists(path):
                self.resources['units'][unit_type] = pygame.image.load(path).convert_alpha()
        
        # 加载敌人单位
        self.resources['enemies'] = {}
        for enemy_type in ENEMY_STATS.keys():
            path = os.path.join(self.enemy_dir, f'{enemy_type}.png')
            if os.path.exists(path):
                self.resources['enemies'][enemy_type] = pygame.image.load(path).convert_alpha()
        
        # 加载UI元素
        self.resources['ui'] = {}
        
        # 加载按钮
        button_ids = ['buy', 'refresh', 'start_battle', 'next_turn', 'restart', 'exit']
        for button_id in button_ids:
            for state in ['', '_hover']:
                path = os.path.join(self.ui_dir, f'button_{button_id}{state}.png')
                if os.path.exists(path):
                    key = f'button_{button_id}{state}'
                    self.resources['ui'][key] = pygame.image.load(path).convert_alpha()
        
        # 加载其他UI元素
        ui_elements = ['gold_icon', 'hp_bar_bg', 'hp_bar_green', 'hp_bar_red', 'shop_background']
        for element in ui_elements:
            path = os.path.join(self.ui_dir, f'{element}.png')
            if os.path.exists(path):
                self.resources['ui'][element] = pygame.image.load(path).convert_alpha()
        
        # 加载技能特效
        self.resources['effects'] = {}
        for skill_name in SKILL_EFFECT_COLORS.keys():
            for size in [30, 50, 70]:
                filename = f'effect_{skill_name}_{size}.png'.replace(' ', '_')
                path = os.path.join(self.effects_dir, filename)
                if os.path.exists(path):
                    key = f'{skill_name}_{size}'.replace(' ', '_')
                    self.resources['effects'][key] = pygame.image.load(path).convert_alpha()
        
        print("所有资源加载完成！")
        return self.resources
    
    def get_resource(self, category, key):
        """
        获取指定资源
        
        Args:
            category: 资源类别
            key: 资源键名
        
        Returns:
            资源对象，如果不存在则返回None
        """
        return self.resources.get(category, {}).get(key)


# 测试资源生成器
if __name__ == '__main__':
    pygame.init()
    
    assets_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'assets')
    rm = ResourceManager(assets_dir)
    rm.generate_all_resources()
    rm.load_all_resources()
    
    print("资源管理器测试完成！")
