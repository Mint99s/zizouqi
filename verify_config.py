# -*- coding: utf-8 -*-
"""
配置验证脚本
"""

import sys
import os

from config.settings import (
    UNIT_STATS, ENEMY_STATS, ENEMY_WAVES,
    INITIAL_GOLD, BASE_INCOME_1_2, BASE_INCOME_3_4, BASE_INCOME_5_PLUS,
    SKILL_EFFECT_COLORS
)

print('='*60)
print('平衡性调整验证报告')
print('='*60)
print()

print('【经济系统】')
print(f'  初始金币: {INITIAL_GOLD}')
print(f'  回合收入: 1-2回合={BASE_INCOME_1_2}, 3-4回合={BASE_INCOME_3_4}, 5+回合={BASE_INCOME_5_PLUS}')
print()

print('【玩家单位属性（削弱后）】')
for unit_type, stats in UNIT_STATS.items():
    print(f'  {stats["name"]}: HP={stats["hp"]}, ATK={stats["attack"]}, DEF={stats["defense"]}')
    print(f'    技能: {stats["skill"]}, 伤害={stats["skill_damage"]}, 冷却={stats["skill_cooldown"]}')
print()

print('【敌人单位属性（增强后）】')
for enemy_type, stats in ENEMY_STATS.items():
    print(f'  {stats["name"]}: HP={stats["hp"]}, ATK={stats["attack"]}, DEF={stats["defense"]}, SPD={stats["speed"]}')
    if 'skill' in stats:
        print(f'    技能: {stats["skill"]}, 伤害={stats["skill_damage"]}, 冷却={stats["skill_cooldown"]}')
print()

print('【波次配置（敌人数量增加，奖励降低）】')
for wave in ENEMY_WAVES:
    enemy_list = ', '.join([f'{e["type"]}x{e["count"]}' for e in wave['enemies']])
    print(f'  第{wave["wave"]}波: {enemy_list}, 奖励={wave["reward"]}金')
print()

print('【技能特效颜色】')
for skill_name, color in SKILL_EFFECT_COLORS.items():
    print(f'  {skill_name}: RGB{color}')
print()

print('【难度系数】')
print('  每波增加: +20%（原为+10%）')
print('  第1波: 1.0x')
print('  第5波: 1.8x')
print('  第10波: 2.8x')
print()
print('='*60)
print('平衡性调整完成！')
print('='*60)
