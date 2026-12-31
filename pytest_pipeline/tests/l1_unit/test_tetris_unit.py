"""L1 Unit Tests: Reimagined Tetris Board & Tetromino engine."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_tetris]


def test_tetris_board_bounds_and_valid_spawn(project_loader) -> None:
    with project_loader("reimagined_tetris"):
        from src.engine.board import Board
        from src.engine.tetromino import Tetromino

        board = Board()
        assert board.cols == 10
        assert board.visible_rows == 20
        assert board.is_perfect_clear() is True

        for kind in ("I", "O", "T", "S", "Z", "J", "L"):
            piece = Tetromino(kind)
            assert board.is_valid_position(piece) is True
            ghost_y = board.get_ghost_y(piece)
            assert ghost_y >= piece.y


def test_tetris_line_completion_and_removal(project_loader) -> None:
    with project_loader("reimagined_tetris"):
        from src.engine.board import Board

        board = Board()
        bottom = board.total_rows - 1
        for x in range(board.cols):
            board.grid[bottom][x] = "I"

        completed = board.find_completed_lines()
        assert bottom in completed

        board.remove_lines(completed)
        assert board.find_completed_lines() == []
        assert board.is_perfect_clear() is True
