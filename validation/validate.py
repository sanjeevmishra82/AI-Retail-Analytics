import pandas as pd
from pathlib import Path


def validate_data(df):

    print("Starting data validation...")

    df = df.copy()

    required_columns = [
        "order_id",
        "order_date",
        "product_name",
        "category",
        "region",
        "quantity",
        "unit_price",
        "discount",
        "cost_price"
    ]

    # Check required columns
    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    errors = []

    # Identify duplicate order IDs
    duplicate_ids = df["order_id"].duplicated(keep=False).to_numpy()

    # Check data row by row
    for position, (index, row) in enumerate(df.iterrows()):

        row_errors = []

        # Missing values
        if row[required_columns].isnull().any():
            row_errors.append("Missing values")

        # Duplicate order IDs
        if duplicate_ids[position]:
            row_errors.append("Duplicate order ID")

        # Numeric validation
        try:
            quantity = float(row["quantity"])
            unit_price = float(row["unit_price"])
            discount = float(row["discount"])
            cost_price = float(row["cost_price"])

            if quantity <= 0:
                row_errors.append("Quantity must be greater than zero")

            if unit_price <= 0:
                row_errors.append("Unit price must be greater than zero")

            if discount < 0:
                row_errors.append("Discount cannot be negative")

            if cost_price < 0:
                row_errors.append("Cost price cannot be negative")

            if discount > quantity * unit_price:
                row_errors.append("Discount exceeds gross sales")

        except (ValueError, TypeError):
            row_errors.append("Invalid numeric data")

        # Date validation
        if pd.isna(pd.to_datetime(row["order_date"], errors="coerce")):
            row_errors.append("Invalid order date")

        errors.append({
            "row_number": position + 2,
            "order_id": row["order_id"],
            "status": "INVALID" if row_errors else "VALID",
            "errors": "; ".join(row_errors)
        })

    # Generate validation report
    report = pd.DataFrame(errors)

    Path("logs").mkdir(exist_ok=True)

    report.to_csv("logs/validation_report.csv", index=False)

    invalid_records = report[report["status"] == "INVALID"]

    print("\nValidation Report Generated!")
    print("Total Records:", len(df))
    print("Valid Records:", len(df) - len(invalid_records))
    print("Invalid Records:", len(invalid_records))

    if len(invalid_records) > 0:
        raise ValueError(
            "Data validation failed. Check logs/validation_report.csv"
        )

    # Convert date to datetime
    df["order_date"] = pd.to_datetime(df["order_date"])

    print("\nData validation successful!")

    return df


if __name__ == "__main__":

    from ingestion.ingest import ingest_data

    df = ingest_data()

    validated_df = validate_data(df)

    print("\nValidated Dataset:")
    print(validated_df.head())