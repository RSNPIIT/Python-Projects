"""L1 Unit Tests: Kapman Maze & Bubble Blast Grid mechanics."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l1, pytest.mark.project_arcade]


def test_kapman_maze_pellets_and_passability(project_loader) -> None:
    with project_loader("kapman_game"):
        from core.maze import Maze

        maze = Maze()
        assert maze.is_cleared() is False
        assert maze.is_wall(0, 0) is True
        assert maze.is_passable(0, 0) is False


def test_bubble_blast_grid_geometry_and_neighbors(project_loader) -> None:
    with project_loader("bubble_blast_shooter"):
        from core.grid import BubbleGrid

        grid = BubbleGrid()
        assert grid.is_in_bounds(0, 0) is True
        assert grid.is_in_bounds(-1, 0) is False
        cx, cy = grid.get_slot_center(0, 0)
        assert isinstance(cx, (int, float)) and isinstance(cy, (int, float))
        neighbors = grid.get_neighbors(1, 1)
        assert len(neighbors) >= 4
