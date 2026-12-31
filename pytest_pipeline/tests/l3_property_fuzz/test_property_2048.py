"""L3 Property-Based Tests: 2048 Board Mathematical & Structural Invariants."""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

pytestmark = [pytest.mark.l3, pytest.mark.project_2048]

DIRECTIONS = st.sampled_from([(-1, 0), (1, 0), (0, -1), (0, 1)])


@settings(max_examples=25, deadline=None)
@given(moves=st.lists(DIRECTIONS, min_size=5, max_size=40))
def test_2048_invariants_under_arbitrary_move_sequences(project_loader, moves: list[str]) -> None:
    with project_loader("2048_game"):
        from core.board import Board

        board = Board()
        board.reset()
        prev_score = board.score

        for d in moves:
            if not board.can_move():
                break
            res = board.move(d)
            # Invariant 1: Score is monotonically non-decreasing
            assert board.score >= prev_score
            assert board.score - prev_score == res.score_earned
            prev_score = board.score

            # Invariant 2: Grid conservation (occupied + empty == 16)
            occupied = [c for row in board.grid for c in row if c > 0]
            empty = board.get_empty_cells()
            assert len(occupied) + len(empty) == 16

            # Invariant 3: Every tile value is a power of 2 >= 2
            for v in occupied:
                assert v >= 2 and (v & (v - 1)) == 0
