import pandas as pd
import pytest

from validation.validate import validate_data
from transformation.transform import transform_data


def sample_data():

    return pd.DataFrame({
        "order_id": [1001, 1002],
        "order_date": ["2026-01-05", "2026-01-06"],
        "product_name": ["Laptop", "Mobile"],
        "category": ["Electronics", "Electronics"],
        "region": ["North", "South"],
        "quantity": [2, 3],
        "unit_price": [50000, 20000],
        "discount": [2000, 1000],
        "cost_price": [35000, 14000]
    })


def test_valid_data():

    df = sample_data()

    result = validate_data(df)

    assert len(result) == 2


def test_duplicate_order_id():

    df = sample_data()
    df.loc[1, "order_id"] = 1001

    with pytest.raises(ValueError):
        validate_data(df)


def test_negative_quantity():

    df = sample_data()
    df.loc[0, "quantity"] = -2

    with pytest.raises(ValueError):
        validate_data(df)


def test_profit_calculation():

    df = sample_data()

    transformed_df = transform_data(df)

    assert transformed_df.loc[0, "total_sales"] == 98000
    assert transformed_df.loc[0, "total_cost"] == 70000
    assert transformed_df.loc[0, "profit"] == 28000