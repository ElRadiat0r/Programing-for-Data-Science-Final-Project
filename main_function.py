from task1_functions.function1 import *
from task1_functions.function2 import *
from task1_functions.function3 import *
from task2_functions.function1 import *
from task2_functions.function2 import *
from task2_functions.function3 import *
from task3_functions.function1 import *
from task3_functions.function2 import *
from task3_functions.function3 import *

# add_features() uses display(), which only exists inside Jupyter:
# make it available too when this file is run as a script (python main_function.py)
import builtins
from IPython.display import display
builtins.display = display

# Project constants (shown in the dashboard)
MEMBERS = ["Clément ROGISSART", "Paul CALONNE", "Titouan DUCOURAU", "Fabiola MEFFO FAHA"]
DATASET_NAME = "Régularité mensuelle TGV par liaisons (AQST) - SNCF open data"
DATASET_URL = "https://ressources.data.sncf.com/explore/dataset/regularite-mensuelle-tgv-aqst/"
DATASET_FILE = "regularite-mensuelle-tgv-aqst.csv"
STATIONS_FILE = "gares-de-voyageurs.csv"           # second dataset (spatial query)
FOOTFALL_FILE = "frequentation-gares.csv"          # bonus dataset (passengers per station)
DASHBOARD_FILE = "Rogissart_dashboard.html"

# Function: run the whole KDD process (load, clean, transform, 4 queries) and launch the dashboard
# Input: run_server (bool) -> True to start the Dash server, False to only export the HTML file
# Output: app (Dash) -> the dashboard application

def main(run_server=True):
    # Step 1 - Selection: get the data (Task 1)
    download_data(DATASET_FILE, "regularite-mensuelle-tgv-aqst")
    df = load_data(DATASET_FILE)
    explore_data(df, name="TGV punctuality (raw data)")

    # Step 2 - Cleaning and transformation (Task 1)
    df = clean_data(df)
    df = add_features(df)

    # Step 3 - The four queries (Task 2)
    # Query 1 - Aggregation (Paul)
    route_table = aggregate_by_route(df, top_n=10, min_months=24)
    year_table = aggregate_causes_by_year(df)
    fig_routes = plot_aggregation(route_table)
    fig_causes = plot_causes_by_year(year_table)

    # Query 2 - Frequent patterns with Apriori (Paul)
    transactions = build_transactions(df)
    itemsets, rules = mine_frequent_patterns(transactions, min_support=0.05, min_lift=1.1)
    target_rules = rules_for_target(rules, target="Delay=High", top_n=10)
    fig_rules = plot_rules(target_rules)

    # Query 3 - Forecast with Prophet (Titouan)
    series = build_monthly_series(df)
    forecast, metrics = forecast_late_rate(series, test_months=12, horizon=12)
    print("Forecast errors on the test months:", metrics)
    fig_forecast = plot_forecast(series, forecast)

    # Query 4 - Spatial clustering + second dataset (Fabiola)
    stations = load_stations(STATIONS_FILE)
    footfall = load_footfall(FOOTFALL_FILE)
    station_table = build_station_table(df, stations, footfall)
    k = choose_k(station_table, k_max=10)
    station_table = spatial_clustering(station_table, k)
    fig_map = plot_clusters_map(station_table)

    # Each entry = one dashboard tab: (figure, sentence that explains how to read it)
    figures = {
        "1. Least punctual routes": (fig_routes, "Which TGV routes are the least punctual over 2018-2026?"),
        "1. Causes per year": (fig_causes, "Which causes dominate the delays, year by year?"),
        "2. Frequent patterns": (fig_rules, "Which conditions (season, trip length, main cause, service) often go together with a high delay rate?"),
        "3. Forecast": (fig_forecast, "What share of TGV trains will be late over the next 12 months?"),
        "4. Spatial clustering": (fig_map, "Do stations form geographic groups with different punctuality?"),
    }

    # Step 4 - Dashboard (Task 3): HTML file as evidence, then the live Dash app
    kpis = compute_kpis(df)
    export_dashboard_html(figures, MEMBERS, DATASET_NAME, DATASET_URL, kpis, DASHBOARD_FILE)
    app = build_dashboard(figures, MEMBERS, DATASET_NAME, DATASET_URL, kpis)
    if run_server:
        app.run(jupyter_mode="external", debug=False)       # open the link printed below in a browser
    return app


if __name__ == "__main__":
    main()
