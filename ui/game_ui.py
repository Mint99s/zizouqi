# -*- coding: utf-8 -*-
"""
游戏UI界面系统 - 负责绘制游戏界面和处理用户输入
"""

import sys
import os
import pygame

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, UNIT_SIZE, CELL_SIZE,
    BOARD_X, BOARD_Y, BOARD_ROWS, BOARD_COLS,
    BATTLE_BOARD_X, BATTLE_BOARD_Y, BATTLE_BOARD_ROWS, BATTLE_BOARD_COLS, BATTLE_CELL_SIZE,
    WHITE, BLACK, GRAY, LIGHT_GRAY, DARK_GRAY, GOLD, HP_GREEN, HP_RED,
    FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_TITLE,
    BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_COLOR, BUTTON_HOVER_COLOR, BUTTON_TEXT_COLOR,
    SHOP_REFRESH_COST, GAME_STATE_PREPARE, GAME_STATE_BATTLE, GAME_STATE_END,
    BORDER_COLOR, UI_BACKGROUND_COLOR, BACKGROUND_COLOR
)


class GameUI:
    """游戏UI类"""
    
    def __init__(self, screen, resource_manager):
        """
        初始化游戏UI
        
        Args:
            screen: Pygame屏幕对象
            resource_manager: 资源管理器
        """
        self.screen = screen
        self.resource_manager = resource_manager
        self.resources = resource_manager.resources
        
        # 字体
        pygame.font.init()
        self.font_small = pygame.font.Font(None, FONT_SMALL)
        self.font_medium = pygame.font.Font(None, FONT_MEDIUM)
        self.font_large = pygame.font.Font(None, FONT_LARGE)
        self.font_title = pygame.font.Font(None, FONT_TITLE)
        
        # 尝试使用中文字体
        try:
            # 尝试加载系统中文字体
            font_paths = [
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/msyh.ttc",     # 微软雅黑
                "C:/Windows/Fonts/simsun.ttc",   # 宋体
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    self.font_small = pygame.font.Font(font_path, FONT_SMALL)
                    self.font_medium = pygame.font.Font(font_path, FONT_MEDIUM)
                    self.font_large = pygame.font.Font(font_path, FONT_LARGE)
                    self.font_title = pygame.font.Font(font_path, FONT_TITLE)
                    break
        except Exception:
            pass
        
        # 按钮区域
        self.buttons = {}
        self._setup_buttons()
        
        # 商店位置
        self.shop_x = 50
        self.shop_y = SCREEN_HEIGHT - 150
        self.shop_unit_size = 70
        self.shop_spacing = 15
        
        # 替补席位置
        self.bench_x = 50
        self.bench_y = SCREEN_HEIGHT - 250
        self.bench_unit_size = 60
        self.bench_spacing = 10
        
        # 战斗日志区域
        self.battle_log_x = SCREEN_WIDTH - 300
        self.battle_log_y = 100
        self.battle_log_width = 280
        self.battle_log_height = 400
        self.battle_log_max_lines = 15
    
    def _setup_buttons(self):
        """设置按钮区域"""
        button_y = SCREEN_HEIGHT - 60
        spacing = 20
        
        # 刷新商店按钮
        self.buttons['refresh'] = {
            'x': 50,
            'y': button_y,
            'width': 120,
            'height': BUTTON_HEIGHT,
            'text': f'刷新 ({SHOP_REFRESH_COST}金)',
            'hover': False,
            'enabled': True
        }
        
        # 开始战斗按钮
        self.buttons['start_battle'] = {
            'x': self.buttons['refresh']['x'] + self.buttons['refresh']['width'] + spacing,
            'y': button_y,
            'width': 120,
            'height': BUTTON_HEIGHT,
            'text': '开始战斗',
            'hover': False,
            'enabled': True
        }
        
        # 重新开始按钮
        self.buttons['restart'] = {
            'x': SCREEN_WIDTH // 2 - 80,
            'y': SCREEN_HEIGHT // 2 + 50,
            'width': 160,
            'height': BUTTON_HEIGHT,
            'text': '重新开始',
            'hover': False,
            'enabled': True
        }
    
    def update_button_hover(self, mouse_pos):
        """
        更新按钮悬停状态
        
        Args:
            mouse_pos: 鼠标位置 (x, y)
        """
        mouse_x, mouse_y = mouse_pos
        
        for button_id, button in self.buttons.items():
            if not button.get('enabled', True):
                button['hover'] = False
                continue
            
            button['hover'] = (
                button['x'] <= mouse_x < button['x'] + button['width'] and
                button['y'] <= mouse_y < button['y'] + button['height']
            )
    
    def get_clicked_button(self, mouse_pos):
        """
        获取被点击的按钮
        
        Args:
            mouse_pos: 鼠标位置 (x, y)
        
        Returns:
            str: 按钮ID，如果没有则返回None
        """
        mouse_x, mouse_y = mouse_pos
        
        for button_id, button in self.buttons.items():
            if not button.get('enabled', True):
                continue
            
            if (button['x'] <= mouse_x < button['x'] + button['width'] and
                button['y'] <= mouse_y < button['y'] + button['height']):
                return button_id
        
        return None
    
    def draw_background(self):
        """绘制背景"""
        self.screen.fill(BACKGROUND_COLOR)
    
    def draw_prepare_board(self, prepare_board, selected_cell=None, highlighted_cells=None):
        """
        绘制准备阶段棋盘
        
        Args:
            prepare_board: 准备阶段棋盘
            selected_cell: 选中的格子
            highlighted_cells: 高亮的格子列表
        """
        # 绘制格子
        for row in range(BOARD_ROWS):
            for col in range(BOARD_COLS):
                cell = prepare_board.cells[row][col]
                x = BOARD_X + col * CELL_SIZE
                y = BOARD_Y + row * CELL_SIZE
                
                # 选择格子图像
                if selected_cell and selected_cell.row == row and selected_cell.col == col:
                    cell_image = self.resources.get('board', {}).get('selected')
                elif highlighted_cells and (row, col) in highlighted_cells:
                    cell_image = self.resources.get('board', {}).get('highlight')
                elif cell.is_light:
                    cell_image = self.resources.get('board', {}).get('light')
                else:
                    cell_image = self.resources.get('board', {}).get('dark')
                
                if cell_image:
                    self.screen.blit(cell_image, (x, y))
                else:
                    # 备用绘制方式
                    color = (200, 200, 200) if cell.is_light else (150, 150, 150)
                    pygame.draw.rect(self.screen, color, (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, BORDER_COLOR, (x, y, CELL_SIZE, CELL_SIZE), 2)
                
                # 绘制玩家侧/敌人侧标识（上下布局）
                # 下半部分是玩家侧，上半部分是敌人侧
                if row >= BOARD_ROWS // 2:
                    # 玩家侧：蓝色边框
                    pygame.draw.rect(self.screen, (50, 100, 200, 100), 
                                   (x, y, CELL_SIZE, CELL_SIZE), 2)
                else:
                    # 敌人侧：红色边框
                    pygame.draw.rect(self.screen, (200, 50, 50, 100), 
                                   (x, y, CELL_SIZE, CELL_SIZE), 2)
                
                # 绘制单位
                if cell.unit:
                    self._draw_unit(cell.unit, x + CELL_SIZE // 2, y + CELL_SIZE // 2, 
                                   scale=0.9)
    
    def draw_battle_board(self, battle_board):
        """
        绘制战斗阶段棋盘
        
        Args:
            battle_board: 战斗阶段棋盘
        """
        # 绘制格子
        for row in range(BATTLE_BOARD_ROWS):
            for col in range(BATTLE_BOARD_COLS):
                cell = battle_board.cells[row][col]
                x = BATTLE_BOARD_X + col * BATTLE_CELL_SIZE
                y = BATTLE_BOARD_Y + row * BATTLE_CELL_SIZE
                
                # 绘制格子
                is_light = (row + col) % 2 == 0
                if is_light:
                    color = (180, 200, 180)
                else:
                    color = (140, 170, 140)
                
                pygame.draw.rect(self.screen, color, (x, y, BATTLE_CELL_SIZE, BATTLE_CELL_SIZE))
                pygame.draw.rect(self.screen, BORDER_COLOR, (x, y, BATTLE_CELL_SIZE, BATTLE_CELL_SIZE), 1)
                
                # 玩家侧/敌人侧标识（上下布局）
                # 下半部分是玩家侧，上半部分是敌人侧
                if row >= BATTLE_BOARD_ROWS // 2:
                    pygame.draw.rect(self.screen, (50, 100, 200, 50), 
                                   (x, y, BATTLE_CELL_SIZE, BATTLE_CELL_SIZE), 2)
                else:
                    pygame.draw.rect(self.screen, (200, 50, 50, 50), 
                                   (x, y, BATTLE_CELL_SIZE, BATTLE_CELL_SIZE), 2)
                
                # 绘制单位
                if cell.unit:
                    self._draw_unit(cell.unit, cell.unit.x, cell.unit.y, 
                                   scale=0.7, is_battle=True)
    
    def _draw_unit(self, unit, x, y, scale=1.0, is_battle=False):
        """
        绘制单位
        
        Args:
            unit: 单位对象
            x: X坐标（中心）
            y: Y坐标（中心）
            scale: 缩放比例
            is_battle: 是否为战斗模式
        """
        # 获取单位图像
        if unit.is_player:
            unit_image = self.resources.get('units', {}).get(unit.unit_type)
        else:
            unit_image = self.resources.get('enemies', {}).get(unit.unit_type)
        
        if unit_image:
            # 缩放图像
            scaled_size = int(UNIT_SIZE * scale)
            if scaled_size != UNIT_SIZE:
                unit_image = pygame.transform.scale(unit_image, (scaled_size, scaled_size))
            
            # 绘制图像
            image_rect = unit_image.get_rect(center=(x, y))
            self.screen.blit(unit_image, image_rect)
        else:
            # 备用绘制方式
            radius = int(UNIT_SIZE * scale / 2 - 5)
            pygame.draw.circle(self.screen, unit.color, (x, y), radius)
            pygame.draw.circle(self.screen, WHITE, (x, y), radius, 2)
        
        # 绘制生命值条
        if is_battle:
            self._draw_health_bar(unit, x, y - int(UNIT_SIZE * scale / 2) - 10)
        
        # 绘制技能特效（如果技能激活）
        if unit.skill and unit.skill.is_active:
            self._draw_skill_effect(unit, x, y)
    
    def _draw_health_bar(self, unit, x, y, width=50, height=6):
        """
        绘制生命值条
        
        Args:
            unit: 单位对象
            x: X坐标（中心）
            y: Y坐标（顶部）
            width: 宽度
            height: 高度
        """
        hp_percent = unit.get_hp_percentage()
        bar_x = x - width // 2
        
        # 背景
        pygame.draw.rect(self.screen, DARK_GRAY, (bar_x, y, width, height))
        
        # 生命值
        hp_color = unit.get_hp_bar_color()
        hp_width = int(width * hp_percent)
        pygame.draw.rect(self.screen, hp_color, (bar_x, y, hp_width, height))
        
        # 边框
        pygame.draw.rect(self.screen, WHITE, (bar_x, y, width, height), 1)
    
    def _draw_skill_effect(self, unit, x, y):
        """
        绘制技能特效
        
        Args:
            unit: 单位对象
            x: X坐标
            y: Y坐标
        """
        effect_key = f"{unit.skill.name}_50".replace(' ', '_')
        effect_image = self.resources.get('effects', {}).get(effect_key)
        
        if effect_image:
            effect_rect = effect_image.get_rect(center=(x, y))
            self.screen.blit(effect_image, effect_rect)
        else:
            # 备用绘制方式
            pygame.draw.circle(self.screen, (255, 255, 0, 128), (x, y), 30, 3)
    
    def draw_shop(self, shop, gold):
        """
        绘制商店
        
        Args:
            shop: 商店对象
            gold: 当前金币数
        """
        # 绘制商店背景
        shop_bg = self.resources.get('ui', {}).get('shop_background')
        if shop_bg:
            self.screen.blit(shop_bg, (self.shop_x - 10, self.shop_y - 10))
        else:
            pygame.draw.rect(self.screen, UI_BACKGROUND_COLOR, 
                           (self.shop_x - 10, self.shop_y - 10, 
                            self.shop_unit_size * 5 + self.shop_spacing * 4 + 20, 
                            self.shop_unit_size + 40), 
                           border_radius=10)
        
        # 绘制商店标题
        title_text = self.font_medium.render("商店", True, GOLD)
        title_rect = title_text.get_rect(x=self.shop_x, y=self.shop_y - 30)
        self.screen.blit(title_text, title_rect)
        
        # 绘制商店物品
        for i, item in enumerate(shop.items):
            x = self.shop_x + i * (self.shop_unit_size + self.shop_spacing)
            y = self.shop_y
            
            # 更新物品位置
            item.x = x
            item.y = y
            item.width = self.shop_unit_size
            item.height = self.shop_unit_size
            
            # 绘制物品背景
            can_afford = item.is_affordable(gold)
            bg_color = (80, 120, 80) if can_afford else (80, 80, 80)
            
            pygame.draw.rect(self.screen, bg_color, (x, y, self.shop_unit_size, self.shop_unit_size))
            pygame.draw.rect(self.screen, GOLD if can_afford else GRAY, 
                           (x, y, self.shop_unit_size, self.shop_unit_size), 2)
            
            # 锁定标识
            if item.is_locked:
                lock_text = self.font_small.render("锁", True, (255, 100, 100))
                lock_rect = lock_text.get_rect(topleft=(x + 2, y + 2))
                self.screen.blit(lock_text, lock_rect)
            
            # 获取单位图像
            unit_image = self.resources.get('units', {}).get(item.unit_type)
            if unit_image:
                scaled_image = pygame.transform.scale(unit_image, 
                    (int(self.shop_unit_size * 0.8), int(self.shop_unit_size * 0.8)))
                image_rect = scaled_image.get_rect(center=(x + self.shop_unit_size // 2, 
                                                          y + self.shop_unit_size // 2))
                self.screen.blit(scaled_image, image_rect)
            
            # 绘制价格
            price_text = self.font_small.render(f"{item.cost}金", True, GOLD)
            price_rect = price_text.get_rect(center=(x + self.shop_unit_size // 2, 
                                                      y + self.shop_unit_size + 5))
            self.screen.blit(price_text, price_rect)
    
    def draw_bench(self, prepare_board):
        """
        绘制替补席
        
        Args:
            prepare_board: 准备阶段棋盘
        """
        if not prepare_board.bench_units:
            return
        
        # 绘制替补席背景
        bench_width = len(prepare_board.bench_units) * (self.bench_unit_size + self.bench_spacing) - self.bench_spacing
        pygame.draw.rect(self.screen, UI_BACKGROUND_COLOR, 
                        (self.bench_x - 5, self.bench_y - 5, 
                         bench_width + 10, self.bench_unit_size + 10), 
                        border_radius=8)
        pygame.draw.rect(self.screen, BORDER_COLOR, 
                        (self.bench_x - 5, self.bench_y - 5, 
                         bench_width + 10, self.bench_unit_size + 10), 
                        1, border_radius=8)
        
        # 绘制替补席标题
        title_text = self.font_small.render("替补席", True, LIGHT_GRAY)
        title_rect = title_text.get_rect(x=self.bench_x, y=self.bench_y - 25)
        self.screen.blit(title_text, title_rect)
        
        # 绘制替补单位
        for i, unit in enumerate(prepare_board.bench_units):
            x = self.bench_x + i * (self.bench_unit_size + self.bench_spacing)
            y = self.bench_y
            
            # 绘制单位
            unit_image = self.resources.get('units', {}).get(unit.unit_type)
            if unit_image:
                scaled_image = pygame.transform.scale(unit_image, 
                    (self.bench_unit_size, self.bench_unit_size))
                self.screen.blit(scaled_image, (x, y))
            else:
                pygame.draw.rect(self.screen, unit.color, 
                               (x, y, self.bench_unit_size, self.bench_unit_size))
                pygame.draw.rect(self.screen, WHITE, 
                               (x, y, self.bench_unit_size, self.bench_unit_size), 2)
    
    def draw_dragged_unit(self, drag_manager, mouse_pos):
        """
        绘制拖拽中的单位
        
        Args:
            drag_manager: 拖拽管理器
            mouse_pos: 鼠标位置
        """
        if not drag_manager.is_dragging or not drag_manager.dragged_unit:
            return
        
        mouse_x, mouse_y = mouse_pos
        unit = drag_manager.dragged_unit
        
        # 获取单位图像
        if unit.is_player:
            unit_image = self.resources.get('units', {}).get(unit.unit_type)
        else:
            unit_image = self.resources.get('enemies', {}).get(unit.unit_type)
        
        # 绘制在鼠标位置（半透明）
        if unit_image:
            # 半透明效果
            unit_image = unit_image.copy()
            unit_image.set_alpha(200)
            
            image_rect = unit_image.get_rect(center=(mouse_x, mouse_y))
            self.screen.blit(unit_image, image_rect)
        else:
            # 备用绘制
            radius = UNIT_SIZE // 2 - 5
            pygame.draw.circle(self.screen, (*unit.color[:3], 200), 
                             (mouse_x, mouse_y), radius)
    
    def draw_hud(self, economy, health_system, turn_manager, wave_manager, game_state):
        """
        绘制HUD（顶部状态栏）
        
        Args:
            economy: 经济系统
            health_system: 生命值系统
            turn_manager: 回合管理器
            wave_manager: 波次管理器
            game_state: 游戏状态
        """
        # 绘制顶部背景
        pygame.draw.rect(self.screen, UI_BACKGROUND_COLOR, (0, 0, SCREEN_WIDTH, 80))
        pygame.draw.rect(self.screen, BORDER_COLOR, (0, 0, SCREEN_WIDTH, 80), 2)
        
        # 左侧：金币信息
        gold_icon = self.resources.get('ui', {}).get('gold_icon')
        if gold_icon:
            self.screen.blit(gold_icon, (30, 20))
        
        gold_text = self.font_large.render(f"{economy.gold}", True, GOLD)
        gold_rect = gold_text.get_rect(x=70, y=15)
        self.screen.blit(gold_text, gold_rect)
        
        # 利息提示
        next_interest = economy.get_next_interest_amount()
        interest_text = self.font_small.render(f"利息: +{next_interest}", True, LIGHT_GRAY)
        interest_rect = interest_text.get_rect(x=70, y=50)
        self.screen.blit(interest_text, interest_rect)
        
        # 中间：回合和波次信息
        round_text = self.font_large.render(f"第 {turn_manager.current_round} 回合", True, WHITE)
        round_rect = round_text.get_rect(centerx=SCREEN_WIDTH // 2, y=10)
        self.screen.blit(round_text, round_rect)
        
        # 游戏状态
        state_text = "准备阶段" if game_state == GAME_STATE_PREPARE else "战斗阶段"
        if game_state == GAME_STATE_END:
            state_text = "游戏结束"
        state_color = GOLD if game_state == GAME_STATE_PREPARE else (255, 100, 100)
        state_display = self.font_medium.render(state_text, True, state_color)
        state_rect = state_display.get_rect(centerx=SCREEN_WIDTH // 2, y=50)
        self.screen.blit(state_display, state_rect)
        
        # 右侧：玩家生命值和连胜连败
        # 生命值条
        hp_width = 200
        hp_height = 25
        hp_x = SCREEN_WIDTH - hp_width - 30
        hp_y = 20
        
        pygame.draw.rect(self.screen, DARK_GRAY, (hp_x, hp_y, hp_width, hp_height))
        
        hp_percent = health_system.get_hp_percentage()
        hp_color = HP_GREEN if hp_percent > 0.5 else (HP_RED if hp_percent < 0.25 else (255, 200, 0))
        hp_fill_width = int(hp_width * hp_percent)
        pygame.draw.rect(self.screen, hp_color, (hp_x, hp_y, hp_fill_width, hp_height))
        
        pygame.draw.rect(self.screen, WHITE, (hp_x, hp_y, hp_width, hp_height), 2)
        
        # 生命值数字
        hp_text = self.font_medium.render(f"{health_system.current_hp}/{health_system.max_hp}", True, WHITE)
        hp_text_rect = hp_text.get_rect(centerx=hp_x + hp_width // 2, centery=hp_y + hp_height // 2)
        self.screen.blit(hp_text, hp_text_rect)
        
        # 连胜/连败
        if economy.winning_streak > 1:
            streak_text = self.font_small.render(f"连胜: {economy.winning_streak}", True, GOLD)
        elif economy.losing_streak > 1:
            streak_text = self.font_small.render(f"连败: {economy.losing_streak}", True, (255, 100, 100))
        else:
            streak_text = self.font_small.render("", True, WHITE)
        
        streak_rect = streak_text.get_rect(x=hp_x, y=hp_y + hp_height + 5)
        self.screen.blit(streak_text, streak_rect)
    
    def draw_buttons(self, game_state):
        """
        绘制按钮
        
        Args:
            game_state: 游戏状态
        """
        # 根据游戏状态决定显示哪些按钮
        if game_state == GAME_STATE_PREPARE:
            # 准备阶段显示刷新和开始战斗按钮
            for button_id in ['refresh', 'start_battle']:
                if button_id in self.buttons:
                    self._draw_button(self.buttons[button_id])
        elif game_state == GAME_STATE_END:
            # 游戏结束显示重新开始按钮
            if 'restart' in self.buttons:
                self._draw_button(self.buttons['restart'])
    
    def _draw_button(self, button):
        """
        绘制单个按钮
        
        Args:
            button: 按钮信息字典
        """
        color = BUTTON_HOVER_COLOR if button['hover'] else BUTTON_COLOR
        
        # 绘制按钮背景
        pygame.draw.rect(self.screen, color, 
                        (button['x'], button['y'], button['width'], button['height']), 
                        border_radius=8)
        pygame.draw.rect(self.screen, WHITE, 
                        (button['x'], button['y'], button['width'], button['height']), 
                        2, border_radius=8)
        
        # 绘制按钮文字
        text = self.font_medium.render(button['text'], True, BUTTON_TEXT_COLOR)
        text_rect = text.get_rect(centerx=button['x'] + button['width'] // 2,
                                   centery=button['y'] + button['height'] // 2)
        self.screen.blit(text, text_rect)
    
    def draw_battle_log(self, turn_manager):
        """
        绘制战斗日志
        
        Args:
            turn_manager: 回合管理器
        """
        # 绘制背景
        pygame.draw.rect(self.screen, UI_BACKGROUND_COLOR, 
                        (self.battle_log_x, self.battle_log_y, 
                         self.battle_log_width, self.battle_log_height))
        pygame.draw.rect(self.screen, BORDER_COLOR, 
                        (self.battle_log_x, self.battle_log_y, 
                         self.battle_log_width, self.battle_log_height), 2)
        
        # 绘制标题
        title_text = self.font_medium.render("战斗日志", True, GOLD)
        title_rect = title_text.get_rect(x=self.battle_log_x + 10, y=self.battle_log_y + 5)
        self.screen.blit(title_text, title_rect)
        
        # 获取战斗日志
        battle_log = turn_manager.get_battle_log(self.battle_log_max_lines)
        
        # 绘制日志内容
        y_offset = 35
        line_height = 20
        
        for line in battle_log:
            # 处理过长的文本
            if len(line) > 30:
                line = line[:27] + "..."
            
            text = self.font_small.render(line, True, LIGHT_GRAY)
            text_rect = text.get_rect(x=self.battle_log_x + 10, y=self.battle_log_y + y_offset)
            self.screen.blit(text, text_rect)
            
            y_offset += line_height
            if y_offset > self.battle_log_height - 20:
                break
    
    def draw_game_over(self, game_won, game_over_reason, statistics):
        """
        绘制游戏结束界面
        
        Args:
            game_won: 是否胜利
            game_over_reason: 游戏结束原因
            statistics: 统计信息
        """
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束标题
        title_color = GOLD if game_won else (255, 100, 100)
        title_text = "游戏胜利！" if game_won else "游戏失败！"
        title = self.font_title.render(title_text, True, title_color)
        title_rect = title.get_rect(centerx=SCREEN_WIDTH // 2, y=150)
        self.screen.blit(title, title_rect)
        
        # 结束原因
        reason = self.font_medium.render(game_over_reason, True, WHITE)
        reason_rect = reason.get_rect(centerx=SCREEN_WIDTH // 2, y=220)
        self.screen.blit(reason, reason_rect)
        
        # 统计信息
        stats_text = statistics.get_summary_text()
        lines = stats_text.split('\n')
        
        y_start = 280
        line_height = 28
        
        for i, line in enumerate(lines):
            text = self.font_small.render(line, True, LIGHT_GRAY)
            text_rect = text.get_rect(centerx=SCREEN_WIDTH // 2, y=y_start + i * line_height)
            self.screen.blit(text, text_rect)
    
    def draw_next_wave_preview(self, wave_manager):
        """
        绘制下一波预览
        
        Args:
            wave_manager: 波次管理器
        """
        preview = wave_manager.get_next_wave_preview()
        
        if not preview:
            return
        
        # 绘制预览区域
        preview_x = 50
        preview_y = 100
        preview_width = 250
        preview_height = 150
        
        pygame.draw.rect(self.screen, UI_BACKGROUND_COLOR, 
                        (preview_x, preview_y, preview_width, preview_height))
        pygame.draw.rect(self.screen, (255, 150, 50), 
                        (preview_x, preview_y, preview_width, preview_height), 2)
        
        # 标题
        title = self.font_medium.render("下一波预览", True, (255, 150, 50))
        title_rect = title.get_rect(x=preview_x + 10, y=preview_y + 10)
        self.screen.blit(title, title_rect)
        
        # 波次信息
        description = preview['description'].split('\n')
        y_offset = 45
        
        for line in description:
            text = self.font_small.render(line, True, LIGHT_GRAY)
            text_rect = text.get_rect(x=preview_x + 10, y=preview_y + y_offset)
            self.screen.blit(text, text_rect)
            y_offset += 20
    
    def draw_unit_tooltip(self, unit, mouse_pos):
        """
        绘制单位提示框
        
        Args:
            unit: 单位对象
            mouse_pos: 鼠标位置
        """
        if not unit:
            return
        
        mouse_x, mouse_y = mouse_pos
        
        # 提示框内容
        lines = [
            f"名称: {unit.name}",
            f"等级: {unit.level}",
            f"生命值: {unit.current_hp}/{unit.max_hp}",
            f"攻击力: {unit.attack}",
            f"防御力: {unit.defense}",
            f"速度: {unit.speed}",
            f"射程: {unit.range}",
        ]
        
        if unit.skill and unit.skill.name != '普通攻击':
            lines.append(f"技能: {unit.skill.name}")
            lines.append(f"技能伤害: {unit.skill.damage}")
        
        # 计算提示框大小
        max_width = 0
        line_height = 20
        temp_surfaces = []
        
        for line in lines:
            surface = self.font_small.render(line, True, WHITE)
            temp_surfaces.append(surface)
            if surface.get_width() > max_width:
                max_width = surface.get_width()
        
        tooltip_width = max_width + 20
        tooltip_height = len(lines) * line_height + 10
        
        # 计算位置（避免超出屏幕）
        tooltip_x = mouse_x + 20
        tooltip_y = mouse_y - 10
        
        if tooltip_x + tooltip_width > SCREEN_WIDTH:
            tooltip_x = mouse_x - tooltip_width - 20
        
        if tooltip_y + tooltip_height > SCREEN_HEIGHT:
            tooltip_y = SCREEN_HEIGHT - tooltip_height - 10
        
        if tooltip_y < 0:
            tooltip_y = 10
        
        # 绘制背景
        pygame.draw.rect(self.screen, (50, 50, 70), 
                        (tooltip_x, tooltip_y, tooltip_width, tooltip_height))
        pygame.draw.rect(self.screen, GOLD, 
                        (tooltip_x, tooltip_y, tooltip_width, tooltip_height), 2)
        
        # 绘制文字
        for i, surface in enumerate(temp_surfaces):
            text_rect = surface.get_rect(x=tooltip_x + 10, y=tooltip_y + 5 + i * line_height)
            self.screen.blit(surface, text_rect)
