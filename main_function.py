from task1_functions.function1 import *
from task1_functions.function2 import *
from task1_functions.function3 import *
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
DASHBOARD_FILE = "Rogissart_dashboard.html"

# Function: run the whole KDD process (load, clean, transform, 4 queries) and launch the dashboard
# Input: run_server (bool) -> True to start the Dash server, False to only export the HTML file
# Output: app (Dash) -> the dashboard application

def main(run_server=True):
    # Step 1 - Selection: get the data (Task 1)
    download_data(DATASET_FILE, "regularite-mensuelle-tgv-aqst")
    df = load_data(DATASET_FILE)

    # Step 2 - Cleaning and transformation (Task 1)
    df = clean_data(df)
    df = add_features(df)

    # Step 3 - The four queries (Task 2). Each line gives (figure, text read in the dashboard).
    # TODO final assembly: replace each make_placeholder_figure(...) by the real plot function of the query.
    figures = {
        "1. Aggregation": (make_placeholder_figure("Least punctual TGV routes", "Waiting for Paul's query"),
                           "Which TGV routes are the least punctual, and which causes dominate each year?"),
        "2. Frequent patterns": (make_placeholder_figure("Association rules (Apriori)", "Waiting for Paul's query"),
                                 "Which conditions (season, trip length, main cause, service) often go together with a high delay rate?"),
        "3. Forecast": (make_placeholder_figure("Forecast of the late rate (Prophet)", "Waiting for Titouan's query"),
                        "What share of TGV trains will be late over the next 12 months?"),
        "4. Spatial clustering": (make_placeholder_figure("Clusters of stations", "Waiting for Fabiola's query"),
                                  "Do stations form geographic groups with different punctuality?"),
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
