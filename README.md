# SNCF TGV punctuality - KDD analysis (Programming for Data Science, ESILV A4)

Analysis of the monthly punctuality of every TGV route in France (January 2018 - September 2026) with the KDD process:
exploration and cleaning, aggregation, frequent pattern mining (Apriori), forecasting (Prophet) and spatial clustering
(K-means / OPTICS), summarised in a Dash dashboard.

**Team:** Clément ROGISSART (team leader), Paul CALONNE, Titouan DUCOURAU, Fabiola MEFFO FAHA

## Dataset
- Main dataset: [Régularité mensuelle TGV par liaisons (AQST)](https://ressources.data.sncf.com/explore/dataset/regularite-mensuelle-tgv-aqst/) - SNCF open data.
  12,907 rows x 26 columns, one row = one route (station A -> station B) for one month. See [Dataset_description.md](Dataset_description.md).
- Second dataset (spatial query and bonus): [Gares de voyageurs](https://ressources.data.sncf.com/explore/dataset/gares-de-voyageurs/) (GPS of the stations)
  and [Fréquentation en gares](https://ressources.data.sncf.com/explore/dataset/frequentation-gares/) (passengers per station).

## Repository structure
| Path | Content | Owner |
|---|---|---|
| `Rogissart_notebook.ipynb` | **Final notebook**: every function in its own cell, a single `main()` call in the last cell | Clément |
| `task1_functions/` | Task 1 - download, load, clean the data and add the indicators | Titouan |
| `task2_functions/function1.py` | Task 2 - queries 1 and 2: aggregation (`groupby`) and frequent patterns (Apriori) | Paul |
| `task2_functions/function2.py` | Task 2 - query 3: forecast of the late rate (Prophet) | Titouan |
| `task2_functions/function3.py` | Task 2 - query 4: spatial clustering of the stations (K-means, OPTICS) + second dataset | Fabiola |
| `task3_functions/` | Task 3 - dashboard: KPIs, Dash app (`build_dashboard`) and HTML export (`export_dashboard_html`) | Clément |
| `main_function.py` | `main()`: calls every function in the KDD order and launches the dashboard | Clément |
| `Rogissart_dashboard.html` | Static copy of the dashboard (evidence that it works), opens in any browser | generated |
| `Main.ipynb` | Working notebook of the exploration (task 1) | Titouan |
| `regularite-mensuelle-tgv-aqst.csv` | The data | |

Every function starts with `# Function`, `# Input` and `# Output` comments and returns its result
(plot functions return a plotly figure, reused as it is in the dashboard).

## How to run
```bash
pip install -r requirements.txt
```
Then either open `Rogissart_notebook.ipynb` and click **Run All**, or run the same code as a script:
```bash
python main_function.py
```
`main()` loads and cleans the data, runs the four queries, writes `Rogissart_dashboard.html`
and starts the Dash server: open the address printed under the last cell (default http://127.0.0.1:8050).

## The four queries
| Query | Question | Technique |
|---|---|---|
| Aggregation | Which TGV routes are the least punctual, and which causes dominate each year? | pandas `groupby` |
| Frequent patterns | Which conditions often go together with a high delay rate? | Apriori (support, confidence, lift) |
| Temporal | What share of TGV trains will be late over the next 12 months? | Prophet (MAE, RMSE, MAPE) |
| Spatial | Do stations form geographic groups with different punctuality? | K-means (elbow, silhouette), OPTICS (haversine) |

## Results
TODO before the deposit: one line per query with the final numbers (same as the conclusion slide).
