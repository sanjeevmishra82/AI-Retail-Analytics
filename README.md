AI-Powered Data Pipeline Orchestration and Natural-Language-to-SQL Analytics Assistant
An end-to-end retail analytics platform that automates multi-format data
ingestion, validation, transformation, transactional PostgreSQL loading,
Prefect workflow orchestration, guarded natural-language-to-SQL
generation (Qwen 2.5 3B via Ollama with deterministic fallback rules),
and interactive Streamlit visualization.

Live Deployment:
https://ai-retail-analytics-baa4ujz5wawdikmgpfmvi6.streamlit.app

Database Backend: Neon-hosted PostgreSQL (read-only AI execution
path)

Table of Contents
1. Project Overview
2. Key Objectives
3. Technology Stack
4. System Architecture
5. Project Directory Structure
6. Data Processing and SQL Guardrail
   Workflows
7. Database Schema and Verified Sample
   Results
8. Dashboard Capabilities
9. Installation and Setup
10. Running the Pipeline and
    Application
11. Testing and Verification
12. Security, Reliability and
    Limitations
13. Roadmap and Conclusion

1. Project Overview
AI_Retail_Analytics streamlines the complete lifecycle of retail data
processing, from raw sales records (CSV, XLSX, and JSON) to business
KPIs and natural-language SQL analytics.

The local development environment uses Prefect for workflow
orchestration, Ollama with the Qwen 2.5 3B model for SQL generation, and
SQLGlot for SQL validation.

The cloud deployment uses Streamlit Community Cloud for the dashboard
and Neon-hosted PostgreSQL for database storage. Since the locally
hosted Ollama service is not directly accessible from Streamlit Cloud,
the deployed application uses predefined fallback SQL rules for
supported natural-language queries.

2. Key Objectives
- Ingest retail sales datasets from CSV, Excel, and JSON formats.
- Validate incoming data by checking missing values, duplicate
  records, invalid dates, negative quantities, and malformed pricing
  or discount values.
- Calculate important financial metrics, including revenue, cost,
  profit, and profit margin.
- Maintain separate staging (retail_sales_staging) and analytics
  (retail_sales) database tables.
- Load validated and transformed records into PostgreSQL using
  database transactions.
- Orchestrate pipeline execution, retries, scheduling, and monitoring
  through Prefect.
- Convert natural-language questions into SQL.
- Validate generated SQL for syntax, safety, and question intent using
  SQLGlot and additional validation rules.
- Execute analytical queries using a read-only database connection.
- Present business insights through an interactive Streamlit
  dashboard.

3. Technology Stack
  Layer                   Technologies / Tools    Role in Project
Programming Language      Python 3.14.2           Core application and
pipeline development

Data Processing         Pandas, NumPy           Data manipulation and
metric calculations

  Database                PostgreSQL              Relational data storage

  Cloud Database Hosting  Neon                    Managed PostgreSQL
hosting

  Database Connectivity   SQLAlchemy, Psycopg2    Database connections and
query execution

  Workflow Orchestration  Prefect                 Pipeline execution,
retries, scheduling, and
monitoring

  AI Model                Qwen 2.5 3B             Natural-language-to-SQL
generation

  LLM Runtime             Ollama                  Local AI model execution

  SQL Validation          SQLGlot                 SQL parsing and
validation

  Dashboard               Streamlit               Interactive analytics
interface

  Visualization           Plotly                  Interactive charts and
visualizations

  Cloud Application       Streamlit Community     Dashboard deployment
Hosting                 Cloud                   

  Version Control         Git, GitHub             Source code management

  Configuration           python-dotenv,          Environment configuration
Streamlit Secrets       and secret management
Testing                 Pytest                  Automated testing

4. System Architecture
The project follows an ETL-based architecture combined with an
AI-assisted SQL analytics workflow.

4.1 Data Pipeline Architecture

             CSV / XLSX / JSON
                    |
                    v
              Data Ingestion
                 ingest.py
                    |
                    v
             Data Validation
                validate.py
                    |
                    v
            Data Transformation
               transform.py
                    |
                    v
          Transactional Database Load
                    |
                    v
             PostgreSQL / Neon
                    |
             +------+------+
             |             |
             v             v
      retail_sales_    retail_sales
        staging          (Final)
                    ^
                    |
             Prefect Flow
       (Retries, Logs, Monitoring)

