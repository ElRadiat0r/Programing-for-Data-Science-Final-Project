# =============================================================================
# Task 2 - Query 4: spatial query, clustering of the stations (lab 8) + second dataset (bonus)        Owner: Fabiola MEFFO FAHA
# =============================================================================
# SKELETON written by Clément: keep the function names, inputs and outputs (main() calls them),
# replace each body marked "TODO (Fabiola)". Every plot function RETURNS a plotly figure (no fig.show()).
# Second datasets (SNCF open data):
#   - Gares de voyageurs  https://ressources.data.sncf.com/explore/dataset/gares-de-voyageurs/  (GPS of each station)
#   - Frequentation en gares  https://ressources.data.sncf.com/explore/dataset/frequentation-gares/  (passengers, bonus)
# Warning: station names are not written the same way in both files ("BORDEAUX ST JEAN" vs "Bordeaux Saint-Jean"),
# and some stations are abroad (no GPS in the SNCF file): normalise the names, and explain it in markdown.
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans, OPTICS
from sklearn.metrics import silhouette_score
from task3_functions.function1 import make_placeholder_figure
from pathlib import Path
import re
import unicodedata
import requests
from io import BytesIO

# Function: download a SNCF dataset if the local CSV does not exist
# Input: file_path (str), dataset_id (str)
# Output: file_path (Path)

def _download_station_data(file_path, dataset_id):

    file_path = Path(file_path)

    if not file_path.exists():

        file_path.parent.mkdir(parents=True, exist_ok=True)

        url = (
            "https://ressources.data.sncf.com/api/explore/v2.1/"
            f"catalog/datasets/{dataset_id}/exports/csv"
        )

        print(f"Downloading {dataset_id}...")

        response = requests.get(
            url,
            params={"delimiter": ";", "use_labels": "false"},
            timeout=120
        )

        response.raise_for_status()

        data = pd.read_csv(
            BytesIO(response.content),
            sep=";",
            encoding="utf-8-sig"
        )

        data.to_csv(
            file_path,
            sep=";",
            index=False,
            encoding="utf-8-sig"
        )

        print(f"[OK] {file_path} downloaded.")

    else:
        print(f"[OK] {file_path} already exists.")

    return file_path


# Function: read the station locations (second dataset)
# Input: file_path (str) -> path of the "gares de voyageurs" CSV
# Output: stations (DataFrame) -> one row per station: name, latitude, longitude


# Function: read the station locations (second dataset)
# Input: file_path (str) -> path of the "gares de voyageurs" CSV
# Output: stations (DataFrame) -> one row per station: name, latitude, longitude

def load_stations(file_path):

    # 1. Download the dataset if necessary
    file_path = _download_station_data(
        file_path,
        "gares-de-voyageurs"
    )

    # 2. Load the CSV file
    stations = pd.read_csv(
        file_path,
        sep=";",
        encoding="utf-8-sig"
    )

    print(f"Initial number of stations: {len(stations)}")

    # 3. Extract latitude and longitude
    coordinates = stations["position_geographique"].str.split(
        ",",
        n=1,
        expand=True
    )

    stations["latitude"] = pd.to_numeric(
        coordinates[0],
        errors="coerce"
    )

    stations["longitude"] = pd.to_numeric(
        coordinates[1],
        errors="coerce"
    )

    # 4. Rename the station name column
    stations = stations.rename(
        columns={"nom": "name"}
    )

    # 5. Keep useful columns
    stations = stations[
        ["name", "latitude", "longitude"]
    ].copy()

    # 6. Remove missing values
    stations = stations.dropna(
        subset=["name", "latitude", "longitude"]
    )

    # 7. Remove invalid geographical coordinates
    stations = stations[
        stations["latitude"].between(-90, 90)
        & stations["longitude"].between(-180, 180)
    ]

    # 8. Remove exact duplicates
    stations = stations.drop_duplicates()

    stations = stations.reset_index(drop=True)

    print(f"Valid station records: {len(stations)}")

    return stations



