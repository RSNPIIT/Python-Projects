"""L3 Property-Based Tests: Minesweeper Board & Chess Move Invariants."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

pytestmark = [pytest.mark.l3]


@pytest.mark.project_minesweeper
@settings(max_examples=25, deadline=None)
@given(
    rows=st.integers(min_value=6, max_value=16),
    cols=st.integers(min_value=6, max_value=16),
    mine_ratio=st.floats(min_value=0.08, max_value=0.22),
)
def test_minesweeper_safe_opening_and_mine_conservation(
    project_loader, rows: int, cols: int, mine_ratio: float
) -> None:
    mines = max(1, min(rows * cols - 10, int(rows * cols * mine_ratio)))
    with project_loader("minesweeper_game"):
        from src.core.board import Board

        board = Board(rows=rows, cols=cols, mines=mines, safe_opening=True)
        hit_mine, _ = board.reveal_cell(rows // 2, cols // 2)
        assert hit_mine is False
        assert board.target_revealed_count == rows * cols - mines
        assert board.remaining_mines == mines
        assert 1 <= board.revealed_count <= board.target_revealed_count


@pytest.mark.project_chess
def test_modern_chess_random_playout_preserves_both_kings(project_loader) -> None:
    import random

    rng = random.Random(99)
    with project_loader("modern_chess_game"):
        from core.board import Board

        board = Board()
        turn = "white"
        for _ in range(16):
            moves = board.generate_legal_moves(turn)
            if not moves:
                break
            move = rng.choice(moves)
            board.make_move(move)
            assert board.find_king("white") is not None
            assert board.find_king("black") is not None
            turn = "black" if turn == "white" else "white"
