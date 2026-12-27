from ingestion.ingest import ingest_data
from validation.validate import validate_data
from transformation.transform import transform_data
from database.db_connection import engine
from sqlalchemy import text


def load_data():

    print("Starting data loading process...")

    # Step 1: Ingest raw data
    raw_df = ingest_data()

    # Step 2: Validate data before database modification
    print("\nValidating data...")

    validated_df = validate_data(raw_df)

    # Step 3: Transform validated data
    print("\nTransforming data...")

    transformed_df = transform_data(validated_df)

    # Step 4: Load both tables in one transaction
    print("\nLoading data into PostgreSQL...")

    with engine.begin() as connection:

        # Replace staging table with raw validated data
        connection.execute(
            text("TRUNCATE TABLE retail_sales_staging")
        )

        raw_df.to_sql(
            name="retail_sales_staging",
            con=connection,
            if_exists="append",
            index=False
        )

        print("Staging records:", len(raw_df))

        # Replace final table with transformed data
        connection.execute(
            text("TRUNCATE TABLE retail_sales")
        )

        transformed_df.to_sql(
            name="retail_sales",
            con=connection,
            if_exists="append",
            index=False
        )

        print("Final records:", len(transformed_df))

    print("\nData successfully loaded into PostgreSQL!")
    print("Total records inserted:", len(transformed_df))

    return len(transformed_df)


if __name__ == "__main__":

    load_data()