# Function: read the number of passengers per station (bonus dataset)
# Input: file_path (str) -> path of the "frequentation en gares" CSV
# Output: footfall (DataFrame) -> one row per station: name, number of passengers of the last year


# Function: read the number of passengers per station (bonus dataset)
# Input: file_path (str) -> path of the "frequentation en gares" CSV
# Output: footfall (DataFrame) -> one row per station: name, number of passengers of the last year

def load_footfall(file_path):

    # 1. Download the dataset if necessary
    file_path = _download_station_data(
        file_path,
        "frequentation-gares"
    )

    # 2. Load the CSV file
    footfall = pd.read_csv(
        file_path,
        sep=";",
        encoding="utf-8-sig"
    )

    print(f"Initial footfall records: {len(footfall)}")

    # 3. Identify the available passenger columns
    passenger_columns = [
        col for col in footfall.columns
        if re.fullmatch(r"total_voyageurs_\d{4}", col)
    ]

    if not passenger_columns:
        raise ValueError("No annual passenger column found.")

    # 4. Select the most recent available year
    latest_column = max(
        passenger_columns,
        key=lambda col: int(col.split("_")[-1])
    )

    latest_year = int(latest_column.split("_")[-1])

    print(f"Selected passenger year: {latest_year}")

    # 5. Keep useful columns
    footfall = footfall[
        ["nom_gare", latest_column]
    ].copy()

    # 6. Rename columns
    footfall = footfall.rename(
        columns={
            "nom_gare": "name",
            latest_column: "passengers"
        }
    )

    # 7. Convert passenger counts to numeric values
    footfall["passengers"] = pd.to_numeric(
        footfall["passengers"],
        errors="coerce"
    )

    # 8. Remove missing and invalid values
    footfall = footfall.dropna(
        subset=["name", "passengers"]
    )

    footfall = footfall[
        footfall["passengers"] >= 0
    ]

    # 9. Remove exact duplicates
    footfall = footfall.drop_duplicates()

    footfall = footfall.reset_index(drop=True)

    print(f"Valid footfall records: {len(footfall)}")

    return footfall




# Function: standardize station names for dataset matching
# Input: name (str) -> original station name
# Output: name (str) -> normalized station name

def _normalize_station_name(name):

    if pd.isna(name):
        return None

    # 1. Convert to uppercase
    name = str(name).upper().strip()

    # 2. Remove accents
    name = unicodedata.normalize("NFKD", name)

    name = "".join(
        char for char in name
        if not unicodedata.combining(char)
    )

    # 3. Replace punctuation with spaces
    name = re.sub(r"[^A-Z0-9\s]", " ", name)

    # 4. Standardize abbreviations
    name = re.sub(r"\bST\b", "SAINT", name)
    name = re.sub(r"\bSTE\b", "SAINTE", name)

    # 5. Remove unnecessary spaces
    name = re.sub(r"\s+", " ", name).strip()

    # 6. Explicit station name mappings
    station_aliases = {
        "BELLEGARDE AIN":
            "BELLEGARDE SUR VALSERINE",

        "DIJON VILLE":
            "DIJON",

        "LA ROCHELLE VILLE":
            "LA ROCHELLE",

        "LE CREUSOT MONTCEAU MONTCHANIN":
            "LE CREUSOT MONTCEAU LES MINES MONTCHANIN TGV",

        "MACON LOCHE":
            "MACON LOCHE TGV",

        "MARNE LA VALLEE":
            "MARNE LA VALLEE CHESSY",

        "MULHOUSE VILLE":
            "MULHOUSE",

        "NICE VILLE":
            "NICE",

        "PARIS LYON":
            "PARIS GARE DE LYON",

        "PARIS NORD":
            "PARIS GARE DU NORD",

        "VALENCE ALIXAN TGV":
            "VALENCE TGV RHONE ALPES SUD"
    }

    # 7. Apply the mapping when available
    name = station_aliases.get(name, name)

    return name




# Function: build one row per departure station: punctuality (weighted late_rate) + GPS + passengers
# Input: df (DataFrame) -> data after add_features(), stations (DataFrame) -> output of load_stations(),
#        footfall (DataFrame) -> output of load_footfall()
# Output: station_table (DataFrame) -> one row per station: name, lat, lon, late_rate, passengers

