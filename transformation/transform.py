import pandas as pd


def transform_data(df):

    print("Starting data transformation...")

    df = df.copy()

    # Calculate total sales after discount
    df["total_sales"] = (
        df["quantity"] * df["unit_price"]
    ) - df["discount"]

    # Calculate total cost
    df["total_cost"] = (
        df["quantity"] * df["cost_price"]
    )

    # Calculate profit
    df["profit"] = df["total_sales"] - df["total_cost"]

    # Calculate profit margin
    df["profit_margin"] = (
        df["profit"] / df["total_sales"].replace(0, float("nan"))
    ) * 100

    print("Data transformation successful!")

    return df


if __name__ == "__main__":

    from ingestion.ingest import ingest_data
    from validation.validate import validate_data

    df = ingest_data()

    df = validate_data(df)

    transformed_df = transform_data(df)

    print("\nTransformed Dataset:")

    print(transformed_df[
        ["order_id", "total_sales", "total_cost",
         "profit", "profit_margin"]
    ])