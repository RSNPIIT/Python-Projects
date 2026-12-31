"""L2 Integration Tests: Chess Engine Board -> Evaluate -> Alpha-Beta Minmax Pipeline."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l2, pytest.mark.project_chess]


def test_chess_engine_search_returns_valid_move_and_score(project_loader) -> None:
    with project_loader("chess_engine"):
        from board import Board
        from search import Search

        board = Board()
        search = Search()
        result = search.minmax(board, 1, depth=2, alpha=-10**9, beta=10**9)
        assert result is not None
        assert isinstance(result, tuple) and len(result) == 2
        score, best_move = result
        assert isinstance(score, (int, float))
        assert best_move is not None
        legal = board.get_all_legal_moves(1)
        assert best_move in legal