def build_station_table(df, stations, footfall):

    df = df.copy()
    stations = stations.copy()
    footfall = footfall.copy()

    # 1. Calculate the number of operated trains
    df["trains_ran"] = (
        df["nb_train_prevu"] - df["nb_annulation"]
    )

    # 2. Normalize station names in all datasets
    df["station_key"] = df["gare_depart"].apply(
        _normalize_station_name
    )

    stations["station_key"] = stations["name"].apply(
        _normalize_station_name
    )

    footfall["station_key"] = footfall["name"].apply(
        _normalize_station_name
    )

    # 3. Aggregate TGV traffic by departure station
    station_table = (
        df.groupby("station_key")
        .agg(
            name=("gare_depart", "first"),
            trains_ran=("trains_ran", "sum"),
            late_trains=("nb_train_retard_arrivee", "sum")
        )
        .reset_index()
    )

    # 4. Calculate the weighted delay rate
    station_table = station_table[
        station_table["trains_ran"] > 0
    ].copy()

    station_table["late_rate"] = (
        100
        * station_table["late_trains"]
        / station_table["trains_ran"]
    )

    initial_count = len(station_table)

    print(f"TGV departure stations: {initial_count}")

    # 5. Remove ambiguous GPS matches
    stations = stations[
        ["station_key", "latitude", "longitude"]
    ].dropna().drop_duplicates()

    stations = stations.drop_duplicates(
        subset="station_key",
        keep=False
    )

    # 6. Merge with geographical coordinates
    station_table = station_table.merge(
        stations,
        on="station_key",
        how="left",
        validate="one_to_one"
    )

    # 7. Identify unmatched stations
    unmatched = station_table[
        station_table["latitude"].isna()
        | station_table["longitude"].isna()
    ]

    print("\nStations without a GPS match:")
    print(unmatched["name"].tolist())

    # 8. Remove stations without geographical coordinates
    station_table = station_table.dropna(
        subset=["latitude", "longitude"]
    )

    # 9. Prepare passenger traffic data
    footfall = footfall[
        ["station_key", "passengers"]
    ].dropna().drop_duplicates()

    footfall = footfall.drop_duplicates(
        subset="station_key",
        keep=False
    )

    # 10. Merge passenger traffic
    station_table = station_table.merge(
        footfall,
        on="station_key",
        how="left",
        validate="one_to_one"
    )

    # 11. Rename geographical columns
    station_table = station_table.rename(
        columns={
            "latitude": "lat",
            "longitude": "lon"
        }
    )

    # 12. Select the required output columns
    station_table = station_table[
        ["name", "lat", "lon", "late_rate", "passengers"]
    ].reset_index(drop=True)

    # 13. Display matching statistics
    print(f"\nStations with GPS: {len(station_table)}")

    print(
        f"Stations excluded: "
        f"{initial_count - len(station_table)}"
    )

    print(
        f"GPS matching rate: "
        f"{100 * len(station_table) / max(initial_count, 1):.2f}%"
    )

    print(
        f"Stations with passenger data: "
        f"{station_table['passengers'].notna().sum()}"
    )

    return station_table



# Function: convert geographical coordinates into approximate metric coordinates
# Input: station_table (DataFrame) -> station locations
# Output: X (array) -> geographical coordinates in kilometers

def _spatial_features(station_table):

    earth_radius = 6371

    lat = np.radians(
        station_table["lat"].to_numpy()
    )

    lon = np.radians(
        station_table["lon"].to_numpy()
    )

    # Reference latitude and longitude
    lat_ref = lat.mean()
    lon_ref = lon.mean()

    # Local geographical projection
    x = earth_radius * (lon - lon_ref) * np.cos(lat_ref)

    y = earth_radius * (lat - lat_ref)

    X = np.column_stack((x, y))

    return X




# Function: choose the number of clusters k with the elbow method and the silhouette score
# Input: station_table (DataFrame) -> output of build_station_table(), k_max (int) -> largest k tested
# Output: k (int) -> chosen number of clusters

