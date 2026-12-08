import os
import requests
import pandas as pd
import numpy as np
from IPython.display import display

# Address of the SNCF open data API (full export of one dataset, JSON); {} is replaced by the dataset identifier
SNCF_API = "https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/{}/exports/json"

# Function: download one SNCF open data dataset and save it as a CSV file (only if the file is not already there)
# Input: file_path (str) -> where to save the CSV, dataset_id (str) -> identifier of the dataset on ressources.data.sncf.com
# Output: file_path (str) -> path of the local CSV file

def download_data(file_path, dataset_id):
    if os.path.exists(file_path):                                   # the file was already downloaded: nothing to do
        print(f"[OK] {file_path} already exists")
        return file_path
    folder = os.path.dirname(file_path)
    if folder:                                                      # create the data/ folder if needed (none for a plain file name)
        os.makedirs(folder, exist_ok=True)
    url = SNCF_API.format(dataset_id)                               # full export URL of the dataset
    print(f"Downloading {dataset_id} ...")
    response = requests.get(url, timeout=120)                       # ask the SNCF server for the whole dataset (JSON)
    response.raise_for_status()                                     # stop with a clear error if the download failed
    df = pd.json_normalize(response.json())                         # JSON list -> table; nested GPS {lat, lon} -> 2 columns
    df.to_csv(file_path, index=False, encoding="utf-8")             # save locally so the notebook also works offline
    print(f"[OK] {file_path} saved ({len(df)} rows)")
    return file_path


# Function: read a CSV file into a pandas DataFrame
# Input: file_path (str) -> path to the CSV file
# Output: df (DataFrame) -> the raw data

def load_data(file_path):
    with open(file_path, encoding="utf-8-sig") as f:
        header = f.readline()                                       # first line = column names
    sep = ";" if header.count(";") > header.count(",") else ","     # website CSV uses ";", our API download uses ","
    df = pd.read_csv(file_path, sep=sep, encoding="utf-8-sig")
    print(f"Loaded {file_path}: {df.shape[0]} rows x {df.shape[1]} columns")
    return df


# Function: summarise a DataFrame (shape, types, missing values, range of values, statistical description)
# Input: df (DataFrame) -> the data to explore, name (str) -> name printed in the titles
# Output: summary (DataFrame) -> one row per column with its type, missing values and range

def explore_data(df, name="dataset"):
    print(f"===== Exploration of {name} =====")
    print(f"Number of rows: {df.shape[0]} | Number of columns: {df.shape[1]}")
    print("First rows:")
    display(df.head(3))                                             # look at a few real rows

    rows = []
    for col in df.columns:                                          # build one summary line per column
        s = df[col]
        n_missing = int(s.isna().sum())                             # number of empty cells
        if pd.api.types.is_numeric_dtype(s):                        # numbers: min and max
            value_range = f"{s.min():.2f} -> {s.max():.2f}" if s.notna().any() else "all missing"
        else:                                                       # text: number of distinct values + 3 examples
            examples = ", ".join(map(str, s.dropna().unique()[:3]))
            value_range = f"{s.nunique()} distinct values (e.g. {examples})"
        rows.append({"column": col, "dtype": str(s.dtype), "missing": n_missing,
                     "missing_%": round(100 * n_missing / len(df), 1), "range": value_range})
    summary = pd.DataFrame(rows)
    print("Types, missing values and range of each column:")
    display(summary)
    print("Statistical description of the numerical columns:")
    display(df.describe().T.round(2))                               # count, mean, std, min, quartiles, max of each number column
    if not df.select_dtypes(exclude="number").empty:
        print("Description of the text columns:")
        display(df.describe(exclude="number").T)                    # number of distinct values and most frequent value
    print(f"Number of fully duplicated rows: {df.duplicated().sum()}")
    return summary
