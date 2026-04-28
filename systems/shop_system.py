# -*- coding: utf-8 -*-
"""
商店系统 - 实现单位购买、刷新和管理功能
"""

import sys
import os
import random

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    UNIT_STATS, SHOP_SIZE, SHOP_REFRESH_COST, INITIAL_GOLD
)
from systems.unit_system import PlayerUnit


class ShopItem:
    """商店物品类"""
    
    def __init__(self, unit_type, cost=None):
        """
        初始化商店物品
        
        Args:
            unit_type: 单位类型
            cost: 价格，如果为None则使用默认价格
        """
        self.unit_type = unit_type
        
        if unit_type in UNIT_STATS:
            self.name = UNIT_STATS[unit_type]['name']
            self.cost = cost if cost is not None else UNIT_STATS[unit_type]['cost']
            self.stats = UNIT_STATS[unit_type]
        else:
            self.name = '未知'
            self.cost = cost if cost is not None else 1
            self.stats = {}
        
        # 是否被锁定
        self.is_locked = False
        
        # 位置信息（用于UI显示）
        self.x = 0
        self.y = 0
        self.width = 80
        self.height = 80
    
    def create_unit(self):
        """
        创建对应的单位
        
        Returns:
            PlayerUnit: 玩家单位对象
        """
        return PlayerUnit(self.unit_type, level=1)
    
    def is_affordable(self, gold):
        """
        检查是否有足够的金币购买
        
        Args:
            gold: 当前金币数
        
        Returns:
            bool: 是否足够
        """
        return gold >= self.cost and not self.is_locked
    
    def is_point_in(self, x, y):
        """
        检查点是否在物品区域内
        
        Args:
            x: X坐标
            y: Y坐标
        
        Returns:
            bool: 是否在区域内
        """
        return (self.x <= x < self.x + self.width and
                self.y <= y < self.y + self.height)


class Shop:
    """商店类"""
    
    def __init__(self):
        """初始化商店"""
        # 商店中的物品
        self.items = []
        
        # 商店等级（影响刷新出的单位质量）
        self.level = 1
        
        # 刷新次数（用于统计）
        self.refresh_count = 0
        
        # 可用单位池
        self.unit_pool = list(UNIT_STATS.keys())
        
        # 初始化商店
        self.refresh()
    
    def refresh(self, free=False):
        """
        刷新商店物品
        
        Args:
            free: 是否免费刷新
        
        Returns:
            int: 刷新花费的金币，如果失败则返回-1
        """
        # 清除旧物品（保留锁定的）
        locked_items = [item for item in self.items if item.is_locked]
        self.items = locked_items
        
        # 需要刷新的槽位数
        slots_to_fill = SHOP_SIZE - len(self.items)
        
        # 随机选择新单位
        available_units = self._get_available_units()
        
        for _ in range(slots_to_fill):
            if available_units:
                unit_type = random.choice(available_units)
                self.items.append(ShopItem(unit_type))
        
        # 更新刷新计数
        if not free:
            self.refresh_count += 1
        
        return 0 if free else SHOP_REFRESH_COST
    
    def _get_available_units(self):
        """
        根据商店等级获取可用单位
        
        Returns:
            list: 可用单位类型列表
        """
        # 简化版：所有单位都可用，但高等级单位概率较低
        # 实际游戏中可能有更复杂的等级系统
        weighted_pool = []
        
        for unit_type in self.unit_pool:
            cost = UNIT_STATS[unit_type]['cost']
            
            # 根据成本调整概率
            # 低成本单位概率更高
            if cost <= 3:
                weight = 4
            elif cost <= 4:
                weight = 2
            else:
                weight = 1
            
            weighted_pool.extend([unit_type] * weight)
        
        return weighted_pool
    
    def buy_item(self, index, gold):
        """
        购买指定位置的物品
        
        Args:
            index: 物品索引
            gold: 当前金币数
        
        Returns:
            tuple: (是否成功, 单位对象, 花费)
        """
        if index < 0 or index >= len(self.items):
            return False, None, 0
        
        item = self.items[index]
        
        if not item.is_affordable(gold):
            return False, None, 0
        
        # 创建单位
        unit = item.create_unit()
        
        # 从商店移除（如果未锁定）
        if not item.is_locked:
            self.items.pop(index)
        
        return True, unit, item.cost
    
    def buy_item_at_position(self, x, y, gold):
        """
        购买指定位置的物品（用于点击购买）
        
        Args:
            x: 点击X坐标
            y: 点击Y坐标
            gold: 当前金币数
        
        Returns:
            tuple: (是否成功, 单位对象, 花费)
        """
        for i, item in enumerate(self.items):
            if item.is_point_in(x, y):
                return self.buy_item(i, gold)
        
        return False, None, 0
    
    def lock_item(self, index):
        """
        锁定/解锁物品
        
        Args:
            index: 物品索引
        
        Returns:
            bool: 是否成功
        """
        if 0 <= index < len(self.items):
            self.items[index].is_locked = not self.items[index].is_locked
            return True
        return False
    
    def get_item_at_position(self, x, y):
        """
        获取指定位置的物品
        
        Args:
            x: X坐标
            y: Y坐标
        
        Returns:
            ShopItem: 物品对象，如果没有则返回None
        """
        for item in self.items:
            if item.is_point_in(x, y):
                return item
        return None
    
    def set_item_positions(self, start_x, start_y, spacing=10):
        """
        设置所有物品的显示位置
        
        Args:
            start_x: 起始X坐标
            start_y: 起始Y坐标
            spacing: 间距
        """
        for i, item in enumerate(self.items):
            item.x = start_x + i * (item.width + spacing)
            item.y = start_y
    
    def level_up(self):
        """升级商店等级"""
        self.level = min(5, self.level + 1)
    
    def reset(self):
        """重置商店"""
        self.items = []
        self.level = 1
        self.refresh_count = 0
        self.refresh(free=True)


