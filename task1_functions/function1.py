import os
import pandas as pd
import numpy as np

# Function: download one SNCF open data dataset and save it as a CSV file (only if the file is not already there)
# Input: file_path (str) -> where to save the CSV, dataset_id (str) -> identifier of the dataset on ressources.data.sncf.com
# Output: file_path (str) -> path of the local CSV file

def download_data(file_path, dataset_id):
    if os.path.exists(file_path):                                   # the file was already downloaded: nothing to do
        print(f"[OK] {file_path} already exists")
        return file_path
    os.makedirs(os.path.dirname(file_path), exist_ok=True)          # create the data/ folder if needed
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
    df = pd.read_csv("regularite-mensuelle-tgv-aqst.csv", sep=";", encoding="utf-8-sig")
    print(f"Loaded {file_path}: {df.shape[0]} rows x {df.shape[1]} columns")
    return df