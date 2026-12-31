"""L4 Performance SLA Gate: Hard Latency & Throughput Budgets across Workspace Engines."""

from __future__ import annotations

import random

import pytest

pytestmark = [pytest.mark.l4]


@pytest.mark.project_subway
@pytest.mark.native_cpp
def test_sla_subway_cpp_1000_ticks(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["subway_cpp_1000_ticks_max_ms"])
    with project_loader("subway_surfers"):
        from cpp_core.bridge import NativeSurferCore

        core = NativeSurferCore()
        try:
            core.start_run()
            with sla_timer.measure("subway_cpp_1000_ticks", max_ms=budget):
                for _ in range(1000):
                    core.step(1.0 / 60.0)
                    if core.tel.state == 3:
                        core.start_run()
        finally:
            core.close()


@pytest.mark.project_chudnovsky
def test_sla_chudnovsky_1000_digits(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["chudnovsky_1000_digits_max_ms"])
    with project_loader("chudnovsky_calc_gui"):
        from src.core.chudnovsky import ChudnovskyCalculator

        with sla_timer.measure("chudnovsky_1000_digits", max_ms=budget):
            pi_str, _, _ = ChudnovskyCalculator.calculate_fast(1000)
        assert len(pi_str) >= 1000


@pytest.mark.project_2048
def test_sla_2048_1000_moves(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["game_2048_1000_moves_max_ms"])
    rng = random.Random(7)
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    with project_loader("2048_game"):
        from core.board import Board

        board = Board()
        board.reset()
        with sla_timer.measure("game_2048_1000_moves", max_ms=budget):
            for _ in range(1000):
                if not board.can_move():
                    board.reset()
                board.move(rng.choice(dirs))


@pytest.mark.project_chess
def test_sla_chess_depth2_search(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["chess_depth2_search_max_ms"])
    with project_loader("chess_engine"):
        from board import Board
        from search import Search

        board = Board()
        search = Search()
        with sla_timer.measure("chess_depth2_search", max_ms=budget):
            res = search.minmax(board, 1, depth=2, alpha=-10**9, beta=10**9)
        assert res[1] is not None


@pytest.mark.project_minesweeper
def test_sla_minesweeper_100_boards(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["minesweeper_100_boards_max_ms"])
    with project_loader("minesweeper_game"):
        from src.core.board import Board

        with sla_timer.measure("minesweeper_100_boards", max_ms=budget):
            for _ in range(100):
                b = Board(rows=16, cols=16, mines=40, safe_opening=True)
                b.reveal_cell(8, 8)


@pytest.mark.project_causal
def test_sla_causal_dgp_5000_rows(project_loader, quality_gates, sla_timer) -> None:
    budget = float(quality_gates["sla_budgets_ms"]["causal_dgp_5000_rows_max_ms"])
    with project_loader("ab_causal_lab"):
        from causal_lab.config import DGPConfig
        from causal_lab.simulation.generator import HierarchicalDGP

        cfg = DGPConfig(n_clusters=100, avg_cluster_size=50, true_tau=1.2, seed=42)
        with sla_timer.measure("causal_dgp_5000_rows", max_ms=budget):
            df = HierarchicalDGP(cfg).generate()
        assert len(df) >= 4000