class DragManager:
    """拖拽管理器"""
    
    def __init__(self):
        """初始化拖拽管理器"""
        # 拖拽状态
        self.is_dragging = False
        self.dragged_unit = None
        self.drag_start_x = 0
        self.drag_start_y = 0
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        
        # 拖拽来源
        self.drag_source = None  # 'shop', 'bench', 'board'
        self.drag_source_index = -1
        self.drag_source_cell = None
        
        # 拖拽预览位置
        self.preview_x = 0
        self.preview_y = 0
    
    def start_drag(self, unit, mouse_x, mouse_y, source, source_index=-1, source_cell=None):
        """
        开始拖拽
        
        Args:
            unit: 被拖拽的单位
            mouse_x: 鼠标X坐标
            mouse_y: 鼠标Y坐标
            source: 拖拽来源 ('shop', 'bench', 'board')
            source_index: 来源索引（替补席或商店）
            source_cell: 来源格子（棋盘）
        """
        self.is_dragging = True
        self.dragged_unit = unit
        self.drag_start_x = mouse_x
        self.drag_start_y = mouse_y
        self.drag_offset_x = mouse_x - unit.x
        self.drag_offset_y = mouse_y - unit.y
        self.drag_source = source
        self.drag_source_index = source_index
        self.drag_source_cell = source_cell
        
        self.preview_x = mouse_x - self.drag_offset_x
        self.preview_y = mouse_y - self.drag_offset_y
    
    def update_drag(self, mouse_x, mouse_y):
        """
        更新拖拽位置
        
        Args:
            mouse_x: 鼠标X坐标
            mouse_y: 鼠标Y坐标
        """
        if self.is_dragging:
            self.preview_x = mouse_x - self.drag_offset_x
            self.preview_y = mouse_y - self.drag_offset_y
    
    def end_drag(self):
        """结束拖拽"""
        dragged_unit = self.dragged_unit
        drag_source = self.drag_source
        drag_source_index = self.drag_source_index
        drag_source_cell = self.drag_source_cell
        
        self.is_dragging = False
        self.dragged_unit = None
        self.drag_source = None
        self.drag_source_index = -1
        self.drag_source_cell = None
        
        return dragged_unit, drag_source, drag_source_index, drag_source_cell
    
    def cancel_drag(self):
        """取消拖拽"""
        self.is_dragging = False
        self.dragged_unit = None
        self.drag_source = None
        self.drag_source_index = -1
        self.drag_source_cell = None
