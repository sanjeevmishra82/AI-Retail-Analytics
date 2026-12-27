import pandas as pd
import pytest

from database.load_data import load_data


def test_invalid_data_does_not_reach_final_table(monkeypatch):

    invalid_df = pd.read_csv("data/retail_sales.csv")

    # Introduce invalid data
    invalid_df.loc[0, "quantity"] = -5

    # Replace ingestion with invalid dataset
    monkeypatch.setattr(
        "database.load_data.ingest_data",
        lambda: invalid_df
    )

    # Validation should stop the pipeline
    with pytest.raises(ValueError):
        load_data()