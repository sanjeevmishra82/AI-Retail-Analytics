# AI-Powered Data Pipeline Orchestration and Natural-Language-to-SQL Analytics Assistant



## 1. Project Overview



This project is an AI-powered retail analytics system that automates data ingestion, validation, transformation, database loading, and analytics.



It uses Prefect for data pipeline orchestration, PostgreSQL for data storage, Ollama with the Qwen 2.5 3B model for natural-language-to-SQL generation, and Streamlit for interactive data visualization.



The system allows users to ask business questions in natural language and retrieve answers from the retail sales database using SQL.



## 2. Objectives



- Automate retail sales data ingestion from multiple file formats.

- Validate data quality before database loading.

- Calculate revenue, cost, profit, and profit margin.

- Store processed data in PostgreSQL.

- Orchestrate pipeline execution using Prefect.

- Generate SQL queries from natural-language questions.

- Validate SQL queries before execution.

- Provide interactive analytics through a Streamlit dashboard.



## 3. Technology Stack



| Component | Technology |

|---|---|

| Programming Language | Python |

| Data Processing | Pandas, NumPy |

| Database | PostgreSQL |

| Database Connectivity | SQLAlchemy, Psycopg2 |

| Pipeline Orchestration | Prefect |

| AI Model | Ollama - Qwen 2.5 3B |

| SQL Validation | SQLGlot |

| Dashboard | Streamlit |

| Data Visualization | Plotly |

| Testing | Pytest |

| Configuration | Python-dotenv |



## 4. System Architecture



The project consists of the following major components:



1. **Data Ingestion:** Reads retail sales data from CSV, Excel, and JSON files.

2. **Data Validation:** Checks missing values, duplicate order IDs, invalid dates, and incorrect numerical values.

3. **Data Transformation:** Calculates total sales, total cost, profit, and profit margin.

4. **Database Loading:** Loads raw and transformed data into PostgreSQL staging and final tables.

5. **Pipeline Orchestration:** Uses Prefect to manage pipeline execution, retries, and monitoring.

6. **AI-to-SQL Assistant:** Converts natural-language questions into SQL queries using a local Ollama model.

7. **SQL Validation and Execution:** Checks generated queries and executes approved read-only queries.

8. **Dashboard:** Displays business metrics, charts, product performance, and AI-generated query results.



## 5. Project Directory Structure



```text
AI_Retail_Analytics/
|
|-- ai_sql/
|   |-- llm_connector.py
|   |-- prompt_template.py
|   |-- sql_generator.py
|   |-- sql_validator.py
|   |-- sql_executor.py
|
|-- dashboard/
|   |-- app.py
|
|-- data/
|   |-- retail_sales.csv
|   |-- retail_sales.json
|   |-- retail_sales.xlsx
|
|-- database/
|   |-- db_connection.py
|   |-- load_data.py
|   |-- schema.sql
|
|-- ingestion/
|   |-- ingest.py
|
|-- orchestration/
|   |-- prefect_flow.py
|   |-- monitoring.py
|
|-- tests/
|
|-- transformation/
|   |-- transform.py
|
|-- validation/
|   |-- validate.py
|
|-- logs/
|
|-- logger_config.py
|-- main.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```



## 6. Data Processing Workflow



The pipeline follows these steps:



**Step 1 - Ingestion**



Retail sales records are read from CSV, Excel, or JSON files.



**Step 2 - Validation**



The system checks data for missing values, duplicate order IDs, invalid dates, negative quantities, and invalid prices or discounts.



**Step 3 - Transformation**



The system calculates:



- Total Sales = (Quantity * Unit Price) - Discount

- Total Cost = Quantity * Cost Price

- Profit = Total Sales - Total Cost

- Profit Margin = (Profit / Total Sales) * 100



For zero total sales, profit margin is left undefined.



**Step 4 - Database Loading**



Validated raw data is loaded into the staging table, while transformed data is stored in the final retail sales table.



**Step 5 - Orchestration**



Prefect manages execution, retries, and pipeline monitoring.



## 7. AI-Powered Natural-Language-to-SQL



