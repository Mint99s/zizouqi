# -*- coding: utf-8 -*-
"""
自动战斗棋游戏 - 主入口文件
"""

import sys
import os
import pygame

# 初始化Pygame
pygame.init()

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    GAME_STATE_PREPARE, GAME_STATE_BATTLE, GAME_STATE_END,
    BOARD_X, BOARD_Y, BOARD_ROWS, BOARD_COLS, CELL_SIZE,
    SHOP_REFRESH_COST, UNIT_SIZE
)

from core.resource_manager import ResourceManager
from systems.board_system import PrepareBoard, BattleBoard
from systems.unit_system import PlayerUnit, EnemyUnit
from systems.shop_system import Shop, DragManager
from systems.economy_system import Economy
from systems.turn_system import TurnManager
from systems.wave_system import WaveManager
from systems.game_result_system import HealthSystem, BattleResult, GameOverChecker, GameStatistics
from ui.game_ui import GameUI


class AutoChessGame:
    """自动战斗棋游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        # 设置编码
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
        
        # 创建窗口
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("自动战斗棋 - Auto Chess")
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 资源目录
        self.assets_dir = os.path.join(os.path.dirname(__file__), 'assets')
        
        # 初始化资源管理器
        print("正在初始化资源管理器...")
        self.resource_manager = ResourceManager(self.assets_dir)
        
        # 生成资源（如果不存在）
        if not os.path.exists(os.path.join(self.assets_dir, 'units')):
            self.resource_manager.generate_all_resources()
        
        # 加载资源
        self.resource_manager.load_all_resources()
        
        # 初始化UI
        print("正在初始化UI...")
        self.game_ui = GameUI(self.screen, self.resource_manager)
        
        # 初始化游戏系统
        print("正在初始化游戏系统...")
        self._init_game_systems()
        
        # 游戏状态
        self.game_state = GAME_STATE_PREPARE
        
        # 拖拽相关
        self.drag_manager = DragManager()
        self.hovered_unit = None
        
        # 运行标志
        self.running = True
        
        print("游戏初始化完成！")
    
    def _init_game_systems(self):
        """初始化所有游戏系统"""
        # 棋盘系统
        self.prepare_board = PrepareBoard()
        self.battle_board = BattleBoard()
        
        # 商店系统
        self.shop = Shop()
        
        # 经济系统
        self.economy = Economy()
        
        # 回合系统
        self.turn_manager = TurnManager()
        
        # 波次系统
        self.wave_manager = WaveManager()
        
        # 生命值系统
        self.health_system = HealthSystem()
        
        # 游戏结束检查器
        self.game_over_checker = GameOverChecker()
        
        # 统计系统
        self.statistics = GameStatistics()
        
        # 注册回合系统回调
        self.turn_manager.on_prepare_start = self._on_prepare_start
        self.turn_manager.on_battle_start = self._on_battle_start
        self.turn_manager.on_battle_end = self._on_battle_end
    
    def _on_prepare_start(self, round_number):
        """
        准备阶段开始回调
        
        Args:
            round_number: 回合数
        """
        print(f"\n=== 第 {round_number} 回合 准备阶段 ===")
        
        # 应用回合收入
        income = self.economy.apply_turn_income(round_number)
        print(f"回合收入: +{income} 金币")
        
        # 刷新商店（免费）
        self.shop.refresh(free=True)
        print("商店已刷新")
        
        # 更新统计
        self.statistics.record_gold_earned(income)
    
    def _on_battle_start(self, round_number, battle_board):
        """
        战斗阶段开始回调
        
        Args:
            round_number: 回合数
            battle_board: 战斗棋盘
        """
        print(f"\n=== 第 {round_number} 回合 战斗阶段 ===")
        
        player_units = battle_board.get_player_units()
        enemy_units = battle_board.get_enemy_units()
        
        print(f"玩家单位: {len(player_units)} 个")
        print(f"敌人单位: {len(enemy_units)} 个")
    
    def _on_battle_end(self, round_number, player_won, battle_board, economy):
        """
        战斗结束回调
        
        Args:
            round_number: 回合数
            player_won: 玩家是否获胜
            battle_board: 战斗棋盘
            economy: 经济系统
        """
        # 计算战斗结果
        player_units_remaining = len(battle_board.get_player_units())
        enemy_units_remaining = len(battle_board.get_enemy_units())
        
        battle_result = BattleResult(
            player_won=player_won,
            player_units_remaining=player_units_remaining,
            enemy_units_remaining=enemy_units_remaining
        )
        
        print(f"\n战斗结果: {'胜利' if player_won else '失败'}")
        
        # 应用伤害（失败时）
        if not player_won:
            damage = battle_result.get_damage()
            self.health_system.take_damage(damage, source=f'第{round_number}波战斗')
            print(f"受到伤害: -{damage} 生命值")
            self.statistics.record_damage(0, damage)
        
        # 波次奖励
        if player_won:
            wave_reward = self.wave_manager.get_current_wave_reward()
            self.economy.add_gold(wave_reward, source='wave_reward')
            print(f"波次奖励: +{wave_reward} 金币")
            self.statistics.record_gold_earned(wave_reward, 'wave_reward')
        
        # 更新统计
        self.statistics.record_battle(player_won)
        self.statistics.record_wave(round_number, player_won)
        self.statistics.update_streaks(self.economy.winning_streak, self.economy.losing_streak)
        
        # 检查游戏是否结束
        game_over, game_won, reason = self.game_over_checker.check_game_over(
            self.health_system, 
            round_number, 
            player_won
        )
        
        if game_over:
            print(f"\n{reason}")
            self.game_state = GAME_STATE_END
    
    def start_game(self):
        """开始游戏"""
        print("\n" + "="*50)
        print("欢迎来到自动战斗棋！")
        print("="*50)
        print("\n游戏说明:")
        print("1. 在准备阶段购买单位并放置到棋盘上")
        print("2. 点击'开始战斗'进入战斗阶段")
        print("3. 每回合结束会获得金币和利息")
        print("4. 战败会损失生命值，生命值耗尽则游戏结束")
        print("5. 通过第10波即可获胜！")
        print("\n操作说明:")
        print("- 点击商店单位购买")
        print("- 拖拽单位到棋盘放置")
        print("- 点击刷新按钮刷新商店")
        print("="*50 + "\n")
        
        # 开始第一回合
        self.turn_manager.start_game()
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_down(event.pos)
            
            elif event.type == pygame.MOUSEBUTTONUP:
                self._handle_mouse_up(event.pos)
            
            elif event.type == pygame.MOUSEMOTION:
                self._handle_mouse_motion(event.pos)
    
    def _handle_mouse_down(self, pos):
        """
        处理鼠标按下事件
        
        Args:
            pos: 鼠标位置 (x, y)
        """
        if self.game_state != GAME_STATE_PREPARE:
            return
        
        mouse_x, mouse_y = pos
        
        # 检查是否点击了按钮
        button_id = self.game_ui.get_clicked_button(pos)
        if button_id == 'refresh':
            self._refresh_shop()
            return
        elif button_id == 'start_battle':
            self._start_battle()
            return
        elif button_id == 'restart':
            self._restart_game()
            return
        
        # 检查是否点击了商店单位
        for i, item in enumerate(self.shop.items):
            if item.is_point_in(mouse_x, mouse_y):
                # 尝试购买
                if self.economy.can_afford(item.cost):
                    success, unit, cost = self.shop.buy_item(i, self.economy.gold)
                    if success:
                        self.economy.spend_gold(cost, source='buy_unit')
                        self.prepare_board.add_to_bench(unit)
                        print(f"购买了 {item.name}，花费 {cost} 金币")
                        self.statistics.record_unit_bought()
                        self.statistics.record_gold_spent(cost)
                else:
                    print(f"金币不足！需要 {item.cost} 金币")
                return
        
        # 检查是否点击了替补席单位
        bench_unit = self.prepare_board.get_bench_unit_at(
            mouse_x, mouse_y, 
            self.game_ui.bench_x, self.game_ui.bench_y,
            self.game_ui.bench_unit_size
        )
        if bench_unit:
            # 开始拖拽替补席单位
            self.prepare_board.remove_from_bench(bench_unit)
            self.drag_manager.start_drag(
                bench_unit, mouse_x, mouse_y,
                source='bench'
            )
            return
        
        # 检查是否点击了棋盘上的单位
        cell = self.prepare_board.get_cell_at_position(mouse_x, mouse_y)
        if cell and cell.unit:
            # 开始拖拽棋盘单位
            unit = cell.remove_unit()
            self.drag_manager.start_drag(
                unit, mouse_x, mouse_y,
                source='board',
                source_cell=cell
            )
            return
    
    def _handle_mouse_up(self, pos):
        """
        处理鼠标释放事件
        
        Args:
            pos: 鼠标位置 (x, y)
        """
        if not self.drag_manager.is_dragging:
            return
        
        mouse_x, mouse_y = pos
        
        # 结束拖拽
        dragged_unit, source, source_index, source_cell = self.drag_manager.end_drag()
        
        if not dragged_unit:
            return
        
        # 检查是否拖到了棋盘上
        cell = self.prepare_board.get_cell_at_position(mouse_x, mouse_y)
        
        if cell and cell.is_player_side and cell.unit is None:
            # 放置到棋盘
            cell.place_unit(dragged_unit)
            print(f"放置了 {dragged_unit.name} 到 ({cell.row}, {cell.col})")
        elif source == 'bench':
            # 放回替补席
            self.prepare_board.add_to_bench(dragged_unit)
        elif source == 'board' and source_cell:
            # 放回原位置
            source_cell.place_unit(dragged_unit)
        else:
            # 其他情况，放回替补席
            self.prepare_board.add_to_bench(dragged_unit)
    
    def _handle_mouse_motion(self, pos):
        """
        处理鼠标移动事件
        
        Args:
            pos: 鼠标位置 (x, y)
        """
        mouse_x, mouse_y = pos
        
        # 更新拖拽
        if self.drag_manager.is_dragging:
            self.drag_manager.update_drag(mouse_x, mouse_y)
        
        # 更新按钮悬停状态
        self.game_ui.update_button_hover(pos)
        
        # 检查悬停的单位（用于提示框）
        self.hovered_unit = None
        
        if self.game_state == GAME_STATE_PREPARE:
            # 检查棋盘上的单位
            cell = self.prepare_board.get_cell_at_position(mouse_x, mouse_y)
            if cell and cell.unit:
                self.hovered_unit = cell.unit
                return
            
            # 检查替补席单位
            bench_unit = self.prepare_board.get_bench_unit_at(
                mouse_x, mouse_y,
                self.game_ui.bench_x, self.game_ui.bench_y,
                self.game_ui.bench_unit_size
            )
            if bench_unit:
                self.hovered_unit = bench_unit
                return
            
            # 检查商店单位
            for item in self.shop.items:
                if item.is_point_in(mouse_x, mouse_y):
                    # 创建临时单位用于显示信息
                    temp_unit = PlayerUnit(item.unit_type)
                    self.hovered_unit = temp_unit
                    return
    
    def _refresh_shop(self):
        """刷新商店"""
        if self.economy.can_afford(SHOP_REFRESH_COST):
            self.economy.spend_gold(SHOP_REFRESH_COST, source='refresh')
            self.shop.refresh()
            print("商店已刷新")
            self.statistics.record_gold_spent(SHOP_REFRESH_COST)
        else:
            print(f"金币不足！刷新需要 {SHOP_REFRESH_COST} 金币")
    
    def _start_battle(self):
        """开始战斗"""
        # 检查是否有单位在棋盘上
        player_units = self.prepare_board.get_player_units()
        
        if not player_units:
            print("请先将单位放置到棋盘上！")
            return
        
        # 获取当前波次敌人
        enemy_units = self.wave_manager.start_wave(self.turn_manager.current_round)
        
        # 设置战斗棋盘
        self.battle_board.setup_from_prepare(self.prepare_board, enemy_units)
        
        # 开始战斗阶段
        self.game_state = GAME_STATE_BATTLE
        self.turn_manager.start_battle_phase(self.battle_board, self.economy)
    
    def _restart_game(self):
        """重新开始游戏"""
        print("\n" + "="*50)
        print("重新开始游戏...")
        print("="*50 + "\n")
        
        # 重置所有系统
        self.prepare_board.clear_all()
        self.battle_board.clear_board()
        self.shop.reset()
        self.economy.reset()
        self.health_system.reset()
        self.game_over_checker.reset()
        self.statistics.reset()
        self.wave_manager.reset()
        
        # 重新开始游戏
        self.game_state = GAME_STATE_PREPARE
        self.start_game()
    
    def update(self):
        """更新游戏状态"""
        if self.game_state == GAME_STATE_BATTLE:
            # 更新战斗
            battle_ended = self.turn_manager.update_battle(self.battle_board, self.economy)
            
            if battle_ended:
                # 战斗结束，回到准备阶段
                if self.game_state != GAME_STATE_END:
                    self.game_state = GAME_STATE_PREPARE
    
    def render(self):
        """渲染游戏画面"""
        # 清除屏幕
        self.game_ui.draw_background()
        
        if self.game_state == GAME_STATE_PREPARE:
            # 准备阶段
            
            # 绘制棋盘
            self.game_ui.draw_prepare_board(self.prepare_board)
            
            # 绘制替补席
            self.game_ui.draw_bench(self.prepare_board)
            
            # 绘制商店
            self.game_ui.draw_shop(self.shop, self.economy.gold)
            
            # 绘制下一波预览
            self.game_ui.draw_next_wave_preview(self.wave_manager)
            
            # 绘制拖拽中的单位
            mouse_pos = pygame.mouse.get_pos()
            self.game_ui.draw_dragged_unit(self.drag_manager, mouse_pos)
            
            # 绘制单位提示框
            if self.hovered_unit:
                self.game_ui.draw_unit_tooltip(self.hovered_unit, mouse_pos)
        
        elif self.game_state == GAME_STATE_BATTLE:
            # 战斗阶段
            
            # 绘制战斗棋盘
            self.game_ui.draw_battle_board(self.battle_board)
            
            # 绘制战斗日志
            self.game_ui.draw_battle_log(self.turn_manager)
        
        elif self.game_state == GAME_STATE_END:
            # 游戏结束
            
            # 先绘制准备阶段背景（半透明效果）
            self.game_ui.draw_prepare_board(self.prepare_board)
            self.game_ui.draw_shop(self.shop, self.economy.gold)
            
            # 绘制游戏结束界面
            self.game_ui.draw_game_over(
                self.game_over_checker.is_victory(),
                self.game_over_checker.get_game_over_reason(),
                self.statistics
            )
        
        # 绘制HUD（始终显示）
        self.game_ui.draw_hud(
            self.economy, 
            self.health_system, 
            self.turn_manager, 
            self.wave_manager,
            self.game_state
        )
        
        # 绘制按钮
        self.game_ui.draw_buttons(self.game_state)
        
        # 更新显示
        pygame.display.flip()
    
    def run(self):
        """运行游戏主循环"""
        # 开始游戏
        self.start_game()
        
        # 主循环
        while self.running:
            # 处理事件
            self.handle_events()
            
            # 更新游戏
            self.update()
            
            # 渲染
            self.render()
            
            # 控制帧率
            self.clock.tick(FPS)
        
        # 退出
        print("\n感谢游玩！")
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    # 设置控制台编码
    if sys.platform == 'win32':
        os.system('chcp 65001 > nul')
    
    # 创建游戏实例并运行
    game = AutoChessGame()
    game.run()


if __name__ == '__main__':
    main()
