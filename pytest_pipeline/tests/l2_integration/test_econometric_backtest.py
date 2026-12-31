"""L2 Integration Tests: Econometric Preprocessor -> Rolling-Origin Backtester."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

pytestmark = [pytest.mark.l2, pytest.mark.project_econometrics]


from types import SimpleNamespace


class _DriftStubForecaster:
    """Deterministic stub forecaster implementing the forecaster contract without requiring R."""

    def fit_univariate(self, series: np.ndarray, model_type: str, horizon: int, frequency: int = 1):
        vals = np.asarray(series, dtype=float)
        drift = (vals[-1] - vals[0]) / max(1, len(vals) - 1)
        preds = [float(vals[-1] + drift * (h + 1)) for h in range(horizon)]
        return SimpleNamespace(
            point_forecast=preds,
            lower_95=[p - 2.0 for p in preds],
            upper_95=[p + 2.0 for p in preds],
        )


def test_preprocessor_to_backtester_pipeline(project_loader) -> None:
    with project_loader("econometric_forecast_engine"):
        from app.evaluation.backtester import RollingOriginBacktester
        from app.ingestion.preprocessor import TimeSeriesPreprocessor

        idx = pd.date_range("2025-01-01", periods=80, freq="D")
        raw = pd.Series(100.0 + np.arange(80, dtype=float) * 0.5, index=idx)
        raw.iloc[15] = np.nan

        cleaned = TimeSeriesPreprocessor.impute_missing(raw, method="linear")
        assert not cleaned.isna().any()

        bt = RollingOriginBacktester(forecaster=_DriftStubForecaster())
        summary = bt.evaluate(
            series=cleaned,
            model_type="arima",
            initial_train_size=40,
            horizon=5,
            step_size=10,
            frequency=7,
        )
        assert summary.n_folds >= 3
        assert summary.mean_rmse < 1e-3
        assert summary.mean_mae < 1e-3
