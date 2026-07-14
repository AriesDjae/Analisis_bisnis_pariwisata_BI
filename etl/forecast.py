# -*- coding: utf-8 -*-
"""
Fungsi prediksi Holt-Winters (Exponential Smoothing) yang dipakai bersama oleh
mode 'full' (pipeline) dan 'daily' (simulasi harian). Dipisah agar recompute
forecast saat data bertambah memakai logika yang sama persis.
"""
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings
warnings.filterwarnings("ignore")


def forecast_harian(series, horizon=7, backtest=14):
    """series: pd.Series indeks tanggal harian. Return (forecast, MAPE backtest%)."""
    s = series.astype(float)
    mape = float("nan")
    if len(s) > backtest + 14:
        train, test = s.iloc[:-backtest], s.iloc[-backtest:]
        hw = ExponentialSmoothing(train, trend="add", seasonal="add",
                                  seasonal_periods=7,
                                  initialization_method="estimated").fit()
        pred = hw.forecast(backtest)
        mape = float(np.mean(np.abs((test.values - pred.values) / test.values)) * 100)
    hw_full = ExponentialSmoothing(s, trend="add", seasonal="add",
                                   seasonal_periods=7,
                                   initialization_method="estimated").fit()
    fc = hw_full.forecast(horizon)
    return fc, mape


def forecast_pendapatan(series, horizon=3, backtest=3):
    """series: pd.Series indeks bulanan. Return (forecast, MAPE backtest%)."""
    s = series.astype(float)
    mape = float("nan")
    if len(s) > backtest + 12:
        rtr, rte = s.iloc[:-backtest], s.iloc[-backtest:]
        hw = ExponentialSmoothing(rtr, trend="add", damped_trend=True, seasonal="mul",
                                  seasonal_periods=12,
                                  initialization_method="estimated").fit()
        pr = hw.forecast(backtest)
        mape = float(np.mean(np.abs((rte.values - pr.values) / rte.values)) * 100)
    hw_full = ExponentialSmoothing(s, trend="add", damped_trend=True, seasonal="mul",
                                   seasonal_periods=12,
                                   initialization_method="estimated").fit()
    fc = hw_full.forecast(horizon)
    return fc, mape
