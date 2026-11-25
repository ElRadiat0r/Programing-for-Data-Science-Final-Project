import os
import pandas as pd
import numpy as np

# Function: add indicators and helper columns used by the queries
# Input: df (DataFrame) -> cleaned TGV data
# Output: df (DataFrame) -> data with additional features

def add_features(df):
    df = df.copy()

    # 1. Calculate punctuality indicators
    trains_ran = df["nb_train_prevu"] - df["nb_annulation"]

    df["late_rate"] = 100 * df["nb_train_retard_arrivee"] / trains_ran
    df["cancel_rate"] = 100 * df["nb_annulation"] / df["nb_train_prevu"]
    df["late15_rate"] = 100 * df["nb_train_retard_sup_15"].fillna(0) / trains_ran

    # 2. Extract temporal features
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    seasons = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Autumn", 10: "Autumn", 11: "Autumn"
    }

    df["season"] = df["month"].map(seasons)

    # 3. Create route feature
    df["route"] = df["gare_depart"] + " → " + df["gare_arrivee"]

    # 4. Identify the main cause of delays
    causes = {
        "prct_retard_causes_externes": "External causes",
        "prct_retard_infrastructure": "Infrastructure",
        "prct_retard_gestion_trafic": "Traffic management",
        "prct_retard_materiel_roulant": "Rolling stock",
        "prct_retard_gestion_gare": "Station management",
        "prct_retard_voyageurs": "Passenger management"
    }

    cause_columns = list(causes.keys())
    cause_columns = [c for c in cause_columns if c in df.columns]

    main = df[cause_columns].idxmax(axis=1).map(causes)

    df["main_cause"] = np.where(
        df[cause_columns].sum(axis=1) > 0,
        main,
        "No delay"
    )

    # 5. Classify trips by duration
    df["trip_length"] = pd.cut(
        df["duree_moyenne"],
        bins=[0, 120, 210, np.inf],
        labels=["Short (<2h)", "Medium (2h-3h30)", "Long (>3h30)"]
    ).astype(str)

    # 6. Display results
    print("New columns: late_rate, cancel_rate, late15_rate, year, month, season, route, main_cause, trip_length")

    display(df[["late_rate", "cancel_rate", "late15_rate"]].describe().round(2))

    return df
