# -*- coding: utf-8 -*-
"""
经济系统 - 实现金币管理、利息计算和连胜连败奖励
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    INITIAL_GOLD, INTEREST_RATE, MAX_INTEREST,
    INTEREST_THRESHOLD, WINNING_STREAK_BONUS, LOSING_STREAK_PENALTY,
    BASE_INCOME_1_2, BASE_INCOME_3_4, BASE_INCOME_5_PLUS
)


class Economy:
    """经济系统类"""
    
    def __init__(self, initial_gold=INITIAL_GOLD):
        """
        初始化经济系统
        
        Args:
            initial_gold: 初始金币
        """
        # 金币
        self.gold = initial_gold
        
        # 总获得金币（统计用）
        self.total_earned = initial_gold
        
        # 连胜/连败
        self.winning_streak = 0
        self.losing_streak = 0
        
        # 上一场战斗结果
        self.last_battle_won = None
        
        # 利息相关
        self.last_interest = 0
        self.interest_threshold = INTEREST_THRESHOLD
        self.interest_rate = INTEREST_RATE
        self.max_interest = MAX_INTEREST
        
        # 商店刷新花费
        self.refresh_cost = 2
        
        # 回合收入
        self.turn_income = 0
        self.income_details = {}
    
    def add_gold(self, amount, source='unknown'):
        """
        增加金币
        
        Args:
            amount: 增加的数量
            source: 来源（用于统计）
        
        Returns:
            int: 增加后的金币总数
        """
        if amount > 0:
            self.gold += amount
            self.total_earned += amount
            
            # 记录收入详情
            if source not in self.income_details:
                self.income_details[source] = 0
            self.income_details[source] += amount
        
        return self.gold
    
    def spend_gold(self, amount, source='unknown'):
        """
        花费金币
        
        Args:
            amount: 花费的数量
            source: 用途
        
        Returns:
            bool: 是否成功花费
        """
        if self.gold >= amount and amount > 0:
            self.gold -= amount
            return True
        return False
    
    def can_afford(self, amount):
        """
        检查是否有足够的金币
        
        Args:
            amount: 需要的金额
        
        Returns:
            bool: 是否足够
        """
        return self.gold >= amount
    
    def calculate_interest(self):
        """
        计算利息
        
        Returns:
            int: 利息金额
        """
        # 利息 = 金币数 // 10 * 利率，但不超过最大利息
        # 简化版：每10金币获得1利息，最多5利息
        interest = min(self.gold // self.interest_threshold, self.max_interest)
        
        self.last_interest = interest
        return interest
    
    def get_interest(self):
        """
        获取利息（并添加到金币）
        
        Returns:
            int: 获得的利息金额
        """
        interest = self.calculate_interest()
        if interest > 0:
            self.add_gold(interest, source='interest')
        return interest
    
    def calculate_streak_bonus(self):
        """
        计算连胜/连败奖励
        
        Returns:
            int: 奖励金额
        """
        # 连胜奖励
        if self.winning_streak >= 2:
            # 连胜越多，奖励越多，但有上限
            streak_index = min(self.winning_streak - 2, len(WINNING_STREAK_BONUS) - 1)
            return WINNING_STREAK_BONUS[streak_index]
        
        # 连败惩罚（实际上是安慰奖）
        if self.losing_streak >= 4:
            # 连败4场及以上获得安慰奖
            return 1
        
        return 0
    
    def get_streak_bonus(self):
        """
        获取连胜/连败奖励
        
        Returns:
            int: 获得的奖励金额
        """
        bonus = self.calculate_streak_bonus()
        if bonus > 0:
            source = 'win_streak' if self.winning_streak >= 2 else 'lose_streak'
            self.add_gold(bonus, source=source)
        return bonus
    
    def update_streak(self, won):
        """
        更新连胜/连败记录
        
        Args:
            won: 上一场是否获胜
        """
        self.last_battle_won = won
        
        if won:
            self.winning_streak += 1
            self.losing_streak = 0
        else:
            self.losing_streak += 1
            self.winning_streak = 0
    
    def get_base_income(self, round_number):
        """
        获取基础收入（随回合数增加）
        
        Args:
            round_number: 当前回合数
        
        Returns:
            int: 基础收入金额
        """
        # 使用配置文件中的回合收入设置
        if round_number <= 2:
            return BASE_INCOME_1_2
        elif round_number <= 4:
            return BASE_INCOME_3_4
        else:
            return BASE_INCOME_5_PLUS
    
    def calculate_turn_income(self, round_number):
        """
        计算本回合总收入
        
        Args:
            round_number: 当前回合数
        
        Returns:
            dict: 收入详情
        """
        base_income = self.get_base_income(round_number)
        interest = self.calculate_interest()
        streak_bonus = self.calculate_streak_bonus()
        
        total = base_income + interest + streak_bonus
        
        self.turn_income = total
        
        return {
            'base': base_income,
            'interest': interest,
            'streak_bonus': streak_bonus,
            'total': total
        }
    
    def apply_turn_income(self, round_number):
        """
        应用本回合收入
        
        Args:
            round_number: 当前回合数
        
        Returns:
            int: 总收入
        """
        income_details = self.calculate_turn_income(round_number)
        
        # 基础收入
        if income_details['base'] > 0:
            self.add_gold(income_details['base'], source='base')
        
        # 利息
        if income_details['interest'] > 0:
            self.add_gold(income_details['interest'], source='interest')
        
        # 连胜奖励
        if income_details['streak_bonus'] > 0:
            source = 'win_streak' if self.winning_streak >= 2 else 'lose_streak'
            self.add_gold(income_details['streak_bonus'], source=source)
        
        return income_details['total']
    
    def refresh_shop(self):
        """
        刷新商店（花费金币）
        
        Returns:
            bool: 是否成功刷新
        """
        if self.spend_gold(self.refresh_cost, source='refresh'):
            return True
        return False
    
    def get_next_interest_amount(self):
        """
        获取下回合预计利息
        
        Returns:
            int: 预计利息
        """
        return self.calculate_interest()
    
    def reset(self):
        """重置经济系统"""
        self.gold = INITIAL_GOLD
        self.total_earned = INITIAL_GOLD
        self.winning_streak = 0
        self.losing_streak = 0
        self.last_battle_won = None
        self.last_interest = 0
        self.turn_income = 0
        self.income_details = {}
    
    def get_stats(self):
        """
        获取经济统计信息
        
        Returns:
            dict: 统计信息
        """
        return {
            'gold': self.gold,
            'total_earned': self.total_earned,
            'winning_streak': self.winning_streak,
            'losing_streak': self.losing_streak,
            'last_interest': self.last_interest,
            'next_interest': self.get_next_interest_amount(),
            'streak_bonus': self.calculate_streak_bonus(),
        }