The AI assistant allows users to ask questions such as:



- Show total revenue.

- Show total profit.

- Show average profit.

- Which product has the maximum profit?

- Show total profit by region.

- Show total profit by category.



The local Qwen 2.5 3B model generates SQL queries through Ollama.



SQLGlot validates the generated query before execution. The query execution layer also uses a read-only database connection and a statement timeout.



If AI-generated SQL fails validation or intent checks, the system can attempt an approved fallback query.



## 8. Dashboard Features



The Streamlit dashboard provides:



- Total revenue and profit metrics.

- Profitability and sales visualizations.

- Category-wise revenue analysis.

- Region-wise profit analysis.

- Product performance table.

- Natural-language analytics interface.

- Generated SQL display and query results.



## 9. Database Results



The current sample dataset contains 10 retail sales records.



Verified results:



| Metric | Result |

|---|---:|

| Total Records | 10 |

| Total Revenue | ₹2,61,650 |

| Total Cost | ₹1,80,400 |

| Total Profit | ₹81,250 |



These values are based on the current sample dataset.



## 10. Installation and Setup



### Prerequisites



- Python 3.14.2

- PostgreSQL

- Ollama

- Git (optional)



**Step 1 - Prepare Project Directory**



Open PowerShell in the project directory.



**Step 2 - Create Virtual Environment**



```powershell

python -m venv venv

```



Activate it:



```powershell

.\venv\Scripts\Activate.ps1

```



**Step 3 - Install Dependencies**



```powershell

python -m pip install -r requirements.txt

```



**Step 4 - Configure PostgreSQL**



1. Create a PostgreSQL database named `retail_analytics`.

2. Configure the database connection using the project's `.env` file.

3. Execute `database/schema.sql` against the database.

4. Ensure the database roles and permissions required by the application are configured.



Do not upload `.env` or database credentials to GitHub.



**Step 5 - Configure Ollama**



Install Ollama and download the required model:



```powershell

ollama pull qwen2.5:3b

```



Ensure Ollama is running before using the AI analytics functionality.



## 11. Running the Project



### Run the Data Pipeline



Start the Prefect server in a separate PowerShell terminal:



```powershell

prefect server start

```



Keep the server running.



Open another PowerShell terminal, navigate to the project directory, and activate the virtual environment.



Run:



```powershell

python main.py

```



### Run the Streamlit Dashboard



Open another terminal and activate the virtual environment.



From the project root, execute:



```powershell

$env:PYTHONPATH = (Get-Location).Path

streamlit run dashboard/app.py

```



## 12. Testing



Run the automated test suite:



```powershell

python -m pytest tests/ -v

```



The current automated test suite contains 8 passing tests.



Additional manual tests have been performed for data ingestion, transformation, database loading, SQL validation, AI query generation, and dashboard functionality.



## 13. Security and Reliability



- Data validation is performed before database loading.

- Database updates are performed within a transaction.

- SQL validation restricts the permitted query operations.

- AI analytics uses a read-only database connection.

- SQL statement execution has a configured timeout.

- Prefect supports automatic retries for pipeline tasks.

- Application logs and pipeline monitoring records are maintained.



## 14. Limitations



- The current retail dataset is a small sample dataset.

- AI query generation has been tested with selected business questions; arbitrary questions are not guaranteed to work.

- The AI model runs locally through Ollama.

- Automatic scheduled pipeline execution and its configured timezone require separate operational verification.

- The dashboard currently uses the available sample retail dataset.



## 15. Future Enhancements



- Support larger retail datasets.

- Add more advanced business intelligence metrics.

- Improve natural-language understanding.

- Add user authentication and role-based dashboard access.

- Introduce automated data quality reports.

- Improve pipeline monitoring and alert notifications.

- Deploy the application to a cloud environment.



## 16. Conclusion



The project demonstrates an integrated retail analytics workflow combining automated data processing, database management, pipeline orchestration, AI-powered SQL generation, and interactive visualization.



It provides a foundation for exploring how AI and data engineering technologies can simplify retail business analytics.
