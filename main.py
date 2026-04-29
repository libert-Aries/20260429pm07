#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推箱子游戏主程序入口
"""

import os
import sys
import platform

from sokoban_game import (
    SokobanGame,
    Direction,
    Difficulty,
    PREDEFINED_LEVELS,
    DIFFICULTY_MAP,
)


class GameUI:
    def __init__(self):
        self.game = SokobanGame()
        self.in_game = False
        self.endgame_mode = False

    def clear_screen(self) -> None:
        if platform.system() == "Windows":
            os.system("cls")
        else:
            os.system("clear")

    def get_key(self) -> str:
        if platform.system() == "Windows":
            import msvcrt

            key = msvcrt.getch()
            if key in (b"\xe0", b"\x00"):
                key = msvcrt.getch()
                if key == b"H":
                    return "UP"
                elif key == b"P":
                    return "DOWN"
                elif key == b"K":
                    return "LEFT"
                elif key == b"M":
                    return "RIGHT"
            elif key == b"\x1b":
                return "ESC"
            elif key == b"\x08":
                return "BACKSPACE"
            elif key == b"\r":
                return "ENTER"
            elif key in (b"z", b"Z"):
                return "Z"
            elif key in (b"r", b"R"):
                return "R"
            elif key in (b"q", b"Q"):
                return "Q"
            try:
                return key.decode("utf-8")
            except:
                return key.decode("gbk", errors="ignore")
        else:
            import tty
            import termios

            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
                if ch == "\x1b":
                    ch2 = sys.stdin.read(1)
                    if ch2 == "[":
                        ch3 = sys.stdin.read(1)
                        if ch3 == "A":
                            return "UP"
                        elif ch3 == "B":
                            return "DOWN"
                        elif ch3 == "D":
                            return "LEFT"
                        elif ch3 == "C":
                            return "RIGHT"
                elif ch in ("z", "Z"):
                    return "Z"
                elif ch in ("r", "R"):
                    return "R"
                elif ch in ("q", "Q"):
                    return "Q"
                elif ch == "\r":
                    return "ENTER"
                elif ch == "\x7f":
                    return "BACKSPACE"
                return ch
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def print_header(self, title: str) -> None:
        print("=" * 50)
        print(f"{title:^50}")
        print("=" * 50)
        print()

    def print_footer(self) -> None:
        print()
        print("-" * 50)

    def show_main_menu(self) -> None:
        self.clear_screen()
        self.print_header("🎮 推箱子游戏 🎮")

        print("  当前连胜记录:")
        print(f"    🏆 最高连胜: {self.game.records.get_best_streak()} 关")
        print(f"    🔥 当前连胜: {self.game.records.get_current_streak()} 关")
        print()

        print("  请选择游戏模式:")
        print()
        print("    [1] 标准模式 - 选择难度挑战关卡")
        print("    [2] 残局挑战 - 挑战预设残局，冲击连胜")
        print("    [3] 设置 - 反转模式开关")
        print()
        print("    [Q] 退出游戏")
        print()

        self.print_footer()

    def show_difficulty_menu(self) -> None:
        self.clear_screen()
        self.print_header("🎯 选择难度 🎯")

        print("  请选择难度级别:")
        print()

        for i, difficulty in enumerate([Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD], 1):
            info = DIFFICULTY_MAP[difficulty]
            levels = self.game.get_available_levels(difficulty)
            print(f"    [{i}] {difficulty.value} ({len(levels)}关)")
            print(f"        箱子数: {info['min_boxes']}-{info['max_boxes']}个")
            print(f"        {info['description']}")
            print()

        print("    [B] 返回主菜单")
        print()
        self.print_footer()

    def show_level_menu(self, difficulty: Difficulty) -> None:
        self.clear_screen()
        levels = self.game.get_available_levels(difficulty)

        self.print_header(f"📋 {difficulty.value}难度 - 关卡列表 📋")

        print("  请选择要挑战的关卡:")
        print()

        for i, level in enumerate(levels, 1):
            box_count = sum(1 for row in level["map"] for cell in row if cell in [4, 6])
            print(f"    [{i}] {level['name']} ({box_count}个箱子)")

        print()
        print("    [B] 返回难度选择")
        print()
        self.print_footer()

    def show_settings_menu(self) -> None:
        self.clear_screen()
        self.print_header("⚙️ 游戏设置 ⚙️")

        print("  当前设置:")
        print()
        reverse_status = "已开启" if self.game.state.is_reverse_mode else "已关闭"
        print(f"    🔄 反转模式: {reverse_status}")
        print()

        print("  选项:")
        print()
        print("    [1] 切换反转模式 (方向键对向反转)")
        print()
        print("    [B] 返回主菜单")
        print()

        if self.game.state.is_reverse_mode:
            print("  💡 反转模式说明: 按向上会向下走，按向右会向左走，增加游戏趣味性!")
        print()
        self.print_footer()

    def show_endgame_menu(self) -> None:
        self.clear_screen()
        self.print_header("🏆 残局挑战模式 🏆")

        print("  残局模式说明:")
        print("  - 按预设顺序挑战残局关卡")
        print("  - 每过一关，连胜记录+1")
        print("  - 中途主动退出，连胜保留")
        print("  - 目标: 挑战最高连胜记录!")
        print()

        print("  当前连胜记录:")
        print(f"    🏆 最高连胜: {self.game.records.get_best_streak()} 关")
        print(f"    🔥 当前连胜: {self.game.records.get_current_streak()} 关")
        print()

        print("  选项:")
        print()
        print("    [1] 开始挑战残局")
        print("    [2] 重置当前连胜 (设为0)")
        print()
        print("    [B] 返回主菜单")
        print()
        self.print_footer()

    def render_game_board(self) -> None:
        if not self.game.state.current_level:
            return

        level_name = self.game.state.current_level.get("name", "未知关卡")
        difficulty = self.game.state.difficulty.value if self.game.state.difficulty else "未知"

        print(f"  📍 关卡: {level_name} | 难度: {difficulty}")
        print(f"  👣 步数: {self.game.state.move_count}")
        print(f"  📦 箱子数: {len(self.game.state.box_positions)} | 目标点: {len(self.game.state.target_positions)}")

        if self.game.state.is_reverse_mode:
            print(f"  🔄 反转模式: 开启 (↑=↓ ←=→)")
        else:
            print(f"  🔄 反转模式: 关闭")

        print()

        boxes_on_target = sum(
            1 for box in self.game.state.box_positions
            if box in self.game.state.target_positions
        )
        print(f"  🎯 进度: {boxes_on_target}/{len(self.game.state.target_positions)} 箱子已就位")
        print()

        for y in range(self.game.state.height):
            row_str = "    "
            for x in range(self.game.state.width):
                row_str += self.game.get_cell_display(x, y) + " "
            print(row_str)
        print()

        if self.game.state.game_won:
            print("  " + "=" * 40)
            print("  " + "🎉 恭喜通关! 🎉".center(40))
            print("  " + "=" * 40)
            print()
            if self.endgame_mode:
                new_streak = self.game.records.get_current_streak() + 1
                print(f"  🔥 当前连胜将增加到: {new_streak} 关!")
                print()

    def render_help(self) -> None:
        print("  操作说明:")
        print("    ↑↓←→ / WASD: 移动角色")
        print("    Z: 撤销上一步")
        print("    R: 重新开始当前关卡")
        print("    Q / ESC: 退出当前关卡")
        if self.game.state.game_won:
            print("    ENTER: 继续下一个操作")

    def run_game(self, level_data: dict, difficulty: Difficulty) -> str:
        self.game.load_level(level_data, difficulty)
        self.in_game = True
        deadlocked = False

        while self.in_game:
            self.clear_screen()
            self.print_header("🎮 游戏中 🎮")
            self.render_game_board()
            
            if deadlocked:
                print("  ⚠️  警告: 检测到死锁! 箱子无法移动了!")
                print("  建议按 [R] 重新开始或 [Z] 撤销")
                print()
            
            self.render_help()
            self.print_footer()

            if self.game.state.game_won:
                print("  按 [ENTER] 继续...")
                key = self.get_key()
                while key != "ENTER":
                    key = self.get_key()
                self.in_game = False
                return "win"

            key = self.get_key()

            if key == "UP" or key.upper() == "W":
                self.game.move_player(Direction.UP)
            elif key == "DOWN" or key.upper() == "S":
                self.game.move_player(Direction.DOWN)
            elif key == "LEFT" or key.upper() == "A":
                self.game.move_player(Direction.LEFT)
            elif key == "RIGHT" or key.upper() == "D":
                self.game.move_player(Direction.RIGHT)
            elif key == "Z":
                self.game.undo_move()
                deadlocked = False
            elif key == "R":
                self.game.load_level(level_data, difficulty)
                deadlocked = False
            elif key in ("Q", "ESC"):
                print("\n  确认退出当前关卡? (Y/N)")
                confirm = self.get_key()
                if confirm.upper() == "Y":
                    self.in_game = False
                    return "quit"

            if not self.game.state.game_won and self.game.state.move_count > 0:
                if self.game.check_deadlock():
                    deadlocked = True
                else:
                    deadlocked = False

        return "quit"

    def run_endgame_challenge(self) -> None:
        self.endgame_mode = True
        all_levels = []
        for diff in [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD]:
            all_levels.extend([(level, diff) for level in PREDEFINED_LEVELS.get(diff, [])])

        if not all_levels:
            print("  没有可用的残局关卡!")
            input("\n  按任意键返回...")
            self.endgame_mode = False
            return

        current_streak = self.game.records.get_current_streak()
        level_index = current_streak % len(all_levels)
        round_count = current_streak // len(all_levels)

        while True:
            level_data, difficulty = all_levels[level_index]

            self.clear_screen()
            self.print_header("🏆 残局挑战模式 🏆")
            print(f"  当前连胜: {self.game.records.get_current_streak()} 关")
            print(f"  最高记录: {self.game.records.get_best_streak()} 关")
            if round_count > 0:
                print(f"  已完成轮数: {round_count}")
            print()
            print(f"  下一关: {level_data['name']} ({difficulty.value})")
            print(f"  关卡进度: {level_index + 1}/{len(all_levels)}")
            print()
            print("  准备开始挑战! 按 [ENTER] 开始...")
            print("  按 [Q/ESC] 退出挑战 (连胜保留)")
            self.print_footer()

            key = self.get_key()
            while key != "ENTER":
                if key in ("Q", "ESC"):
                    self.endgame_mode = False
                    return
                key = self.get_key()

            result = self.run_game(level_data, difficulty)

            if result == "win":
                new_streak = self.game.records.increment_streak()
                level_index = (level_index + 1) % len(all_levels)
                if level_index == 0:
                    round_count += 1

                self.clear_screen()
                self.print_header("🎉 挑战成功! 🎉")
                print(f"  连胜 +1!")
                print(f"  当前连胜: {new_streak} 关")
                if new_streak == self.game.records.get_best_streak() and new_streak > 1:
                    print(f"  🏆 刷新最高记录!")
                if round_count > 0 and level_index == 0:
                    print(f"  🎊 恭喜完成第 {round_count} 轮!")
                print()
                print("  按 [ENTER] 继续下一关...")
                print("  按 [Q/ESC] 退出挑战模式 (连胜保留)")
                self.print_footer()

                key = self.get_key()
                while key not in ("ENTER", "Q", "ESC", "q"):
                    key = self.get_key()

                if key in ("Q", "ESC", "q"):
                    self.endgame_mode = False
                    return
            else:
                self.endgame_mode = False
                return

        self.endgame_mode = False

    def run(self) -> None:
        while True:
            self.show_main_menu()

            choice = self.get_key()

            if choice == "1":
                self._standard_mode_flow()
            elif choice == "2":
                self._endgame_mode_flow()
            elif choice == "3":
                self._settings_flow()
            elif choice.upper() == "Q":
                self.clear_screen()
                print("感谢游玩推箱子游戏! 再见!")
                sys.exit(0)

    def _standard_mode_flow(self) -> None:
        while True:
            self.show_difficulty_menu()
            choice = self.get_key()

            if choice == "1":
                self._level_select_flow(Difficulty.EASY)
            elif choice == "2":
                self._level_select_flow(Difficulty.MEDIUM)
            elif choice == "3":
                self._level_select_flow(Difficulty.HARD)
            elif choice.upper() == "B":
                return

    def _level_select_flow(self, difficulty: Difficulty) -> None:
        while True:
            self.show_level_menu(difficulty)
            levels = self.game.get_available_levels(difficulty)

            choice = self.get_key()

            if choice.isdigit():
                index = int(choice) - 1
                if 0 <= index < len(levels):
                    self.run_game(levels[index], difficulty)
            elif choice.upper() == "B":
                return

    def _settings_flow(self) -> None:
        while True:
            self.show_settings_menu()
            choice = self.get_key()

            if choice == "1":
                current = self.game.state.is_reverse_mode
                self.game.set_reverse_mode(not current)
            elif choice.upper() == "B":
                return

    def _endgame_mode_flow(self) -> None:
        while True:
            self.show_endgame_menu()
            choice = self.get_key()

            if choice == "1":
                self.run_endgame_challenge()
            elif choice == "2":
                self.game.records.reset_streak()
            elif choice.upper() == "B":
                return


def main() -> None:
    app = GameUI()
    app.run()


if __name__ == "__main__":
    main()
