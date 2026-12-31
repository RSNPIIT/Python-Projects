"""L1 Unit Tests: 2048 Game Board core logic."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_2048]


def test_2048_initial_board_has_two_tiles(project_loader) -> None:
    with project_loader("2048_game"):
        from core.board import Board

        board = Board()
        board.reset()
        non_empty = [cell for row in board.grid for cell in row if cell > 0]
        assert len(non_empty) == 2
        assert board.score == 0
        assert board.can_move() is True


def test_2048_merge_and_score_calculation(project_loader) -> None:
    with project_loader("2048_game"):
        from core.board import Board
        from core.constants import DIR_LEFT
        from core.tile import AnimatedTile

        board = Board()
        board.grid = [[0] * 4 for _ in range(4)]
        board.tiles = [[None] * 4 for _ in range(4)]
        board.grid[0][0], board.tiles[0][0] = 4, AnimatedTile(0, 0, 4)
        board.grid[0][1], board.tiles[0][1] = 4, AnimatedTile(0, 1, 4)
        board.grid[0][2], board.tiles[0][2] = 8, AnimatedTile(0, 2, 8)
        board.score = 0

        res = board.move(DIR_LEFT)
        assert res.moved is True
        assert res.score_earned == 8
        assert board.score == 8
        assert board.grid[0][0] == 8
        assert board.grid[0][1] == 8


def test_2048_undo_restores_exact_grid_and_score(project_loader) -> None:
    with project_loader("2048_game"):
        from core.board import Board
        from core.constants import DIR_LEFT
        from core.tile import AnimatedTile

        board = Board()
        board.grid = [[0] * 4 for _ in range(4)]
        board.tiles = [[None] * 4 for _ in range(4)]
        board.grid[0][0], board.tiles[0][0] = 2, AnimatedTile(0, 0, 2)
        board.grid[0][1], board.tiles[0][1] = 2, AnimatedTile(0, 1, 2)
        board.score = 10

        board.move(DIR_LEFT)
        assert board.score == 14
        assert board.can_undo() is True

        restored = board.undo()
        assert restored is True
        assert board.score == 10
        assert board.grid[0][0] == 2
        assert board.grid[0][1] == 2
