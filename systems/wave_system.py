# -*- coding: utf-8 -*-
"""
敌人波次系统 - 管理敌人的生成和难度递增
"""

import sys
import os
import random

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import ENEMY_WAVES, ENEMY_STATS
from systems.unit_system import EnemyUnit


class WaveManager:
    """波次管理器"""
    
    def __init__(self):
        """初始化波次管理器"""
        # 预定义的波次
        self.predefined_waves = ENEMY_WAVES
        
        # 当前波次信息
        self.current_wave_number = 1
        self.current_wave = None
        
        # 难度系数
        self.difficulty_modifier = 1.0
        
        # 击杀统计
        self.total_kills = 0
        self.wave_kills = 0
        
        # 生成的敌人列表
        self.enemy_units = []
    
    def get_wave_info(self, wave_number):
        """
        获取指定波次的信息
        
        Args:
            wave_number: 波次编号
        
        Returns:
            dict: 波次信息
        """
        # 如果在预定义波次范围内，使用预定义的
        if wave_number <= len(self.predefined_waves):
            return self.predefined_waves[wave_number - 1].copy()
        
        # 超出预定义范围，生成动态波次
        return self._generate_dynamic_wave(wave_number)
    
    def _generate_dynamic_wave(self, wave_number):
        """
        生成动态波次（超出预定义范围时使用）
        
        Args:
            wave_number: 波次编号
        
        Returns:
            dict: 波次信息
        """
        # 计算超出的波次数
        extra_waves = wave_number - len(self.predefined_waves)
        
        # 敌人类型列表
        enemy_types = list(ENEMY_STATS.keys())
        
        # 根据波次数量选择敌人类型
        # 波次越高，越强的敌人概率越高
        weighted_types = []
        for enemy_type in enemy_types:
            reward = ENEMY_STATS[enemy_type]['reward']
            # 高奖励敌人在高波次更常见
            weight = reward + (extra_waves // 2)
            weighted_types.extend([enemy_type] * max(1, weight))
        
        # 敌人数量随波次增加
        base_count = 5
        extra_count = extra_waves * 2
        total_count = min(base_count + extra_count, 20)
        
        # 随机选择敌人
        enemies = []
        counts = {}
        for _ in range(total_count):
            enemy_type = random.choice(weighted_types)
            if enemy_type not in counts:
                counts[enemy_type] = 0
            counts[enemy_type] += 1
        
        for enemy_type, count in counts.items():
            enemies.append({'type': enemy_type, 'count': count})
        
        # 奖励随波次增加
        reward = 30 + extra_waves * 10
        
        return {
            'wave': wave_number,
            'enemies': enemies,
            'reward': reward
        }
    
    def start_wave(self, wave_number):
        """
        开始指定波次
        
        Args:
            wave_number: 波次编号
        
        Returns:
            list: 敌人单位列表
        """
        self.current_wave_number = wave_number
        self.current_wave = self.get_wave_info(wave_number)
        self.wave_kills = 0
        
        # 更新难度系数（每波显著增加，增加挑战性）
        # 从每波+10%改为每波+20%，让敌人越来越强
        self.difficulty_modifier = 1.0 + (wave_number - 1) * 0.2
        
        # 生成敌人单位
        self.enemy_units = self._generate_enemy_units(self.current_wave)
        
        return self.enemy_units
    
    def _generate_enemy_units(self, wave_info):
        """
        根据波次信息生成敌人单位
        
        Args:
            wave_info: 波次信息
        
        Returns:
            list: 敌人单位列表
        """
        enemy_units = []
        
        for enemy_info in wave_info['enemies']:
            enemy_type = enemy_info['type']
            count = enemy_info['count']
            
            for _ in range(count):
                enemy = EnemyUnit(enemy_type, self.difficulty_modifier)
                enemy_units.append(enemy)
        
        # 打乱顺序
        random.shuffle(enemy_units)
        
        return enemy_units
    
    def get_current_enemies(self):
        """
        获取当前波次的敌人
        
        Returns:
            list: 敌人单位列表
        """
        return self.enemy_units
    
    def get_current_wave_reward(self):
        """
        获取当前波次的奖励金币
        
        Returns:
            int: 奖励金币数
        """
        if self.current_wave:
            return self.current_wave.get('reward', 10)
        return 10
    
    def add_kill(self):
        """记录击杀"""
        self.total_kills += 1
        self.wave_kills += 1
    
    def get_wave_progress(self):
        """
        获取波次进度
        
        Returns:
            tuple: (已击杀, 总数)
        """
        total = len(self.enemy_units) if self.enemy_units else 0
        return (self.wave_kills, total)
    
    def get_wave_description(self, wave_number=None):
        """
        获取波次描述
        
        Args:
            wave_number: 波次编号，如果为None则使用当前波次
        
        Returns:
            str: 波次描述文本
        """
        if wave_number is None:
            wave_number = self.current_wave_number
            wave_info = self.current_wave
        else:
            wave_info = self.get_wave_info(wave_number)
        
        if not wave_info:
            return f"第 {wave_number} 波"
        
        enemy_descriptions = []
        for enemy_info in wave_info['enemies']:
            enemy_type = enemy_info['type']
            count = enemy_info['count']
            name = ENEMY_STATS.get(enemy_type, {}).get('name', enemy_type)
            enemy_descriptions.append(f"{name} x{count}")
        
        enemies_text = "，".join(enemy_descriptions)
        
        return f"第 {wave_number} 波：{enemies_text}\n奖励：{wave_info['reward']} 金币"
    
    def get_next_wave_preview(self):
        """
        获取下一波预览
        
        Returns:
            dict: 下一波信息
        """
        next_wave = self.current_wave_number + 1
        wave_info = self.get_wave_info(next_wave)
        
        return {
            'wave_number': next_wave,
            'info': wave_info,
            'description': self.get_wave_description(next_wave)
        }
    
    def reset(self):
        """重置波次管理器"""
        self.current_wave_number = 1
        self.current_wave = None
        self.difficulty_modifier = 1.0
        self.total_kills = 0
        self.wave_kills = 0
        self.enemy_units = []
    
    def get_stats(self):
        """
        获取波次统计信息
        
        Returns:
            dict: 统计信息
        """
        return {
            'current_wave': self.current_wave_number,
            'total_kills': self.total_kills,
            'wave_kills': self.wave_kills,
            'difficulty_modifier': self.difficulty_modifier,
            'enemy_count': len(self.enemy_units),
        }


class EnemySpawner:
    """敌人生成器"""
    
    def __init__(self):
        """初始化敌人生成器"""
        self.spawned_enemies = []
        self.spawn_timer = 0
        self.spawn_interval = 1000  # 毫秒
        self.spawn_queue = []
    
    def prepare_spawn(self, enemy_units):
        """
        准备生成敌人
        
        Args:
            enemy_units: 敌人单位列表
        """
        self.spawn_queue = enemy_units.copy()
        self.spawned_enemies = []
        self.spawn_timer = 0
    
    def update_spawn(self, current_time):
        """
        更新敌人生成
        
        Args:
            current_time: 当前时间（毫秒）
        
        Returns:
            list: 新生成的敌人列表
        """
        if not self.spawn_queue:
            return []
        
        new_enemies = []
        
        # 检查是否到了生成时间
        if current_time - self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = current_time
            
            # 生成一个敌人
            if self.spawn_queue:
                enemy = self.spawn_queue.pop(0)
                self.spawned_enemies.append(enemy)
                new_enemies.append(enemy)
        
        return new_enemies
    
    def is_spawning_complete(self):
        """
        检查生成是否完成
        
        Returns:
            bool: 是否完成
        """
        return len(self.spawn_queue) == 0
    
    def get_all_spawned(self):
        """
        获取所有已生成的敌人
        
        Returns:
            list: 敌人列表
        """
        return self.spawned_enemies
    
    def reset(self):
        """重置生成器"""
        self.spawned_enemies = []
        self.spawn_timer = 0
        self.spawn_queue = []
