import pandas as pd
import pytest

from validation.validate import validate_data


def get_sample_data():
    return pd.read_csv("data/retail_sales.csv")


def test_duplicate_order_id():

    df = get_sample_data()

    df.loc[1, "order_id"] = df.loc[0, "order_id"]

    with pytest.raises(ValueError):
        validate_data(df)


def test_missing_value():

    df = get_sample_data()

    df.loc[0, "product_name"] = None

    with pytest.raises(ValueError):
        validate_data(df)


def test_negative_quantity():

    df = get_sample_data()

    df.loc[0, "quantity"] = -5

    with pytest.raises(ValueError):
        validate_data(df)