4.2 Natural-Language-to-SQL Architecture
             User Question
                    |
                    v
             SQL Generation
                    |
                    v
          Ollama (Qwen 2.5 3B)
                    |
                    v
             SQL Validation
                (SQLGlot)
                    |
                    v
             Intent Validation
                    |
                    v
          Read-Only PostgreSQL
                    |
                    v
             Query Results
                    |
                    v
            Streamlit Dashboard

     Fallback SQL Rules are used when
     local LLM generation is unavailable
     or a supported query needs fallback.

5. Project Directory Structure
AI_Retail_Analytics/
│
├── ai_sql/
│   ├── llm_connector.py
│   ├── prompt_template.py
│   ├── sql_generator.py
│   ├── sql_validator.py
│   └── sql_executor.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── retail_sales.csv
│   ├── retail_sales.json
│   └── retail_sales.xlsx
│
├── database/
│   ├── db_connection.py
│   ├── load_data.py
│   └── schema.sql
│
├── ingestion/
│   └── ingest.py
│
├── orchestration/
│   ├── prefect_flow.py
│   └── monitoring.py
│
├── tests/
│
├── transformation/
│   └── transform.py
│
├── validation/
│   └── validate.py
│
├── logs/
│
├── logger_config.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore

6. Data Processing and SQL Guardrail Workflows

6.1 ETL and Orchestration Pipeline
1. Ingestion

Reads raw retail sales data from the data/ directory using
format-specific readers for CSV, Excel, and JSON files.

2. Validation

Checks incoming records for:
- Missing required fields.
- Duplicate records or order IDs.
- Invalid date values.
- Negative quantities.
- Invalid prices and discount values.

3. Transformation

Calculates financial metrics using the following formulas:

Total Sales
Total Sales = (Quantity × Unit Price) - Discount
Total Cost
Total Cost = Quantity × Cost Price
Profit
Profit = Total Sales - Total Cost
Profit Margin
Profit Margin = (Profit / Total Sales) × 100
When total sales are zero, profit margin is treated as undefined or NULL
to avoid division by zero.

4. Database Loading
- Validated records are written to retail_sales_staging.
- Transformed records are written to retail_sales.
- Database transactions help maintain data consistency.

5. Orchestration

Prefect coordinates pipeline tasks and provides execution monitoring,
retry handling, and structured logging.

6.2 Natural-Language-to-SQL Execution Workflow

  Stage                   Mechanism               Failure Handling
  1. Prompting           prompt_template.py    Connection or timeout
and llm_connector.py  errors are handled by
the query router

  2. SQL Generation      Ollama with Qwen 2.5 3B Uses approved fallback
SQL rules when
applicable

  3. SQL Validation      SQLGlot syntax and      Rejects malformed or
statement checks        unsafe SQL

  4. Intent Validation   Question-to-query       Rejects queries that do
intent checks           not match supported
question intent

5. SQL Execution       Read-only PostgreSQL    Returns errors without
connection              modifying database
records
Examples of supported questions:
- What is the total revenue?
- What is the total profit?
- What is the average selling price?
- Which product generates the highest profit?
- What is the profit by region?
- Which category generates the highest profit?
- Which region has the highest sales?
- Which product has the highest total sales?

7. Database Schema and Verified Sample Results

7.1 Database Tables

  Table                    Purpose                 Write / Access Path
retail_sales_staging      Stores validated         ETL pipeline
records before final
processing              
retail_sales              Stores transformed,      ETL pipeline; read by
analytics-ready sales     dashboard and AI query
records                   module

7.2 Verified Sample Dataset Metrics
The sample dataset contains 10 records.

  Metric                Value Description
  Total Records            10 Number of sample sales records
Total Revenue     ₹2,61,650 Revenue after discounts
Total Cost        ₹1,80,400 Quantity multiplied by cost price
Total Profit        ₹81,250 Revenue minus total cost

8. Dashboard Capabilities
The Streamlit dashboard provides the following features:
- Executive KPI cards displaying revenue, cost, profit, and profit
  margin.