def choose_k(station_table, k_max=10):

    # 1. Prepare geographical features
    X = _spatial_features(station_table)

    if len(X) < 3:
        raise ValueError("At least 3 stations are required.")

    # 2. Define the maximum number of clusters
    k_max = min(
        k_max,
        len(X) - 1,
        len(np.unique(X, axis=0))
    )

    # 3. Store evaluation results
    results = []

    # 4. Evaluate different values of k
    for k in range(1, k_max + 1):

        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=20
        )

        labels = model.fit_predict(X)

        inertia = model.inertia_

        # Silhouette is undefined for a single cluster
        if 2 <= len(np.unique(labels)) < len(X):

            silhouette = silhouette_score(
                X,
                labels
            )

        else:
            silhouette = np.nan

        results.append({
            "k": k,
            "inertia": inertia,
            "silhouette": silhouette
        })

    # 5. Convert results to a DataFrame
    evaluation = pd.DataFrame(results)

    print("\nClustering evaluation:")
    print(evaluation.round(4).to_string(index=False))

    # 6. Select k with the highest silhouette score
    valid_scores = evaluation.dropna(
        subset=["silhouette"]
    )

    if valid_scores.empty:
        raise ValueError("No valid clustering configuration.")

    best_index = valid_scores["silhouette"].idxmax()

    k = int(evaluation.loc[best_index, "k"])

    print(f"\nOptimal number of clusters: {k}")

    print(
        f"Best silhouette score: "
        f"{evaluation.loc[best_index, 'silhouette']:.4f}"
    )

    return k




# Function: cluster the stations with K-means (and compare with OPTICS, haversine distance)
# Input: station_table (DataFrame) -> output of build_station_table(), k (int) -> output of choose_k()
# Output: station_table (DataFrame) -> same table with a "cluster" column (+ "optics_cluster")

def spatial_clustering(station_table, k):

    station_table = station_table.copy()

    # ============================
    # 1. K-MEANS CLUSTERING
    # ============================

    X = _spatial_features(station_table)

    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=20
    )

    station_table["cluster"] = kmeans.fit_predict(X)

    kmeans_score = silhouette_score(
        X,
        station_table["cluster"]
    )

    print("\n--- K-Means results ---")

    print(f"Number of clusters: {k}")

    print(f"Silhouette score: {kmeans_score:.4f}")

    # ============================
    # 2. OPTICS CLUSTERING
    # ============================

    # Haversine requires coordinates in radians
    coordinates = np.radians(
        station_table[["lat", "lon"]].to_numpy()
    )

    optics = OPTICS(
        min_samples=3,
        min_cluster_size=3,
        metric="haversine",
        algorithm="ball_tree",
        xi=0.05
    )

    station_table["optics_cluster"] = (
        optics.fit_predict(coordinates)
    )

    # ============================
    # 3. OPTICS EVALUATION
    # ============================

    labels = station_table["optics_cluster"]

    n_clusters = len(set(labels) - {-1})

    n_noise = (labels == -1).sum()

    print("\n--- OPTICS results ---")

    print(f"Number of clusters: {n_clusters}")

    print(f"Number of noise stations: {n_noise}")

    print(
        f"Noise percentage: "
        f"{100 * n_noise / len(station_table):.2f}%"
    )

    # Evaluate OPTICS without noise points
    mask = labels != -1

    valid_labels = labels[mask]

    if 2 <= valid_labels.nunique() < mask.sum():

        optics_score = silhouette_score(
            coordinates[mask.to_numpy()],
            valid_labels,
            metric="haversine"
        )

        print(f"Silhouette score: {optics_score:.4f}")

    else:
        print("Silhouette score: not applicable")

    # ============================
    # 4. CLUSTER CHARACTERISTICS
    # ============================

    cluster_summary = (
        station_table.groupby("cluster")
        .agg(
            stations=("name", "count"),
            mean_late_rate=("late_rate", "mean"),
            min_late_rate=("late_rate", "min"),
            max_late_rate=("late_rate", "max"),
            total_passengers=(
                "passengers",
                lambda s: s.sum(min_count=1)
            )
        )
        .round(2)
    )

    print("\n--- K-Means cluster summary ---")

    print(cluster_summary.to_string())

    return station_table





