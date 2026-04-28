# -*- coding: utf-8 -*-
"""
单位系统 - 实现单位属性、技能和战斗逻辑
"""

import sys
import os
import random

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    UNIT_STATS, ENEMY_STATS, UNIT_COLORS, ENEMY_COLORS,
    UNIT_SIZE, BATTLE_CELL_SIZE, HP_GREEN, HP_RED, WHITE
)


class Skill:
    """技能类"""
    
    def __init__(self, name, damage, cooldown, effect_color=None):
        """
        初始化技能
        
        Args:
            name: 技能名称
            damage: 技能伤害
            cooldown: 冷却时间（回合数）
            effect_color: 技能特效颜色
        """
        self.name = name
        self.damage = damage
        self.cooldown = cooldown
        self.current_cooldown = 0
        self.effect_color = effect_color or (255, 255, 255)
        
        # 技能状态
        self.is_ready = True
        self.is_active = False
        self.active_duration = 0
    
    def can_use(self):
        """
        检查技能是否可以使用
        
        Returns:
            bool: 是否可以使用
        """
        return self.current_cooldown <= 0
    
    def use(self):
        """使用技能"""
        if self.can_use():
            self.current_cooldown = self.cooldown
            self.is_ready = False
            self.is_active = True
            self.active_duration = 2  # 特效持续2帧
            return True
        return False
    
    def tick(self):
        """每回合/每帧更新"""
        if self.current_cooldown > 0:
            self.current_cooldown -= 1
        
        if self.current_cooldown <= 0:
            self.is_ready = True
        
        if self.is_active:
            self.active_duration -= 1
            if self.active_duration <= 0:
                self.is_active = False
    
    def reset(self):
        """重置技能状态"""
        self.current_cooldown = 0
        self.is_ready = True
        self.is_active = False
        self.active_duration = 0


