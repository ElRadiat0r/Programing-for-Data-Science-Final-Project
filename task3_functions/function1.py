import pandas as pd
import plotly.graph_objects as go

# Function: compute the headline numbers (KPIs) shown at the top of the dashboard
# Input: df (DataFrame) -> TGV data after clean_data() and add_features()
# Output: kpis (dict) -> {label (str): formatted value (str)}

def compute_kpis(df):
    trains_ran = (df["nb_train_prevu"] - df["nb_annulation"]).sum()           # trains that actually ran
    late_rate = 100 * df["nb_train_retard_arrivee"].sum() / trains_ran        # weighted by traffic, not a mean of rates
    cancel_rate = 100 * df["nb_annulation"].sum() / df["nb_train_prevu"].sum()
    late15_rate = 100 * df["nb_train_retard_sup_15"].fillna(0).sum() / trains_ran
    kpis = {
        "Period": f"{df['date'].min():%b %Y} - {df['date'].max():%b %Y}",
        "Routes": f"{df['route'].nunique()}",
        "Trains that ran": f"{trains_ran / 1e6:.2f} M",
        "Late at arrival (>5 min)": f"{late_rate:.1f} %",
        "Late > 15 min": f"{late15_rate:.1f} %",
        "Cancelled": f"{cancel_rate:.1f} %",
    }
    return kpis


# Function: create an empty figure with a message, used for a query whose result is not ready yet
# Input: title (str) -> title of the figure, message (str) -> text written in the middle of the figure
# Output: fig (plotly Figure) -> the placeholder figure

def make_placeholder_figure(title, message="Result not available yet"):
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color="#888"))
    fig.update_layout(title=title, xaxis=dict(visible=False), yaxis=dict(visible=False),
                      template="plotly_white", height=450)
    return fig
