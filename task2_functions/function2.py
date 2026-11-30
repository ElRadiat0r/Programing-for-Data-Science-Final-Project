# =============================================================================
# Task 2 - Query 3: temporal query, forecast of the late rate with Prophet (lab 7)        Owner: Titouan DUCOURAU
# =============================================================================
# SKELETON written by Clément: keep the function names, inputs and outputs (main() calls them),
# replace each body marked "TODO (Titouan)". Every plot function RETURNS a plotly figure (no fig.show()).
# Expected method: monthly national late_rate (weighted by traffic), train on all months except the
# last test_months, test on them (MAE, RMSE, MAPE), then refit on everything and forecast horizon months.
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from task3_functions.function1 import make_placeholder_figure


# Function: build the monthly national series of the late rate, in the format Prophet expects
# Input: df (DataFrame) -> data after add_features()
# Output: series (DataFrame) -> columns ds (first day of the month) and y (late_rate in %, weighted by traffic)

def build_monthly_series(df):
    series = None                       # TODO (Titouan): groupby("date"), sum late trains / sum trains that ran
    return series


# Function: evaluate Prophet on the last months, then forecast the next months
# Input: series (DataFrame) -> output of build_monthly_series(), test_months (int) -> months kept for the test,
#        horizon (int) -> number of future months to forecast
# Output: forecast (DataFrame) -> Prophet output (ds, yhat, yhat_lower, yhat_upper),
#         metrics (dict) -> {"MAE": ..., "RMSE": ..., "MAPE": ...} computed on the test months

def forecast_late_rate(series, test_months=12, horizon=12):
    forecast, metrics = None, None      # TODO (Titouan): Prophet().fit(train) ... predict ...
    return forecast, metrics


# Function: line chart of the real late rate, the forecast and its uncertainty interval
# Input: series (DataFrame) -> output of build_monthly_series(), forecast (DataFrame) -> output of forecast_late_rate()
# Output: fig (plotly Figure) -> real values, forecast line and shaded interval

def plot_forecast(series, forecast):
    if forecast is None:                # TODO (Titouan): remove this placeholder once the function is written
        return make_placeholder_figure("Forecast of the late rate (Prophet)", "Waiting for Titouan's query")
    fig = go.Figure()                   # TODO (Titouan)
    return fig
