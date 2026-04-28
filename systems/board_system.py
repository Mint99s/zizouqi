# -*- coding: utf-8 -*-
"""
棋盘系统 - 管理棋盘格子、单位放置和拖拽功能
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    BOARD_ROWS, BOARD_COLS, CELL_SIZE, BOARD_X, BOARD_Y,
    BATTLE_BOARD_ROWS, BATTLE_BOARD_COLS, BATTLE_CELL_SIZE, 
    BATTLE_BOARD_X, BATTLE_BOARD_Y,
    UNIT_SIZE, WHITE, BLACK, GRAY
)


class Cell:
    """棋盘格子类"""
    
    def __init__(self, row, col, is_player_side=True, is_battle=False):
        """
        初始化格子
        
        Args:
            row: 行号
            col: 列号
            is_player_side: 是否为玩家侧（准备阶段使用）
            is_battle: 是否为战斗棋盘
        """
        self.row = row
        self.col = col
        self.is_player_side = is_player_side
        self.is_battle = is_battle
        
        # 格子上的单位
        self.unit = None
        
        # 格子状态
        self.is_selected = False
        self.is_highlighted = False
        self.is_valid_placement = False
        
        # 计算像素位置
        if is_battle:
            self.x = BATTLE_BOARD_X + col * BATTLE_CELL_SIZE
            self.y = BATTLE_BOARD_Y + row * BATTLE_CELL_SIZE
            self.cell_size = BATTLE_CELL_SIZE
        else:
            self.x = BOARD_X + col * CELL_SIZE
            self.y = BOARD_Y + row * CELL_SIZE
            self.cell_size = CELL_SIZE
        
        # 格子颜色（国际象棋棋盘样式）
        self.is_light = (row + col) % 2 == 0
    
    def get_rect(self):
        """获取格子的矩形区域"""
        return (self.x, self.y, self.cell_size, self.cell_size)
    
    def is_point_in(self, x, y):
        """
        检查点是否在格子内
        
        Args:
            x: 鼠标X坐标
            y: 鼠标Y坐标
        
        Returns:
            bool: 是否在格子内
        """
        return (self.x <= x < self.x + self.cell_size and
                self.y <= y < self.y + self.cell_size)
    
    def place_unit(self, unit):
        """
        在格子上放置单位
        
        Args:
            unit: 单位对象
        
        Returns:
            bool: 是否成功放置
        """
        if self.unit is None:
            self.unit = unit
            unit.row = self.row
            unit.col = self.col
            unit.x = self.x + self.cell_size // 2
            unit.y = self.y + self.cell_size // 2
            return True
        return False
    
    def remove_unit(self):
        """
        移除格子上的单位
        
        Returns:
            被移除的单位，如果没有则返回None
        """
        unit = self.unit
        if unit:
            self.unit = None
            unit.row = -1
            unit.col = -1
        return unit
    
    def clear(self):
        """清空格子"""
        self.unit = None
        self.is_selected = False
        self.is_highlighted = False
        self.is_valid_placement = False


class Board:
    """棋盘类"""
    
    def __init__(self, rows, cols, is_battle=False):
        """
        初始化棋盘
        
        Args:
            rows: 行数
            cols: 列数
            is_battle: 是否为战斗棋盘
        """
        self.rows = rows
        self.cols = cols
        self.is_battle = is_battle
        
        # 创建格子
        self.cells = []
        for row in range(rows):
            row_cells = []
            for col in range(cols):
                # 准备阶段：上半部分是敌人区域，下半部分是玩家区域（上下布局）
                # 战斗阶段：上半是敌人，下半是玩家
                is_player_side = row >= rows // 2  # 下半部分是玩家侧
                cell = Cell(row, col, is_player_side, is_battle)
                row_cells.append(cell)
            self.cells.append(row_cells)
        
        # 选中的格子
        self.selected_cell = None
        
        # 拖拽相关
        self.dragging_unit = None
        self.drag_start_cell = None
        self.drag_offset_x = 0
        self.drag_offset_y = 0
    
    def get_cell(self, row, col):
        """
        获取指定位置的格子
        
        Args:
            row: 行号
            col: 列号
        
        Returns:
            Cell: 格子对象，如果超出范围则返回None
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.cells[row][col]
        return None
    
    def get_cell_at_position(self, x, y):
        """
        获取指定像素位置的格子
        
        Args:
            x: X坐标
            y: Y坐标
        
        Returns:
            Cell: 格子对象，如果不在棋盘上则返回None
        """
        for row in self.cells:
            for cell in row:
                if cell.is_point_in(x, y):
                    return cell
        return None
    
    def get_all_units(self):
        """
        获取棋盘上所有单位
        
        Returns:
            list: 单位列表
        """
        units = []
        for row in self.cells:
            for cell in row:
                if cell.unit:
                    units.append(cell.unit)
        return units
    
    def get_player_units(self):
        """
        获取玩家单位
        
        Returns:
            list: 玩家单位列表
        """
        units = []
        for row in self.cells:
            for cell in row:
                if cell.unit and cell.is_player_side:
                    units.append(cell.unit)
        return units
    
    def get_enemy_units(self):
        """
        获取敌人单位
        
        Returns:
            list: 敌人单位列表
        """
        units = []
        for row in self.cells:
            for cell in row:
                if cell.unit and not cell.is_player_side:
                    units.append(cell.unit)
        return units
    
    def clear_all_highlights(self):
        """清除所有高亮状态"""
        for row in self.cells:
            for cell in row:
                cell.is_highlighted = False
                cell.is_valid_placement = False
                cell.is_selected = False
        self.selected_cell = None
    
    def highlight_player_side(self):
        """高亮玩家侧（可放置区域）"""
        for row in self.cells:
            for cell in row:
                if cell.is_player_side and cell.unit is None:
                    cell.is_valid_placement = True
    
    def place_unit_at(self, row, col, unit):
        """
        在指定位置放置单位
        
        Args:
            row: 行号
            col: 列号
            unit: 单位对象
        
        Returns:
            bool: 是否成功放置
        """
        cell = self.get_cell(row, col)
        if cell:
            return cell.place_unit(unit)
        return False
    
    def move_unit(self, from_row, from_col, to_row, to_col):
        """
        移动单位
        
        Args:
            from_row: 起始行
            from_col: 起始列
            to_row: 目标行
            to_col: 目标列
        
        Returns:
            bool: 是否成功移动
        """
        from_cell = self.get_cell(from_row, from_col)
        to_cell = self.get_cell(to_row, to_col)
        
        if from_cell and to_cell and from_cell.unit and to_cell.unit is None:
            unit = from_cell.remove_unit()
            to_cell.place_unit(unit)
            return True
        return False
    
    def clear_board(self):
        """清空棋盘"""
        for row in self.cells:
            for cell in row:
                cell.clear()
        self.selected_cell = None
        self.dragging_unit = None
        self.drag_start_cell = None
    
    def update_unit_positions(self):
        """更新所有单位的像素位置（在格子移动后调用）"""
        for row in self.cells:
            for cell in row:
                if cell.unit:
                    cell.unit.x = cell.x + cell.cell_size // 2
                    cell.unit.y = cell.y + cell.cell_size // 2


