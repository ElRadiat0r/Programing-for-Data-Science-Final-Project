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


# Function: read the station locations (second dataset)
# Input: file_path (str) -> path of the "gares de voyageurs" CSV
# Output: stations (DataFrame) -> one row per station: name, latitude, longitude

def load_stations(file_path):
    stations = None                     # TODO (Fabiola)
    return stations


# Function: read the number of passengers per station (bonus dataset)
# Input: file_path (str) -> path of the "frequentation en gares" CSV
# Output: footfall (DataFrame) -> one row per station: name, number of passengers of the last year

def load_footfall(file_path):
    footfall = None                     # TODO (Fabiola)
    return footfall


# Function: build one row per departure station: punctuality (weighted late_rate) + GPS + passengers
# Input: df (DataFrame) -> data after add_features(), stations (DataFrame) -> output of load_stations(),
#        footfall (DataFrame) -> output of load_footfall()
# Output: station_table (DataFrame) -> one row per station: name, lat, lon, late_rate, passengers

def build_station_table(df, stations, footfall):
    station_table = None                # TODO (Fabiola): normalise names, merge, drop stations without GPS
    return station_table


# Function: choose the number of clusters k with the elbow method and the silhouette score
# Input: station_table (DataFrame) -> output of build_station_table(), k_max (int) -> largest k tested
# Output: k (int) -> chosen number of clusters

def choose_k(station_table, k_max=10):
    k = 4                               # TODO (Fabiola): loop on k, inertia + silhouette_score
    return k


# Function: cluster the stations with K-means (and compare with OPTICS, haversine distance)
# Input: station_table (DataFrame) -> output of build_station_table(), k (int) -> output of choose_k()
# Output: station_table (DataFrame) -> same table with a "cluster" column (+ "optics_cluster")

def spatial_clustering(station_table, k):
    if station_table is None:           # TODO (Fabiola): remove this guard once the function is written
        return None
    return station_table                # TODO (Fabiola)


# Function: map of the stations coloured by cluster, size = late_rate (or passengers)
# Input: station_table (DataFrame) -> output of spatial_clustering()
# Output: fig (plotly Figure) -> scatter map of France

def plot_clusters_map(station_table):
    if station_table is None:           # TODO (Fabiola): remove this placeholder once the function is written
        return make_placeholder_figure("Clusters of stations", "Waiting for Fabiola's query")
    fig = go.Figure()                   # TODO (Fabiola)
    return fig
