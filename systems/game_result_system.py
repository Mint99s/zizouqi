# -*- coding: utf-8 -*-
"""
胜负结算系统 - 管理玩家生命值、战斗伤害和游戏胜负判断
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import PLAYER_MAX_HP


class HealthSystem:
    """玩家生命值系统"""
    
    def __init__(self, max_hp=PLAYER_MAX_HP):
        """
        初始化生命值系统
        
        Args:
            max_hp: 最大生命值
        """
        self.max_hp = max_hp
        self.current_hp = max_hp
        
        # 历史记录
        self.damage_history = []
        self.heal_history = []
        
        # 护盾（简化版）
        self.shield = 0
    
    def take_damage(self, damage, source='unknown'):
        """
        受到伤害
        
        Args:
            damage: 伤害值
            source: 伤害来源
        
        Returns:
            int: 实际受到的伤害
        """
        actual_damage = damage
        
        # 先扣护盾
        if self.shield > 0:
            shield_damage = min(self.shield, damage)
            self.shield -= shield_damage
            actual_damage = damage - shield_damage
        
        # 扣生命值
        if actual_damage > 0:
            self.current_hp = max(0, self.current_hp - actual_damage)
            
            # 记录伤害
            self.damage_history.append({
                'amount': actual_damage,
                'source': source,
                'remaining_hp': self.current_hp
            })
        
        return damage
    
    def heal(self, amount, source='unknown'):
        """
        恢复生命值
        
        Args:
            amount: 恢复量
            source: 恢复来源
        
        Returns:
            int: 实际恢复的生命值
        """
        if self.current_hp >= self.max_hp:
            return 0
        
        actual_heal = min(amount, self.max_hp - self.current_hp)
        self.current_hp += actual_heal
        
        # 记录恢复
        self.heal_history.append({
            'amount': actual_heal,
            'source': source,
            'remaining_hp': self.current_hp
        })
        
        return actual_heal
    
    def add_shield(self, amount):
        """
        添加护盾
        
        Args:
            amount: 护盾值
        """
        self.shield += amount
    
    def is_alive(self):
        """
        检查是否还活着
        
        Returns:
            bool: 是否存活
        """
        return self.current_hp > 0
    
    def is_dead(self):
        """
        检查是否已死亡
        
        Returns:
            bool: 是否死亡
        """
        return self.current_hp <= 0
    
    def get_hp_percentage(self):
        """
        获取生命值百分比
        
        Returns:
            float: 百分比 (0.0 - 1.0)
        """
        return self.current_hp / self.max_hp if self.max_hp > 0 else 0
    
    def reset(self):
        """重置生命值"""
        self.current_hp = self.max_hp
        self.shield = 0
        self.damage_history = []
        self.heal_history = []
    
    def get_stats(self):
        """
        获取生命值统计
        
        Returns:
            dict: 统计信息
        """
        return {
            'current_hp': self.current_hp,
            'max_hp': self.max_hp,
            'shield': self.shield,
            'percentage': self.get_hp_percentage(),
            'total_damage_taken': sum(d['amount'] for d in self.damage_history),
            'total_healing': sum(h['amount'] for h in self.heal_history),
        }


class BattleResult:
    """战斗结果类"""
    
    def __init__(self, player_won, player_units_remaining, enemy_units_remaining, 
                 damage_dealt=0, damage_taken=0):
        """
        初始化战斗结果
        
        Args:
            player_won: 玩家是否获胜
            player_units_remaining: 玩家剩余单位数
            enemy_units_remaining: 敌人剩余单位数
            damage_dealt: 造成的伤害
            damage_taken: 受到的伤害
        """
        self.player_won = player_won
        self.player_units_remaining = player_units_remaining
        self.enemy_units_remaining = enemy_units_remaining
        self.damage_dealt = damage_dealt
        self.damage_taken = damage_taken
        
        # 计算玩家应该受到的伤害（失败时）
        self.player_damage = 0
        if not player_won:
            # 根据敌人剩余数量计算伤害
            # 简化版：每个剩余敌人造成1-3点伤害
            import random
            base_damage = enemy_units_remaining * 2
            bonus_damage = random.randint(0, enemy_units_remaining)
            self.player_damage = max(1, base_damage + bonus_damage)
    
    def get_damage(self):
        """
        获取玩家应该受到的伤害
        
        Returns:
            int: 伤害值
        """
        return self.player_damage
    
    def get_summary(self):
        """
        获取战斗结果摘要
        
        Returns:
            str: 结果摘要文本
        """
        if self.player_won:
            return (f"战斗胜利！\n"
                   f"剩余单位: {self.player_units_remaining} 个\n"
                   f"消灭敌人: {self.enemy_units_remaining} 个")
        else:
            return (f"战斗失败！\n"
                   f"剩余单位: {self.player_units_remaining} 个\n"
                   f"受到伤害: {self.player_damage} 点")


class GameOverChecker:
    """游戏结束检查器"""
    
    def __init__(self):
        """初始化游戏结束检查器"""
        self.game_over = False
        self.game_won = False
        self.game_over_reason = ""
        
        # 胜利条件：达到多少波数
        self.victory_wave = 10  # 简化版：通过第10波即获胜
    
    def check_game_over(self, health_system, current_wave, player_won_last_battle):
        """
        检查游戏是否结束
        
        Args:
            health_system: 生命值系统
            current_wave: 当前波数
            player_won_last_battle: 上一场战斗是否获胜
        
        Returns:
            tuple: (是否结束, 是否获胜, 结束原因)
        """
        # 检查失败条件
        if health_system.is_dead():
            self.game_over = True
            self.game_won = False
            self.game_over_reason = "生命值耗尽，游戏失败！"
            return True, False, self.game_over_reason
        
        # 检查胜利条件
        if current_wave > self.victory_wave and player_won_last_battle:
            self.game_over = True
            self.game_won = True
            self.game_over_reason = f"成功通过第 {self.victory_wave} 波，游戏胜利！"
            return True, True, self.game_over_reason
        
        return False, False, ""
    
    def is_game_over(self):
        """
        检查游戏是否已结束
        
        Returns:
            bool: 是否结束
        """
        return self.game_over
    
    def is_victory(self):
        """
        检查是否胜利
        
        Returns:
            bool: 是否胜利
        """
        return self.game_won
    
    def get_game_over_reason(self):
        """
        获取游戏结束原因
        
        Returns:
            str: 结束原因
        """
        return self.game_over_reason
    
    def reset(self):
        """重置"""
        self.game_over = False
        self.game_won = False
        self.game_over_reason = ""


class GameStatistics:
    """游戏统计系统"""
    
    def __init__(self):
        """初始化游戏统计"""
        # 战斗统计
        self.battles_played = 0
        self.battles_won = 0
        self.battles_lost = 0
        
        # 波次统计
        self.highest_wave = 0
        self.total_waves_completed = 0
        
        # 经济统计
        self.total_gold_earned = 0
        self.total_gold_spent = 0
        self.total_interest_earned = 0
        
        # 单位统计
        self.total_units_bought = 0
        self.total_units_lost = 0
        
        # 伤害统计
        self.total_damage_dealt = 0
        self.total_damage_taken = 0
        
        # 最长连胜/连败
        self.longest_winning_streak = 0
        self.longest_losing_streak = 0
    
    def record_battle(self, won):
        """
        记录战斗
        
        Args:
            won: 是否获胜
        """
        self.battles_played += 1
        if won:
            self.battles_won += 1
        else:
            self.battles_lost += 1
    
    def record_wave(self, wave_number, completed):
        """
        记录波次
        
        Args:
            wave_number: 波次编号
            completed: 是否完成
        """
        if wave_number > self.highest_wave:
            self.highest_wave = wave_number
        
        if completed:
            self.total_waves_completed += 1
    
    def record_gold_earned(self, amount, source='unknown'):
        """
        记录金币收入
        
        Args:
            amount: 金额
            source: 来源
        """
        self.total_gold_earned += amount
        
        if source == 'interest':
            self.total_interest_earned += amount
    
    def record_gold_spent(self, amount):
        """
        记录金币支出
        
        Args:
            amount: 金额
        """
        self.total_gold_spent += amount
    
    def record_unit_bought(self):
        """记录购买单位"""
        self.total_units_bought += 1
    
    def record_unit_lost(self):
        """记录失去单位"""
        self.total_units_lost += 1
    
    def record_damage(self, dealt, taken):
        """
        记录伤害
        
        Args:
            dealt: 造成的伤害
            taken: 受到的伤害
        """
        self.total_damage_dealt += dealt
        self.total_damage_taken += taken
    
    def update_streaks(self, winning_streak, losing_streak):
        """
        更新连胜/连败记录
        
        Args:
            winning_streak: 当前连胜
            losing_streak: 当前连败
        """
        if winning_streak > self.longest_winning_streak:
            self.longest_winning_streak = winning_streak
        
        if losing_streak > self.longest_losing_streak:
            self.longest_losing_streak = losing_streak
    
    def get_summary(self):
        """
        获取统计摘要
        
        Returns:
            dict: 统计信息
        """
        win_rate = (self.battles_won / self.battles_played * 100) if self.battles_played > 0 else 0
        
        return {
            'battles_played': self.battles_played,
            'battles_won': self.battles_won,
            'battles_lost': self.battles_lost,
            'win_rate': round(win_rate, 2),
            'highest_wave': self.highest_wave,
            'total_waves_completed': self.total_waves_completed,
            'total_gold_earned': self.total_gold_earned,
            'total_gold_spent': self.total_gold_spent,
            'total_interest_earned': self.total_interest_earned,
            'total_units_bought': self.total_units_bought,
            'total_units_lost': self.total_units_lost,
            'total_damage_dealt': self.total_damage_dealt,
            'total_damage_taken': self.total_damage_taken,
            'longest_winning_streak': self.longest_winning_streak,
            'longest_losing_streak': self.longest_losing_streak,
        }
    
    def get_summary_text(self):
        """
        获取统计摘要文本
        
        Returns:
            str: 摘要文本
        """
        stats = self.get_summary()
        
        return (
            "=== 游戏统计 ===\n"
            f"战斗次数: {stats['battles_played']}\n"
            f"胜利: {stats['battles_won']}  失败: {stats['battles_lost']}\n"
            f"胜率: {stats['win_rate']}%\n\n"
            f"最高波数: {stats['highest_wave']}\n"
            f"完成波数: {stats['total_waves_completed']}\n\n"
            f"金币收入: {stats['total_gold_earned']}\n"
            f"金币支出: {stats['total_gold_spent']}\n"
            f"利息收入: {stats['total_interest_earned']}\n\n"
            f"购买单位: {stats['total_units_bought']}\n"
            f"损失单位: {stats['total_units_lost']}\n\n"
            f"造成伤害: {stats['total_damage_dealt']}\n"
            f"受到伤害: {stats['total_damage_taken']}\n\n"
            f"最长连胜: {stats['longest_winning_streak']}\n"
            f"最长连败: {stats['longest_losing_streak']}"
        )
    
    def reset(self):
        """重置统计"""
        self.__init__()
