# -*- coding: utf-8 -*-
"""
回合系统 - 管理准备阶段和战斗阶段的切换
"""

import sys
import os
import time

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    GAME_STATE_PREPARE, GAME_STATE_BATTLE, GAME_STATE_END,
    BATTLE_TICK_RATE
)
from systems.unit_system import BattleCalculator


class TurnManager:
    """回合管理器"""
    
    def __init__(self):
        """初始化回合管理器"""
        # 当前回合数
        self.current_round = 1
        
        # 游戏状态
        self.game_state = GAME_STATE_PREPARE
        
        # 阶段计时器
        self.phase_timer = 0
        
        # 战斗相关
        self.battle_start_time = 0
        self.last_battle_tick = 0
        self.battle_log = []
        
        # 回调函数
        self.on_prepare_start = None
        self.on_battle_start = None
        self.on_battle_tick = None
        self.on_battle_end = None
        self.on_round_end = None
    
    def start_game(self):
        """开始游戏"""
        self.current_round = 1
        self.game_state = GAME_STATE_PREPARE
        self.battle_log = []
        
        # 触发准备阶段开始回调
        if self.on_prepare_start:
            self.on_prepare_start(self.current_round)
    
    def start_prepare_phase(self):
        """开始准备阶段"""
        self.game_state = GAME_STATE_PREPARE
        self.phase_timer = 0
        
        # 触发准备阶段开始回调
        if self.on_prepare_start:
            self.on_prepare_start(self.current_round)
    
    def start_battle_phase(self, battle_board, economy):
        """
        开始战斗阶段
        
        Args:
            battle_board: 战斗棋盘
            economy: 经济系统
        
        Returns:
            bool: 是否成功开始战斗
        """
        # 检查是否有战斗单位
        player_units = battle_board.get_player_units()
        enemy_units = battle_board.get_enemy_units()
        
        if not player_units:
            # 玩家没有单位，直接失败
            self._handle_battle_result(False, battle_board, economy)
            return False
        
        if not enemy_units:
            # 敌人没有单位，直接胜利
            self._handle_battle_result(True, battle_board, economy)
            return False
        
        self.game_state = GAME_STATE_BATTLE
        self.battle_start_time = time.time()
        self.last_battle_tick = time.time()
        self.battle_log = []
        
        # 记录战斗开始
        self.battle_log.append(f"第 {self.current_round} 回合战斗开始！")
        self.battle_log.append(f"玩家单位: {len(player_units)} 个")
        self.battle_log.append(f"敌人单位: {len(enemy_units)} 个")
        
        # 触发战斗开始回调
        if self.on_battle_start:
            self.on_battle_start(self.current_round, battle_board)
        
        return True
    
    def update_battle(self, battle_board, economy):
        """
        更新战斗状态
        
        Args:
            battle_board: 战斗棋盘
            economy: 经济系统
        
        Returns:
            bool: 战斗是否结束
        """
        if self.game_state != GAME_STATE_BATTLE:
            return False
        
        current_time = time.time()
        
        # 检查是否到了战斗更新时间
        if current_time - self.last_battle_tick >= BATTLE_TICK_RATE / 1000:
            self.last_battle_tick = current_time
            
            # 执行战斗逻辑
            battle_ended = self._execute_battle_tick(battle_board)
            
            # 触发战斗更新回调
            if self.on_battle_tick:
                self.on_battle_tick(battle_board, self.battle_log)
            
            if battle_ended:
                # 判断胜负
                player_units = battle_board.get_player_units()
                enemy_units = battle_board.get_enemy_units()
                
                player_won = len(player_units) > 0 and len(enemy_units) == 0
                
                # 处理战斗结果
                self._handle_battle_result(player_won, battle_board, economy)
                
                return True
        
        return False
    
    def _execute_battle_tick(self, battle_board):
        """
        执行战斗逻辑
        
        Args:
            battle_board: 战斗棋盘
        
        Returns:
            bool: 战斗是否结束
        """
        # 获取所有存活单位
        all_units = battle_board.get_all_units()
        
        if not all_units:
            return True
        
        # 按行动条排序
        all_units.sort(key=lambda u: u.action_bar, reverse=True)
        
        # 检查是否有单位可以行动
        for unit in all_units:
            if unit.is_dead:
                continue
            
            # 增加行动条
            can_act = unit.tick_action_bar()
            
            if can_act:
                # 寻找目标
                target = BattleCalculator.find_target(unit, battle_board)
                
                if target:
                    # 检查是否在攻击范围内
                    if unit.is_in_range(target):
                        # 攻击
                        self._perform_unit_attack(unit, target)
                    else:
                        # 移动向目标（简化版：只更新位置，实际移动需要更多逻辑）
                        self._move_unit_towards(unit, target, battle_board)
                
                # 重置行动条
                unit.reset_action_bar()
        
        # 移除死亡单位
        battle_board.remove_dead_units()
        
        # 检查战斗是否结束
        player_units = battle_board.get_player_units()
        enemy_units = battle_board.get_enemy_units()
        
        return len(player_units) == 0 or len(enemy_units) == 0
    
    def _perform_unit_attack(self, attacker, target):
        """
        执行单位攻击
        
        Args:
            attacker: 攻击方
            target: 目标
        """
        # 检查是否可以使用技能
        use_skill = False
        if attacker.skill and attacker.skill.can_use():
            # 有30%几率使用技能
            import random
            if random.random() < 0.3:
                use_skill = True
        
        # 执行攻击
        result = BattleCalculator.perform_attack(attacker, target, is_skill=use_skill)
        
        # 记录战斗日志
        attacker_name = f"[玩家]{attacker.name}" if attacker.is_player else f"[敌人]{attacker.name}"
        target_name = f"[玩家]{target.name}" if target.is_player else f"[敌人]{target.name}"
        
        if result['is_skill']:
            log_msg = f"{attacker_name} 使用 {result['skill_name']} 对 {target_name} 造成 {result['damage']} 点伤害"
        else:
            log_msg = f"{attacker_name} 攻击 {target_name} 造成 {result['damage']} 点伤害"
        
        if result['is_crit']:
            log_msg += "（暴击！）"
        
        if result['is_kill']:
            log_msg += f" - {target_name} 被击杀！"
        
        self.battle_log.append(log_msg)
    
    def _move_unit_towards(self, unit, target, battle_board):
        """
        移动单位向目标靠近（简化版）
        
        Args:
            unit: 移动的单位
            target: 目标单位
            battle_board: 战斗棋盘
        """
        # 简化版：只更新单位的像素位置，不实际移动格子
        # 实际游戏中需要更复杂的路径寻找
        
        dx = target.x - unit.x
        dy = target.y - unit.y
        
        distance = (dx ** 2 + dy ** 2) ** 0.5
        
        if distance > 0:
            # 移动速度（每帧移动的像素数）
            move_speed = 20
            
            unit.x += (dx / distance) * move_speed
            unit.y += (dy / distance) * move_speed
    
    def _handle_battle_result(self, player_won, battle_board, economy):
        """
        处理战斗结果
        
        Args:
            player_won: 玩家是否获胜
            battle_board: 战斗棋盘
            economy: 经济系统
        """
        # 更新连胜/连败
        economy.update_streak(player_won)
        
        # 记录战斗结果
        if player_won:
            self.battle_log.append("战斗胜利！")
            if economy.winning_streak > 1:
                self.battle_log.append(f"当前连胜：{economy.winning_streak} 场")
        else:
            self.battle_log.append("战斗失败！")
            if economy.losing_streak > 1:
                self.battle_log.append(f"当前连败：{economy.losing_streak} 场")
        
        # 触发战斗结束回调
        if self.on_battle_end:
            self.on_battle_end(self.current_round, player_won, battle_board, economy)
        
        # 进入下一回合准备阶段
        self.next_round()
    
    def next_round(self):
        """进入下一回合"""
        self.current_round += 1
        
        # 触发回合结束回调
        if self.on_round_end:
            self.on_round_end(self.current_round - 1)
        
        # 开始准备阶段
        self.start_prepare_phase()
    
    def end_game(self):
        """结束游戏"""
        self.game_state = GAME_STATE_END
    
    def is_prepare_phase(self):
        """
        检查是否为准备阶段
        
        Returns:
            bool: 是否为准备阶段
        """
        return self.game_state == GAME_STATE_PREPARE
    
    def is_battle_phase(self):
        """
        检查是否为战斗阶段
        
        Returns:
            bool: 是否为战斗阶段
        """
        return self.game_state == GAME_STATE_BATTLE
    
    def is_game_ended(self):
        """
        检查游戏是否结束
        
        Returns:
            bool: 游戏是否结束
        """
        return self.game_state == GAME_STATE_END
    
    def get_battle_log(self, max_lines=10):
        """
        获取战斗日志
        
        Args:
            max_lines: 最大行数
        
        Returns:
            list: 战斗日志列表
        """
        if max_lines <= 0:
            return self.battle_log
        
        return self.battle_log[-max_lines:]
    
    def get_state_info(self):
        """
        获取状态信息
        
        Returns:
            dict: 状态信息
        """
        return {
            'current_round': self.current_round,
            'game_state': self.game_state,
            'battle_log_count': len(self.battle_log),
        }
