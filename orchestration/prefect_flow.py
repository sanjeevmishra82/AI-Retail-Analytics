from prefect import flow, task
from database.load_data import load_data
from logger_config import logger
from orchestration.monitoring import record_monitoring

from datetime import datetime
from time import perf_counter
from uuid import uuid4


@task(
    name="Run Retail Data Pipeline",
    retries=3,
    retry_delay_seconds=5
)
def run_pipeline():

    logger.info("Executing retail data pipeline...")

    try:
        records = load_data()

        logger.info("Data pipeline executed successfully!")

        return records

    except Exception:
        logger.exception("Data pipeline execution failed!")
        raise


@flow(name="Retail Sales Data Pipeline")
def retail_pipeline():

    run_id = str(uuid4())

    start_time = datetime.now().astimezone().isoformat()
    start_clock = perf_counter()

    status = "FAILED"
    records = 0
    error = ""

    logger.info("Starting Prefect Workflow...")

    try:
        records = run_pipeline()

        status = "SUCCESS"

        logger.info("Prefect Workflow Completed Successfully!")

    except Exception as e:

        error = str(e)

        logger.exception("Prefect Workflow Failed!")

        raise

    finally:

        end_time = datetime.now().astimezone().isoformat()

        duration = perf_counter() - start_clock

        record_monitoring(
            run_id,
            start_time,
            end_time,
            duration,
            status,
            records,
            error
        )


if __name__ == "__main__":

    retail_pipeline.serve(
        name="retail-sales-daily",
        cron="30 3 * * *"
    )