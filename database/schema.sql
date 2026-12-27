-- Staging table for raw retail data

CREATE TABLE IF NOT EXISTS retail_sales_staging (
    order_id INTEGER,
    order_date VARCHAR(50),
    product_name VARCHAR(100),
    category VARCHAR(100),
    region VARCHAR(50),
    quantity INTEGER,
    unit_price NUMERIC(12,2),
    discount NUMERIC(12,2),
    cost_price NUMERIC(12,2)
);


-- Final analytics table

CREATE TABLE IF NOT EXISTS retail_sales (
    order_id INTEGER PRIMARY KEY,
    order_date DATE,
    product_name VARCHAR(100),
    category VARCHAR(100),
    region VARCHAR(50),
    quantity INTEGER,
    unit_price NUMERIC(12,2),
    discount NUMERIC(12,2),
    cost_price NUMERIC(12,2),
    total_sales NUMERIC(12,2),
    total_cost NUMERIC(12,2),
    profit NUMERIC(12,2),
    profit_margin NUMERIC(10,2)
);