class PrepareBoard(Board):
    """准备阶段棋盘"""
    
    def __init__(self):
        """初始化准备阶段棋盘"""
        super().__init__(BOARD_ROWS, BOARD_COLS, is_battle=False)
        
        # 玩家的备用单位（不在棋盘上的）
        self.bench_units = []
    
    def add_to_bench(self, unit):
        """
        添加单位到替补席
        
        Args:
            unit: 单位对象
        """
        # 清除单位的位置信息
        unit.row = -1
        unit.col = -1
        self.bench_units.append(unit)
    
    def remove_from_bench(self, unit):
        """
        从替补席移除单位
        
        Args:
            unit: 单位对象
        """
        if unit in self.bench_units:
            self.bench_units.remove(unit)
    
    def get_bench_unit_at(self, x, y, bench_x, bench_y, unit_size=UNIT_SIZE):
        """
        获取替补席指定位置的单位
        
        Args:
            x: 鼠标X坐标
            y: 鼠标Y坐标
            bench_x: 替补席起始X坐标
            bench_y: 替补席起始Y坐标
            unit_size: 单位大小
        
        Returns:
            Unit: 单位对象，如果没有则返回None
        """
        for i, unit in enumerate(self.bench_units):
            unit_x = bench_x + i * (unit_size + 10)
            unit_y = bench_y
            if (unit_x <= x < unit_x + unit_size and
                unit_y <= y < unit_y + unit_size):
                return unit
        return None
    
    def get_bench_unit_position(self, unit, bench_x, bench_y, unit_size=UNIT_SIZE):
        """
        获取替补席单位的位置
        
        Args:
            unit: 单位对象
            bench_x: 替补席起始X坐标
            bench_y: 替补席起始Y坐标
            unit_size: 单位大小
        
        Returns:
            tuple: (x, y) 坐标，如果不在替补席则返回None
        """
        if unit in self.bench_units:
            index = self.bench_units.index(unit)
            return (bench_x + index * (unit_size + 10), bench_y)
        return None
    
    def clear_all(self):
        """清空所有（棋盘+替补席）"""
        super().clear_board()
        self.bench_units = []


