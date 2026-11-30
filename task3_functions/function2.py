from dash import Dash, html, dcc

# Shared look of the dashboard (also reused by export_dashboard_html in function3.py)
SNCF_RED = "#a1006b"
CARD_STYLE = {"background": "white", "borderRadius": "8px", "padding": "12px 16px",
              "boxShadow": "0 1px 3px rgba(0,0,0,0.12)", "flex": "1", "minWidth": "140px"}

# Function: build the Dash dashboard that gathers the results of the four queries
# Input: figures (dict) -> {tab name (str): (plotly Figure, description (str))}, one entry per query,
#        members (list of str) -> names of the team members (the first one is the team leader),
#        dataset_name (str) -> name of the dataset, dataset_url (str) -> link to the dataset,
#        kpis (dict or None) -> {label: value} headline numbers from compute_kpis()
# Output: app (Dash) -> the dashboard application, started later with app.run()

def build_dashboard(figures, members, dataset_name, dataset_url="", kpis=None):
    app = Dash(__name__, title="SNCF TGV punctuality dashboard")

    # 1. Header: title, dataset name and team members (required by the project instructions)
    team = [html.B(members[0] + " (team leader)")] + [html.Span(", " + m) for m in members[1:]]
    header = html.Div([
        html.H1("SNCF TGV punctuality - KDD dashboard", style={"margin": "0", "color": SNCF_RED}),
        html.P(["Dataset: ", html.A(dataset_name, href=dataset_url, target="_blank")], style={"margin": "6px 0"}),
        html.P(["Team: "] + team, style={"margin": "0"}),
    ], style={"marginBottom": "16px"})

    # 2. Row of KPI cards (one card per headline number)
    kpi_row = html.Div([
        html.Div([html.Div(label, style={"fontSize": "13px", "color": "#666"}),
                  html.Div(value, style={"fontSize": "24px", "fontWeight": "bold"})], style=CARD_STYLE)
        for label, value in (kpis or {}).items()
    ], style={"display": "flex", "gap": "12px", "flexWrap": "wrap", "marginBottom": "16px"})

    # 3. One tab per query: the figure and a short text explaining how to read it
    tabs = dcc.Tabs([
        dcc.Tab(label=name, children=[
            html.P(description, style={"maxWidth": "1000px", "margin": "14px 4px"}),
            dcc.Graph(figure=fig),
        ])
        for name, (fig, description) in figures.items()
    ])

    app.layout = html.Div([header, kpi_row, tabs],
                          style={"fontFamily": "Arial, sans-serif", "padding": "20px", "background": "#f5f5f7"})
    return app
