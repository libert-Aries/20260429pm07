#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
推箱子小游戏 (Sokoban Game)
支持难度选择、残局挑战、方向键反转模式
"""

import json
import os
import sys
from enum import Enum
from typing import List, Tuple, Optional, Dict, Any


class CellType(Enum):
    EMPTY = 0
    WALL = 1
    TARGET = 2
    PLAYER = 3
    BOX = 4
    PLAYER_ON_TARGET = 5
    BOX_ON_TARGET = 6


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class Difficulty(Enum):
    EASY = "简单"
    MEDIUM = "中等"
    HARD = "困难"


DIFFICULTY_MAP = {
    Difficulty.EASY: {"min_boxes": 1, "max_boxes": 2, "description": "1-2个箱子，路线简单"},
    Difficulty.MEDIUM: {"min_boxes": 3, "max_boxes": 4, "description": "3-4个箱子，需要思考"},
    Difficulty.HARD: {"min_boxes": 5, "max_boxes": 7, "description": "5-7个箱子，挑战推理能力"},
}


PREDEFINED_LEVELS = {
    Difficulty.EASY: [
        {
            "name": "入门1",
            "width": 7,
            "height": 7,
            "map": [
                [1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 1],
                [1, 0, 3, 4, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1],
            ]
        },
        {
            "name": "入门2",
            "width": 8,
            "height": 7,
            "map": [
                [1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 3, 0, 4, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 0, 4, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1],
            ]
        },
        {
            "name": "入门3",
            "width": 9,
            "height": 8,
            "map": [
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 0, 3, 0, 0, 0, 4, 0, 1],
                [1, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 1, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 1, 0, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
            ]
        },
    ],
    Difficulty.MEDIUM: [
        {
            "name": "挑战1",
            "width": 9,
            "height": 8,
            "map": [
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 3, 4, 0, 4, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 4, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
            ]
        },
        {
            "name": "挑战2",
            "width": 10,
            "height": 9,
            "map": [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 3, 0, 4, 0, 4, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 4, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 4, 0, 0, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            ]
        },
    ],
    Difficulty.HARD: [
        {
            "name": "大师1",
            "width": 11,
            "height": 10,
            "map": [
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 3, 0, 4, 0, 4, 0, 4, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                [1, 0, 4, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 4, 0, 0, 0, 0, 0, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            ]
        },
    ],
}


class GameState:
    def __init__(self):
        self.map_data: List[List[int]] = []
        self.width: int = 0
        self.height: int = 0
        self.player_pos: Tuple[int, int] = (0, 0)
        self.box_positions: List[Tuple[int, int]] = []
        self.target_positions: List[Tuple[int, int]] = []
        self.move_history: List[Any] = []
        self.current_level: Optional[Dict] = None
        self.difficulty: Optional[Difficulty] = None
        self.is_reverse_mode: bool = False
        self.game_won: bool = False
        self.move_count: int = 0


class RecordManager:
    RECORD_FILE = "sokoban_records.json"

    def __init__(self):
        self.records: Dict[str, Any] = self._load_records()

    def _load_records(self) -> Dict[str, Any]:
        if os.path.exists(self.RECORD_FILE):
            try:
                with open(self.RECORD_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {
            "best_streak": 0,
            "current_streak": 0,
            "completed_endgames": [],
            "levels_beaten": {}
        }

    def _save_records(self) -> None:
        try:
            with open(self.RECORD_FILE, "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except IOError:
            print("无法保存记录文件")

    def get_best_streak(self) -> int:
        return self.records.get("best_streak", 0)

    def get_current_streak(self) -> int:
        return self.records.get("current_streak", 0)

    def increment_streak(self) -> int:
        current = self.get_current_streak() + 1
        self.records["current_streak"] = current
        if current > self.get_best_streak():
            self.records["best_streak"] = current
        self._save_records()
        return current

    def reset_streak(self) -> None:
        self.records["current_streak"] = 0
        self._save_records()

    def mark_level_complete(self, difficulty: Difficulty, level_name: str) -> None:
        diff_key = difficulty.value
        if diff_key not in self.records["levels_beaten"]:
            self.records["levels_beaten"][diff_key] = []
        if level_name not in self.records["levels_beaten"][diff_key]:
            self.records["levels_beaten"][diff_key].append(level_name)
        self._save_records()


class SokobanGame:
    def __init__(self):
        self.state = GameState()
        self.records = RecordManager()

    def load_level(self, level_data: Dict, difficulty: Difficulty) -> None:
        self.state.map_data = [row[:] for row in level_data["map"]]
        self.state.width = level_data["width"]
        self.state.height = level_data["height"]
        self.state.current_level = level_data
        self.state.difficulty = difficulty
        self.state.game_won = False
        self.state.move_count = 0
        self.state.move_history = []
        self._parse_map()

    def _parse_map(self) -> None:
        self.state.player_pos = (0, 0)
        self.state.box_positions = []
        self.state.target_positions = []

        for y, row in enumerate(self.state.map_data):
            for x, cell in enumerate(row):
                if cell in [CellType.PLAYER.value, CellType.PLAYER_ON_TARGET.value]:
                    self.state.player_pos = (x, y)
                if cell in [CellType.BOX.value, CellType.BOX_ON_TARGET.value]:
                    self.state.box_positions.append((x, y))
                if cell in [CellType.TARGET.value, CellType.PLAYER_ON_TARGET.value, CellType.BOX_ON_TARGET.value]:
                    self.state.target_positions.append((x, y))

    def get_cell_display(self, x: int, y: int) -> str:
        cell = self.state.map_data[y][x]
        is_target = (x, y) in self.state.target_positions
        is_player = (x, y) == self.state.player_pos
        is_box = (x, y) in self.state.box_positions

        if cell == CellType.WALL.value:
            return "■"
        elif is_player and is_target:
            return "☺"
        elif is_player:
            return "●"
        elif is_box and is_target:
            return "★"
        elif is_box:
            return "□"
        elif is_target:
            return "○"
        else:
            return " "

    def _get_direction(self, direction: Direction) -> Tuple[int, int]:
        dx, dy = direction.value
        if self.state.is_reverse_mode:
            return (-dx, -dy)
        return dx, dy

    def move_player(self, direction: Direction) -> bool:
        if self.state.game_won:
            return False

        dx, dy = self._get_direction(direction)
        px, py = self.state.player_pos
        new_px, new_py = px + dx, py + dy

        if not (0 <= new_px < self.state.width and 0 <= new_py < self.state.height):
            return False

        if self.state.map_data[new_py][new_px] == CellType.WALL.value:
            return False

        if (new_px, new_py) in self.state.box_positions:
            box_new_x, box_new_y = new_px + dx, new_py + dy
            if not (0 <= box_new_x < self.state.width and 0 <= box_new_y < self.state.height):
                return False
            if self.state.map_data[box_new_y][box_new_x] == CellType.WALL.value:
                return False
            if (box_new_x, box_new_y) in self.state.box_positions:
                return False

            old_player_pos = (px, py)
            old_box_pos = (new_px, new_py)

            self.state.player_pos = (new_px, new_py)
            self.state.box_positions.remove(old_box_pos)
            self.state.box_positions.append((box_new_x, box_new_y))

            self.state.move_history.append({
                "direction": direction,
                "player_before": old_player_pos,
                "player_after": (new_px, new_py),
                "box_before": old_box_pos,
                "box_after": (box_new_x, box_new_y),
                "moved_box": True
            })
        else:
            old_player_pos = (px, py)
            self.state.player_pos = (new_px, new_py)

            self.state.move_history.append({
                "direction": direction,
                "player_before": old_player_pos,
                "player_after": (new_px, new_py),
                "moved_box": False
            })

        self.state.move_count += 1
        self._check_win()
        return True

    def undo_move(self) -> bool:
        if not self.state.move_history:
            return False

        move = self.state.move_history.pop()
        self.state.player_pos = move["player_before"]
        
        if self.state.move_count > 0:
            self.state.move_count -= 1

        if move["moved_box"]:
            self.state.box_positions.remove(move["box_after"])
            self.state.box_positions.append(move["box_before"])

        if self.state.game_won:
            self.state.game_won = False

        return True

    def _check_win(self) -> None:
        boxes_on_target = 0
        for box in self.state.box_positions:
            if box in self.state.target_positions:
                boxes_on_target += 1

        if boxes_on_target == len(self.state.target_positions):
            self.state.game_won = True
            if self.state.current_level and self.state.difficulty:
                self.records.mark_level_complete(
                    self.state.difficulty,
                    self.state.current_level["name"]
                )

    def get_available_levels(self, difficulty: Difficulty) -> List[Dict]:
        return PREDEFINED_LEVELS.get(difficulty, [])

    def set_reverse_mode(self, enabled: bool) -> None:
        self.state.is_reverse_mode = enabled

    def check_deadlock(self) -> bool:
        for box_pos in self.state.box_positions:
            if box_pos in self.state.target_positions:
                continue
            if self._is_box_stuck(box_pos):
                return True
        return False

    def _is_box_stuck(self, box_pos: Tuple[int, int]) -> bool:
        bx, by = box_pos
        
        is_wall_north = (
            by - 1 < 0 or 
            self.state.map_data[by - 1][bx] == CellType.WALL.value or
            (bx, by - 1) in self.state.box_positions
        )
        is_wall_south = (
            by + 1 >= self.state.height or 
            self.state.map_data[by + 1][bx] == CellType.WALL.value or
            (bx, by + 1) in self.state.box_positions
        )
        is_wall_west = (
            bx - 1 < 0 or 
            self.state.map_data[by][bx - 1] == CellType.WALL.value or
            (bx - 1, by) in self.state.box_positions
        )
        is_wall_east = (
            bx + 1 >= self.state.width or 
            self.state.map_data[by][bx + 1] == CellType.WALL.value or
            (bx + 1, by) in self.state.box_positions
        )
        
        if (is_wall_north and is_wall_west):
            nw_target = (bx - 1, by - 1) in self.state.target_positions
            if not nw_target:
                if not (bx - 1 >= 0 and by - 1 >= 0 and 
                        self.state.map_data[by - 1][bx - 1] != CellType.WALL.value and
                        (bx - 1, by - 1) not in self.state.box_positions):
                    return True
        
        if (is_wall_north and is_wall_east):
            ne_target = (bx + 1, by - 1) in self.state.target_positions
            if not ne_target:
                if not (bx + 1 < self.state.width and by - 1 >= 0 and 
                        self.state.map_data[by - 1][bx + 1] != CellType.WALL.value and
                        (bx + 1, by - 1) not in self.state.box_positions):
                    return True
        
        if (is_wall_south and is_wall_west):
            sw_target = (bx - 1, by + 1) in self.state.target_positions
            if not sw_target:
                if not (bx - 1 >= 0 and by + 1 < self.state.height and 
                        self.state.map_data[by + 1][bx - 1] != CellType.WALL.value and
                        (bx - 1, by + 1) not in self.state.box_positions):
                    return True
        
        if (is_wall_south and is_wall_east):
            se_target = (bx + 1, by + 1) in self.state.target_positions
            if not se_target:
                if not (bx + 1 < self.state.width and by + 1 < self.state.height and 
                        self.state.map_data[by + 1][bx + 1] != CellType.WALL.value and
                        (bx + 1, by + 1) not in self.state.box_positions):
                    return True
        
        can_move_north = self._can_push_box_to(bx, by, 0, -1)
        can_move_south = self._can_push_box_to(bx, by, 0, 1)
        can_move_west = self._can_push_box_to(bx, by, -1, 0)
        can_move_east = self._can_push_box_to(bx, by, 1, 0)
        
        if not any([can_move_north, can_move_south, can_move_west, can_move_east]):
            return True
        
        return False

    def _can_push_box_to(self, bx: int, by: int, dx: int, dy: int) -> bool:
        new_bx = bx + dx
        new_by = by + dy
        
        if not (0 <= new_bx < self.state.width and 0 <= new_by < self.state.height):
            return False
        
        if self.state.map_data[new_by][new_bx] == CellType.WALL.value:
            return False
        
        if (new_bx, new_by) in self.state.box_positions:
            return False
        
        player_need_x = bx - dx
        player_need_y = by - dy
        
        if not (0 <= player_need_x < self.state.width and 0 <= player_need_y < self.state.height):
            return False
        
        if self.state.map_data[player_need_y][player_need_x] == CellType.WALL.value:
            return False
        
        if (player_need_x, player_need_y) in self.state.box_positions:
            return False
        
        return True
