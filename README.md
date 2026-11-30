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
| Path | Content |
|---|---|
| `Main.ipynb` | Working notebook (the final one is submitted as `Rogissart_notebook.ipynb`) |
| `task1_functions/` | Task 1 - download, load, clean the data and add the indicators |
| `task3_functions/` | Task 3 - dashboard: KPIs, Dash app (`build_dashboard`) and HTML export (`export_dashboard_html`) |
| `main_function.py` | `main()`: calls every function in order and launches the dashboard |
| `Rogissart_dashboard.html` | Static copy of the dashboard (evidence that it works), opens in any browser |
| `regularite-mensuelle-tgv-aqst.csv` | The data |

Every function starts with `# Function`, `# Input` and `# Output` comments.

## How to run
```bash
pip install -r requirements.txt
python main_function.py
```
or, from a notebook cell (Jupyter started in this folder):
```python
from main_function import main
app = main()
```
`main()` loads and cleans the data, runs the four queries, writes `Rogissart_dashboard.html`
and starts the Dash server: open the address printed in the console (default http://127.0.0.1:8050).

## The four queries
| Query | Question | Technique |
|---|---|---|
| Aggregation | Which TGV routes are the least punctual, and which causes dominate each year? | pandas `groupby` |
| Frequent patterns | Which conditions often go together with a high delay rate? | Apriori (support, confidence, lift) |
| Temporal | What share of TGV trains will be late over the next 12 months? | Prophet (MAE, RMSE, MAPE) |
| Spatial | Do stations form geographic groups with different punctuality? | K-means (elbow, silhouette), OPTICS (haversine) |
