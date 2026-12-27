import pandas as pd
from pathlib import Path


def ingest_data(file_path="data/retail_sales.csv"):

    file_path = Path(file_path)

    print("Starting data ingestion...")

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    file_extension = file_path.suffix.lower()

    if file_extension == ".csv":
        df = pd.read_csv(file_path)

    elif file_extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)

    elif file_extension == ".json":
        df = pd.read_json(file_path)

    else:
        raise ValueError("Unsupported file format!")

    print("Data successfully loaded!")

    print("\nFirst 5 records:")
    print(df.head())

    print("\nDataset Information:")
    df.info()

    print("\nTotal Records:", len(df))

    return df


if __name__ == "__main__":
    ingest_data()