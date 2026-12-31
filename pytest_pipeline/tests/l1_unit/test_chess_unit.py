"""L1 Unit Tests: Chess Engine & Modern Chess Game core logic."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_chess]


def test_chess_engine_opening_has_20_legal_moves(project_loader) -> None:
    with project_loader("chess_engine"):
        from board import Board
        from evaluate import Evaluate

        board = Board()
        white_moves = board.get_all_legal_moves(1)
        black_moves = board.get_all_legal_moves(-1)
        assert len(white_moves) == 20
        assert len(black_moves) == 20
        assert Evaluate().evaluate(board) == 0


def test_modern_chess_initial_position_and_legal_moves(project_loader) -> None:
    with project_loader("modern_chess_game"):
        from core.board import Board
        from core.constants import Color

        board = Board()
        white_moves = board.generate_legal_moves(Color.WHITE)
        black_moves = board.generate_legal_moves(Color.BLACK)
        assert len(white_moves) == 20
        assert len(black_moves) == 20
        assert board.is_in_check(Color.WHITE) is False
        assert board.is_in_check(Color.BLACK) is False
        assert board.find_king(Color.WHITE) is not None
        assert board.find_king(Color.BLACK) is not None


def test_modern_chess_clone_is_independent(project_loader) -> None:
    with project_loader("modern_chess_game"):
        from core.board import Board

        board = Board()
        clone = board.clone()
        clone.set_piece(6, 4, None)
        assert board.get_piece(6, 4) is not None
        assert clone.get_piece(6, 4) is None