- Interactive Plotly charts for category revenue and regional
  profitability.
- Product-level performance tables.
- A natural-language query interface for business questions.
- SQL query preview for transparency.
- Query result tables for analytical outputs.
- Connection to the deployed Neon PostgreSQL database.

9. Installation and Setup

9.1 Prerequisites
- Python 3.14.2 for the local development environment.
- PostgreSQL database for local development or a Neon PostgreSQL
  project for cloud deployment.
- Git for source code management.
- Ollama for local AI-based SQL generation.
- Required Python packages listed in requirements.txt.

9.2 Create a Virtual Environment
Run the following commands in PowerShell:
python -m venv venv
.\venv\Scripts\Activate.ps1

9.3 Install Dependencies
python -m pip install -r requirements.txt

9.4 Configure Environment and Database
Local Development:
1. Configure the PostgreSQL connection details in the .env file.
2. Create the required database.
3. Execute the SQL commands in database/schema.sql.
4. Verify database connectivity and user permissions.

Cloud Deployment:
1. Create a Neon PostgreSQL project.
2. Configure the required database schema.
3. Add database credentials to Streamlit Community Cloud Secrets.
4. Configure a separate read-only database user for AI query execution.
Never commit .env files, database passwords, or other credentials to
GitHub.

9.5 Install the Local AI Model
For local AI-based SQL generation, install Ollama and pull the required
model:
ollama pull qwen2.5:3b

10. Running the Pipeline and Application

10.1 Start the Prefect Server
Open a PowerShell terminal:
prefect server start
10.2 Execute the ETL Pipeline
Open another PowerShell terminal, activate the virtual environment, and
run:
python main.py
10.3 Launch the Streamlit Dashboard Locally
$env:PYTHONPATH = (Get-Location).Path
streamlit run dashboard/app.py
The application will open in the browser.

10.4 Access the Cloud Deployment
The deployed application is available at:

https://ai-retail-analytics-baa4ujz5wawdikmgpfmvi6.streamlit.app

11. Testing and Verification

11.1 Run Automated Tests
Execute the following command:
python -m pytest tests/ -v
Automated Testing:
The project includes 8 passing automated tests in the tests/
directory.

11.2 End-to-End Verification
The project has been tested across the following areas:
- Data ingestion from supported file formats.
- Data validation and transformation.
- PostgreSQL transactional loading.
- SQLGlot validation and query safety checks.
- Read-only SQL execution.
- Neon database connectivity.
- Streamlit dashboard functionality.
- 15 natural-language business queries tested across local and
  deployed environments.

12. Security, Reliability and Limitations

12.1 Security and Reliability
The project uses the following controls:
- A separate read-only database role for AI-generated analytical
  queries.
- SQL validation before query execution.
- Database statement timeouts.
- Transaction boundaries for data loading.
- Externalized database credentials and application secrets.
- Prefect retries and execution monitoring.
- Structured application logs.

12.2 Current Limitations

- The current sample dataset contains only 10 records.
- Streamlit Cloud cannot directly access Ollama running on the local
  development machine.
- Cloud-based natural-language queries therefore rely on predefined
  fallback SQL rules for supported questions.
- Unseen or ambiguous natural-language questions are not guaranteed to
  produce accurate SQL.
- Automated scheduling cadence and timezone behavior require separate
  production-level verification.

13. Roadmap and Conclusion

13.1 Future Enhancements
Potential future improvements include:
- Integration of larger and more diverse retail datasets.
- Deployment of a cloud-accessible LLM service.
- More extensive natural-language query evaluation and accuracy
  benchmarks.
- User authentication and role-based access control.
- Automated data-quality reports.
- Alerting and notification webhooks.
- Additional business intelligence metrics and visualizations.

13.2 Conclusion
AI_Retail_Analytics combines data engineering, workflow orchestration,
relational database management, AI-assisted SQL generation, and
interactive visualization in a single retail analytics platform.

By integrating Python, PostgreSQL, Neon, Prefect, Ollama, SQLGlot, and
Streamlit, the project demonstrates an end-to-end approach to
transforming raw retail data into structured, accessible, and actionable
business insights.