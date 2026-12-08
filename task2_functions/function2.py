# =============================================================================
# Task 2 - Query 3: temporal query, forecast of the late rate with Prophet (lab 7)        Owner: Titouan DUCOURAU
# =============================================================================
# Method: monthly national late_rate (weighted by traffic), train on all months except the last test_months,
# test on them (MAE, RMSE, MAPE), then refit on everything and forecast horizon months.
import logging
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from prophet import Prophet

# COVID-19: from March to June 2020 almost no TGV ran (lockdown), so the late rate of these months is computed on very
# few trains and jumps around (31.6 % in April 2020, under 10 % in May and June). It is not a normal behaviour:
# we keep these 4 months in the chart but remove them from the training data, so Prophet does not learn them.
COVID_MONTHS = pd.date_range("2020-03-01", "2020-06-01", freq="MS")


# Function: build the monthly national series of the late rate, in the format Prophet expects
# Input: df (DataFrame) -> data after add_features()
# Output: series (DataFrame) -> columns ds (first day of the month) and y (late_rate in %, weighted by traffic)

def build_monthly_series(df):
    monthly = df.assign(ran=df["nb_train_prevu"] - df["nb_annulation"])               # trains that really ran
    monthly = monthly.groupby("date")[["nb_train_retard_arrivee", "ran"]].sum()       # national totals per month
    series = pd.DataFrame({"ds": monthly.index,
                           "y": 100 * monthly["nb_train_retard_arrivee"] / monthly["ran"]})  # weighted late rate (%)
    return series.sort_values("ds").reset_index(drop=True)


# Function: evaluate Prophet on the last months, then forecast the next months
# Input: series (DataFrame) -> output of build_monthly_series(), test_months (int) -> months kept for the test,
#        horizon (int) -> number of future months to forecast
# Output: forecast (DataFrame) -> Prophet output (ds, yhat, yhat_lower, yhat_upper) plus a column part
#         ("fit" = past months, "test" = predictions of the test months, "future" = next months),
#         metrics (dict) -> {"MAE": ..., "RMSE": ..., "MAPE": ...} computed on the test months

def forecast_late_rate(series, test_months=12, horizon=12):
    logging.getLogger("cmdstanpy").setLevel(logging.WARNING)       # hide the Stan messages printed at each fit
    clean = series[~series["ds"].isin(COVID_MONTHS)]                  # remove the lockdown months (see above)
    train, test = clean.iloc[:-test_months], clean.iloc[-test_months:]

    # 1. Evaluation: fit on the train months, predict the test months
    model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    model.fit(train)
    pred_test = model.predict(test[["ds"]])
    error = test["y"].values - pred_test["yhat"].values
    metrics = {"MAE": round(float(np.mean(np.abs(error))), 2),                     # mean error in percentage points
               "RMSE": round(float(np.sqrt(np.mean(error ** 2))), 2),              # gives more weight to big errors
               "MAPE": round(float(100 * np.mean(np.abs(error / test["y"].values))), 2)}  # mean relative error in %

    # 2. Forecast: refit on every month, then predict the next horizon months
    model = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    model.fit(clean)
    future = model.make_future_dataframe(periods=horizon, freq="MS")               # one row per month ("MS" = month start)
    pred_all = model.predict(future)
    last_month = clean["ds"].max()

    cols = ["ds", "yhat", "yhat_lower", "yhat_upper"]
    forecast = pd.concat([pred_all.loc[pred_all["ds"] < test["ds"].min(), cols].assign(part="fit"),
                          pred_test[cols].assign(part="test"),
                          pred_all.loc[pred_all["ds"] > last_month, cols].assign(part="future")],
                         ignore_index=True)
    return forecast, metrics


# Function: line chart of the real late rate, the forecast and its uncertainty interval
# Input: series (DataFrame) -> output of build_monthly_series(), forecast (DataFrame) -> output of forecast_late_rate()
# Output: fig (plotly Figure) -> real values, forecast line, shaded interval and the train/test split

def plot_forecast(series, forecast):
    fit = forecast[forecast["part"] == "fit"]
    test = forecast[forecast["part"] == "test"]
    future = forecast[forecast["part"] == "future"]

    fig = go.Figure()
    # shaded uncertainty interval of the future months (upper line, then lower line filled up to it)
    fig.add_trace(go.Scatter(x=future["ds"], y=future["yhat_upper"], mode="lines", line=dict(width=0),
                             showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=future["ds"], y=future["yhat_lower"], mode="lines", line=dict(width=0),
                             fill="tonexty", fillcolor="rgba(239,85,59,0.2)", name="80 % interval"))
    fig.add_trace(go.Scatter(x=series["ds"], y=series["y"], mode="lines+markers", name="Real late rate",
                             line=dict(color="#636efa"), marker=dict(size=4)))
    fig.add_trace(go.Scatter(x=fit["ds"], y=fit["yhat"], mode="lines", name="Prophet fit",
                             line=dict(color="#888", dash="dot")))
    fig.add_trace(go.Scatter(x=test["ds"], y=test["yhat"], mode="lines+markers", name="Prediction of the test months",
                             line=dict(color="#00cc96"), marker=dict(size=5)))
    fig.add_trace(go.Scatter(x=future["ds"], y=future["yhat"], mode="lines+markers", name="Forecast",
                             line=dict(color="#EF553B"), marker=dict(size=5)))
    split = test["ds"].min()                                           # first test month = train/test split
    fig.add_shape(type="line", x0=split, x1=split, y0=0, y1=1, yref="paper", line=dict(color="#444", dash="dash"))
    fig.add_annotation(x=split, y=1, yref="paper", text="train | test", showarrow=False, yanchor="bottom")
    fig.update_traces(hovertemplate="%{x|%b %Y}: %{y:.1f} %")
    fig.update_layout(title="Monthly share of late TGV trains at arrival: real values and Prophet forecast",
                      xaxis_title="Month", yaxis_title="Late trains (%)", template="plotly_white", height=450,
                      hovermode="x unified")
    return fig
