"""L1 Unit Tests: Minesweeper Board safe opening, reveal, and flags."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_minesweeper]


def test_minesweeper_safe_first_click_never_hits_mine(project_loader) -> None:
    with project_loader("minesweeper_game"):
        from src.core.board import Board

        board = Board(rows=9, cols=9, mines=10, safe_opening=True)
        hit_mine, newly_revealed = board.reveal_cell(4, 4)
        assert hit_mine is False
        assert len(newly_revealed) >= 1
        assert board.revealed_count >= 1
        assert board.remaining_mines == 10
        assert board.target_revealed_count == 9 * 9 - 10


def test_minesweeper_reset_clears_state(project_loader) -> None:
    with project_loader("minesweeper_game"):
        from src.core.board import Board

        board = Board(rows=8, cols=8, mines=8, safe_opening=True)
        board.reveal_cell(3, 3)
        assert board.revealed_count > 0

        board.reset(rows=8, cols=8, mines=8)
        assert board.revealed_count == 0
        assert board.flags_placed == 0
