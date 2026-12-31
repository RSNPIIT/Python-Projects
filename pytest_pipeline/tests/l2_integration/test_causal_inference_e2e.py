"""L2 Integration Tests: AB Causal Lab DGP -> Estimators Statistical Consistency."""

from __future__ import annotations

import pytest

pytestmark = [pytest.mark.l2, pytest.mark.project_causal]


def test_causal_pipeline_ate_recovery_and_cluster_se_inflation(project_loader) -> None:
    with project_loader("ab_causal_lab"):
        from causal_lab.config import DGPConfig, RandomizationScheme
        from causal_lab.estimators.cluster_robust_ols import ClusterRobustOLSEstimator
        from causal_lab.estimators.naive_ols import NaiveOLSEstimator
        from causal_lab.simulation.generator import HierarchicalDGP

        true_tau = 2.5
        cfg = DGPConfig(
            n_clusters=60,
            avg_cluster_size=40,
            icc=0.25,
            true_tau=true_tau,
            randomization=RandomizationScheme.CLUSTER,
            seed=2026,
        )
        df = HierarchicalDGP(cfg).generate()

        naive = NaiveOLSEstimator().fit(df)
        cr = ClusterRobustOLSEstimator().fit(df)

        # Point estimates should match OLS and recover true_tau within reasonable sampling tolerance
        assert naive.treatment_effect.estimate == pytest.approx(cr.treatment_effect.estimate, rel=1e-4)
        assert abs(cr.treatment_effect.estimate - true_tau) < 0.8

        # Under positive ICC in cluster-randomized data, Cluster-Robust SE must exceed Naive SE
        assert cr.treatment_effect.std_error > naive.treatment_effect.std_error
