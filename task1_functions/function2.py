import os
import pandas as pd
import numpy as np

# Function: summarise a DataFrame (shape, types, missing values, range of values)
# Input: df (DataFrame) -> the data to explore, name (str) -> name printed in the titles
# Output: summary (DataFrame) -> one row per column with its type, missing values and range

def clean_data(df):
    df = df.copy()
    n_start = len(df)

    # 0. Rename columns to standardized English names
    rename_columns = {
        "Date": "date",
        "Service": "service",
        "Gare de départ": "gare_depart",
        "Gare d'arrivée": "gare_arrivee",
        "Durée moyenne du trajet": "duree_moyenne",
        "Nombre de circulations prévues": "nb_train_prevu",
        "Nombre de trains annulés": "nb_annulation",
        "Commentaire annulations": "commentaire_annulations",
        "Nombre de trains en retard au départ": "nb_train_retard_depart",
        "Retard moyen des trains en retard au départ": "retard_moyen_trains_retard_depart",
        "Retard moyen de tous les trains au départ": "retard_moyen_tous_trains_depart",
        "Commentaire retards au départ": "commentaire_retards_au_depart",
        "Nombre de trains en retard à l'arrivée": "nb_train_retard_arrivee",
        "Retard moyen des trains en retard à l'arrivée": "retard_moyen_arrivee",
        "Retard moyen de tous les trains à l'arrivée": "retard_moyen_tous_trains_arrivee",
        "Commentaire retards à l'arrivée": "commentaire_retards_a_l_arrivee",
        "Nombre trains en retard > 15min": "nb_train_retard_sup_15",
        "Retard moyen trains en retard > 15 (si liaison concurrencée par vol)": "retard_moyen_trains_retard_sup15",
        "Nombre trains en retard > 30min": "nb_train_retard_sup_30",
        "Nombre trains en retard > 60min": "nb_train_retard_sup_60",
        "Prct retard pour causes externes": "prct_retard_causes_externes",
        "Prct retard pour cause infrastructure": "prct_retard_infrastructure",
        "Prct retard pour cause gestion trafic": "prct_retard_gestion_trafic",
        "Prct retard pour cause matériel roulant": "prct_retard_materiel_roulant",
        "Prct retard pour cause gestion en gare et réutilisation de matériel": "prct_retard_gestion_gare",
        "Prct retard pour cause prise en compte voyageurs (affluence, gestions PSH, correspondances)": "prct_retard_voyageurs"
    }

    df = df.rename(columns=rename_columns)

    # 1. Drop unused columns
    to_drop = [
        "commentaire_annulations",
        "commentaire_retards_au_depart",
        "commentaire_retards_a_l_arrivee",
        "retard_moyen_trains_retard_sup15"
    ]

    df = df.drop(columns=[c for c in to_drop if c in df.columns])

    print(f"Dropped columns: {[c for c in to_drop if c in rename_columns.values()]}")

    # 2. Convert date to datetime
    df["date"] = pd.to_datetime(
        df["date"].astype(str).str[:7],
        format="%Y-%m",
        errors="coerce"
    )

    n = len(df)
    df = df.dropna(subset=["date"])
    print(f"Rows with invalid dates removed: {n - len(df)}")

    # 3. Remove exact duplicates
    n = len(df)
    df = df.drop_duplicates()
    print(f"Duplicated rows removed: {n - len(df)}")

    # 4. Remove rows with missing main counts or no running trains
    count_cols = [
        "nb_train_prevu",
        "nb_annulation",
        "nb_train_retard_arrivee"
    ]

    n = len(df)
    df = df.dropna(subset=count_cols)
    df = df[(df["nb_train_prevu"] - df["nb_annulation"]) > 0]

    print(f"Rows with missing counts or no running trains removed: {n - len(df)}")

    # 5. Remove impossible values
    n = len(df)

    ran = df["nb_train_prevu"] - df["nb_annulation"]

    all_counts = count_cols + [
        "nb_train_retard_sup_15",
        "nb_train_retard_sup_30",
        "nb_train_retard_sup_60"
    ]

    ok = (df[all_counts].fillna(0) >= 0).all(axis=1)

    ok &= df["nb_train_retard_arrivee"] <= ran
    ok &= df["nb_train_retard_sup_15"].fillna(0) <= df["nb_train_retard_arrivee"]
    ok &= df["retard_moyen_arrivee"].fillna(0) >= 0
    ok &= df["duree_moyenne"] > 0

    df = df[ok]

    print(f"Impossible rows removed: {n - len(df)}")

    # 6. Correct impossible average delays
    for col in [
        "retard_moyen_tous_trains_depart",
        "retard_moyen_tous_trains_arrivee"
    ]:
        if col in df.columns:
            bad = df[col] < -15
            df.loc[bad, col] = np.nan
            print(f"{col}: {bad.sum()} impossible values replaced with NaN")

    # 7. Handle missing cause percentages
    causes = [
        "prct_retard_causes_externes",
        "prct_retard_infrastructure",
        "prct_retard_gestion_trafic",
        "prct_retard_materiel_roulant",
        "prct_retard_gestion_gare",
        "prct_retard_voyageurs"
    ]
    causes = [c for c in causes if c in df.columns]

    df[causes] = df[causes].fillna(0)

    df[causes] = df[causes].fillna(0)

    # 8. Keep cause percentages between 0 and 100
    for col in causes:
        df.loc[(df[col] < 0) | (df[col] > 100), col] = np.nan

    print(f"\nInitial number of rows: {n_start}")
    print(f"Final number of rows: {len(df)}")
    print(f"Rows removed: {n_start - len(df)}")
    print(f"Final number of columns: {df.shape[1]}")

    return df