# Function: display the spatial clustering of TGV stations
# Input: station_table (DataFrame) -> output of spatial_clustering()
# Output: fig (Plotly Figure) -> interactive geographical map

def plot_clusters_map(station_table):

    df = station_table.copy()

    # 1. Convert cluster labels into categorical values
    cluster_names = {
        0: "Cluster 0 - Mediterranean",
        1: "Cluster 1 - Paris & Reims",
        2: "Cluster 2 - Central West",
        3: "Cluster 3 - North East",
        4: "Cluster 4 - South West",
        5: "Cluster 5 - Brittany",
        6: "Cluster 6 - North",
        7: "Cluster 7 - Rhone-Alpes",
        8: "Cluster 8 - Atlantic"
    }

    df["cluster_label"] = df["cluster"].map(
        lambda x: cluster_names.get(x, f"Cluster {x}")
    )

    # 2. Prepare OPTICS labels
    df["optics_label"] = df["optics_cluster"].apply(
        lambda x: "Noise" if x == -1
        else f"Cluster {x}"
    )

    # 3. Format delay rates
    df["late_rate_display"] = df["late_rate"].apply(
        lambda x: f"{x:.2f}%"
    )

    # 4. Prepare marker size
    df["marker_size"] = np.power(
        df["passengers"].fillna(0).clip(lower=0),
        0.3
    ).clip(lower=1)

    # 5. Format passenger traffic
    df["passengers_display"] = df["passengers"].apply(
        lambda x: f"{x:,.0f}"
        if pd.notna(x)
        else "Not available"
    )

    # 6. Create the interactive map
    fig = px.scatter_geo(
        df,
        lat="lat",
        lon="lon",
        color="cluster_label",
        size="marker_size",
        size_max=18,
        hover_name="name",
        hover_data={
            "cluster_label": True,
            "optics_label": True,
            "late_rate_display": True,
            "passengers_display": True,
            "marker_size": False,
            "lat": False,
            "lon": False
        },
        labels={
            "cluster_label": "K-Means cluster",
            "optics_label": "OPTICS cluster",
            "late_rate_display": "Arrival delay rate",
            "passengers_display": "Passengers in 2025"
        },
        color_discrete_sequence=px.colors.qualitative.Safe,
        category_orders={
            "cluster_label": [
                cluster_names.get(i, f"Cluster {i}")
                for i in sorted(df["cluster"].unique())
            ]
        },
        title="Spatial Clustering of French TGV Stations"
    )

    # 7. Customize the geographical background
    fig.update_geos(
        scope="europe",
        projection_type="mercator",
        center=dict(lat=46.8, lon=2.5),
        lataxis_range=[41.5, 51.8],
        lonaxis_range=[-5.5, 9.0],
        domain=dict(x=[0, 1], y=[0, 1]),
        showland=True,
        landcolor="#F1F5F9",
        showcountries=True,
        countrycolor="#94A3B8",
        showocean=True,
        oceancolor="#E0F2FE",
        showlakes=True,
        lakecolor="#E0F2FE",
        showcoastlines=True,
        coastlinecolor="#94A3B8"
    )

    # 8. Customize markers
    fig.update_traces(
        marker=dict(
            opacity=0.85,
            line=dict(width=0.7, color="white")
        )
    )

        # 9. Customize the layout
    fig.update_layout(
        template="plotly_white",
        height=800,
        autosize=True,
        margin=dict(l=20, r=20, t=70, b=150),
        title=dict(
            text="Spatial Clustering of French TGV Stations",
            x=0.5
        ),
        legend=dict(
            title_text="",
            orientation="h",
            x=0.5,
            xanchor="center",
            y=-0.05,
            yanchor="top",
            entrywidth=0.30,
            entrywidthmode="fraction",
            font=dict(size=11)
        )
    )

    # 10. Return the figure to the dashboard
    return fig