class BattleBoard(Board):
    """战斗阶段棋盘"""
    
    def __init__(self):
        """初始化战斗阶段棋盘"""
        super().__init__(BATTLE_BOARD_ROWS, BATTLE_BOARD_COLS, is_battle=True)
        
        # 战斗状态
        self.is_battle_active = False
        self.battle_tick = 0
    
    def setup_from_prepare(self, prepare_board, enemy_units):
        """
        从准备阶段棋盘和敌人单位设置战斗棋盘
        
        Args:
            prepare_board: 准备阶段棋盘
            enemy_units: 敌人单位列表
        """
        self.clear_board()
        
        # 将玩家单位放置到战斗棋盘下侧（上下布局）
        player_units = prepare_board.get_player_units()
        for i, unit in enumerate(player_units):
            # 计算位置：下侧6行 x 10列区域
            col = i % BATTLE_BOARD_COLS
            row = BATTLE_BOARD_ROWS // 2 + (i // BATTLE_BOARD_COLS)
            if row < BATTLE_BOARD_ROWS:
                self.place_unit_at(row, col, unit)
        
        # 将敌人单位放置到战斗棋盘上侧
        for i, unit in enumerate(enemy_units):
            col = i % BATTLE_BOARD_COLS
            row = i // BATTLE_BOARD_COLS
            if row < BATTLE_BOARD_ROWS // 2:
                self.place_unit_at(row, col, unit)
    
    def get_closest_enemy(self, unit):
        """
        获取离指定单位最近的敌人
        
        Args:
            unit: 单位对象
        
        Returns:
            Unit: 最近的敌人单位，如果没有则返回None
        """
        enemies = self.get_enemy_units() if unit.is_player else self.get_player_units()
        
        if not enemies:
            return None
        
        closest = None
        min_distance = float('inf')
        
        for enemy in enemies:
            distance = ((unit.x - enemy.x) ** 2 + (unit.y - enemy.y) ** 2) ** 0.5
            if distance < min_distance:
                min_distance = distance
                closest = enemy
        
        return closest
    
    def remove_dead_units(self):
        """移除死亡的单位"""
        for row in self.cells:
            for cell in row:
                if cell.unit and cell.unit.current_hp <= 0:
                    cell.remove_unit()