class Unit:
    """基础单位类"""
    
    def __init__(self, unit_type, is_player=True, level=1):
        """
        初始化单位
        
        Args:
            unit_type: 单位类型
            is_player: 是否为玩家单位
            level: 等级
        """
        self.unit_type = unit_type
        self.is_player = is_player
        self.level = level
        
        # 位置信息
        self.row = -1
        self.col = -1
        self.x = 0
        self.y = 0
        
        # 加载属性
        if is_player and unit_type in UNIT_STATS:
            stats = UNIT_STATS[unit_type]
            self.name = stats['name']
            self.max_hp = stats['hp']
            self.base_attack = stats['attack']
            self.base_defense = stats['defense']
            self.speed = stats['speed']
            self.range = stats['range']
            self.cost = stats['cost']
            self.description = stats['description']
            
            # 创建技能
            self.skill = Skill(
                name=stats['skill'],
                damage=stats['skill_damage'],
                cooldown=stats['skill_cooldown']
            )
        elif not is_player and unit_type in ENEMY_STATS:
            stats = ENEMY_STATS[unit_type]
            self.name = stats['name']
            self.max_hp = stats['hp']
            self.base_attack = stats['attack']
            self.base_defense = stats['defense']
            self.speed = stats['speed']
            self.range = stats['range']
            self.cost = 0
            self.reward = stats['reward']
            self.description = f'敌人单位，击杀奖励{self.reward}金币'
            
            # 敌人技能（使用配置文件中的技能）
            skill_name = stats.get('skill', '普通攻击')
            skill_damage = stats.get('skill_damage', 0)
            skill_cooldown = stats.get('skill_cooldown', 999)
            
            self.skill = Skill(
                name=skill_name,
                damage=skill_damage,
                cooldown=skill_cooldown
            )
        else:
            # 默认属性
            self.name = '未知'
            self.max_hp = 100
            self.base_attack = 10
            self.base_defense = 5
            self.speed = 5
            self.range = 1
            self.cost = 1
            self.description = '未知单位'
            self.skill = Skill('普通', 0, 999)
        
        # 计算等级加成
        level_bonus = 1 + (level - 1) * 0.2
        self.max_hp = int(self.max_hp * level_bonus)
        self.base_attack = int(self.base_attack * level_bonus)
        self.base_defense = int(self.base_defense * level_bonus)
        
        # 当前状态
        self.current_hp = self.max_hp
        self.attack = self.base_attack
        self.defense = self.base_defense
        
        # 战斗状态
        self.is_dead = False
        self.is_attacking = False
        self.attack_cooldown = 0
        self.action_bar = 0  # 行动条，用于决定行动顺序
        
        # 目标
        self.target_unit = None
        
        # 颜色
        if is_player:
            self.color = UNIT_COLORS.get(unit_type, (150, 150, 150))
        else:
            self.color = ENEMY_COLORS.get(unit_type, (100, 100, 100))
        
        # 图像
        self.image = None
    
    def take_damage(self, damage, ignore_defense=False):
        """
        受到伤害
        
        Args:
            damage: 伤害值
            ignore_defense: 是否忽略防御
        
        Returns:
            int: 实际造成的伤害
        """
        if self.is_dead:
            return 0
        
        if ignore_defense:
            actual_damage = damage
        else:
            actual_damage = max(1, damage - self.defense)
        
        self.current_hp -= actual_damage
        
        if self.current_hp <= 0:
            self.current_hp = 0
            self.is_dead = True
        
        return actual_damage
    
    def heal(self, amount):
        """
        恢复生命值
        
        Args:
            amount: 恢复量
        
        Returns:
            int: 实际恢复的生命值
        """
        if self.is_dead:
            return 0
        
        heal_amount = min(amount, self.max_hp - self.current_hp)
        self.current_hp += heal_amount
        
        return heal_amount
    
    def get_distance_to(self, other_unit):
        """
        计算到另一个单位的距离（曼哈顿距离）
        
        Args:
            other_unit: 另一个单位
        
        Returns:
            int: 距离
        """
        if self.row < 0 or other_unit.row < 0:
            # 使用像素距离
            return int(((self.x - other_unit.x) ** 2 + (self.y - other_unit.y) ** 2) ** 0.5)
        
        return abs(self.row - other_unit.row) + abs(self.col - other_unit.col)
    
    def is_in_range(self, target):
        """
        检查目标是否在攻击范围内
        
        Args:
            target: 目标单位
        
        Returns:
            bool: 是否在范围内
        """
        distance = self.get_distance_to(target)
        
        # 转换为格子距离
        cell_size = BATTLE_CELL_SIZE
        grid_distance = distance // cell_size
        
        return grid_distance <= self.range
    
    def reset_for_battle(self):
        """重置单位状态以准备战斗"""
        self.current_hp = self.max_hp
        self.is_dead = False
        self.is_attacking = False
        self.attack_cooldown = 0
        self.action_bar = 0
        self.target_unit = None
        
        if self.skill:
            self.skill.reset()
    
    def tick_action_bar(self):
        """
        增加行动条
        
        Returns:
            bool: 是否可以行动
        """
        self.action_bar += self.speed
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.skill:
            self.skill.tick()
        
        return self.action_bar >= 100
    
    def reset_action_bar(self):
        """重置行动条"""
        self.action_bar = 0
    
    def get_hp_percentage(self):
        """
        获取生命值百分比
        
        Returns:
            float: 生命值百分比 (0.0 - 1.0)
        """
        return self.current_hp / self.max_hp if self.max_hp > 0 else 0
    
    def get_hp_bar_color(self):
        """
        获取生命值条颜色
        
        Returns:
            tuple: RGB颜色
        """
        percentage = self.get_hp_percentage()
        if percentage > 0.5:
            return HP_GREEN
        elif percentage > 0.25:
            return (255, 200, 0)
        else:
            return HP_RED


