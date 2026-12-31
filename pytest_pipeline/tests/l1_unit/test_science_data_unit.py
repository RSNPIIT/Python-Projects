"""L1 Unit Tests: AB Causal Lab DGP/Estimators & Econometric Preprocessor."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

pytestmark = [pytest.mark.l1]


@pytest.mark.project_causal
def test_causal_dgp_reproducibility_and_schema(project_loader) -> None:
    with project_loader("ab_causal_lab"):
        from causal_lab.config import DGPConfig
        from causal_lab.simulation.generator import HierarchicalDGP

        cfg = DGPConfig(n_clusters=16, avg_cluster_size=25, true_tau=2.0, seed=123)
        df1 = HierarchicalDGP(cfg).generate()
        df2 = HierarchicalDGP(cfg).generate()
        pd.testing.assert_frame_equal(df1, df2)
        for col in ("unit_id", "cluster_id", "treatment", "pre_covariate", "outcome"):
            assert col in df1.columns
        assert set(df1["treatment"].unique()).issubset({0, 1})


@pytest.mark.project_econometrics
def test_econometric_preprocessor_log_returns_and_outliers(project_loader) -> None:
    with project_loader("econometric_forecast_engine"):
        from app.ingestion.preprocessor import TimeSeriesPreprocessor

        idx = pd.date_range("2025-01-01", periods=60, freq="D")
        prices = pd.Series(100.0 * np.exp(np.linspace(0.0, 0.3, 60)), index=idx)
        log_ret = TimeSeriesPreprocessor.compute_log_returns(prices)
        assert len(log_ret) == 59
        assert np.isfinite(log_ret).all()
        assert float(log_ret.mean()) > 0.0

        rng = np.random.default_rng(42)
        vals = 10.0 + rng.normal(0.0, 0.2, size=60)
        vals[30] = 500.0
        noisy = pd.Series(vals, index=idx)
        outliers = TimeSeriesPreprocessor.detect_outliers_mad(noisy, threshold=3.5)
        assert bool(outliers.iloc[30]) is True