class PlayerUnit(Unit):
    """玩家单位类"""
    
    def __init__(self, unit_type, level=1):
        """
        初始化玩家单位
        
        Args:
            unit_type: 单位类型
            level: 等级
        """
        super().__init__(unit_type, is_player=True, level=level)
        
        # 星级（用于合成系统，简化版）
        self.stars = 1
    
    def upgrade(self):
        """升级（增加等级）"""
        self.level += 1
        level_bonus = 1 + 0.2
        self.max_hp = int(self.max_hp * level_bonus)
        self.base_attack = int(self.base_attack * level_bonus)
        self.base_defense = int(self.base_defense * level_bonus)
        self.attack = self.base_attack
        self.defense = self.base_defense
        self.current_hp = self.max_hp


class EnemyUnit(Unit):
    """敌人单位类"""
    
    def __init__(self, unit_type, difficulty_modifier=1.0):
        """
        初始化敌人单位
        
        Args:
            unit_type: 单位类型
            difficulty_modifier: 难度修正系数
        """
        super().__init__(unit_type, is_player=False, level=1)
        
        # 应用难度修正
        self.max_hp = int(self.max_hp * difficulty_modifier)
        self.base_attack = int(self.base_attack * difficulty_modifier)
        self.base_defense = int(self.base_defense * difficulty_modifier)
        self.attack = self.base_attack
        self.defense = self.base_defense
        self.current_hp = self.max_hp


class BattleCalculator:
    """战斗计算器"""
    
    @staticmethod
    def calculate_damage(attacker, defender, is_skill=False, skill_damage=0):
        """
        计算伤害
        
        Args:
            attacker: 攻击方单位
            defender: 防守方单位
            is_skill: 是否为技能攻击
            skill_damage: 技能伤害
        
        Returns:
            int: 实际造成的伤害
        """
        if is_skill:
            base_damage = skill_damage + attacker.attack * 0.5
        else:
            base_damage = attacker.attack
        
        # 计算暴击（10%几率）
        is_crit = random.random() < 0.1
        if is_crit:
            base_damage *= 1.5
        
        # 计算防御减免
        actual_damage = max(1, int(base_damage - defender.defense * 0.5))
        
        return actual_damage, is_crit
    
    @staticmethod
    def perform_attack(attacker, target, is_skill=False):
        """
        执行攻击
        
        Args:
            attacker: 攻击方
            target: 目标
            is_skill: 是否使用技能
        
        Returns:
            dict: 攻击结果信息
        """
        result = {
            'attacker': attacker,
            'target': target,
            'damage': 0,
            'is_crit': False,
            'is_kill': False,
            'is_skill': is_skill,
            'skill_name': attacker.skill.name if is_skill else None
        }
        
        if is_skill and attacker.skill.can_use():
            # 使用技能
            damage, is_crit = BattleCalculator.calculate_damage(
                attacker, target, is_skill=True, 
                skill_damage=attacker.skill.damage
            )
            attacker.skill.use()
            result['skill_name'] = attacker.skill.name
        else:
            # 普通攻击
            damage, is_crit = BattleCalculator.calculate_damage(attacker, target)
        
        # 应用伤害
        actual_damage = target.take_damage(damage)
        
        result['damage'] = actual_damage
        result['is_crit'] = is_crit
        result['is_kill'] = target.is_dead
        
        # 设置攻击状态
        attacker.is_attacking = True
        attacker.attack_cooldown = 2
        
        return result
    
    @staticmethod
    def find_target(unit, battle_board):
        """
        寻找目标
        
        Args:
            unit: 寻找目标的单位
            battle_board: 战斗棋盘
        
        Returns:
            Unit: 目标单位，如果没有则返回None
        """
        # 获取敌方单位
        if unit.is_player:
            enemies = battle_board.get_enemy_units()
        else:
            enemies = battle_board.get_player_units()
        
        if not enemies:
            return None
        
        # 优先攻击最近的
        closest = None
        min_distance = float('inf')
        
        for enemy in enemies:
            distance = unit.get_distance_to(enemy)
            if distance < min_distance:
                min_distance = distance
                closest = enemy
        
        return closest
