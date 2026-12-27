from prefect import flow, task
from logger_config import logger
from orchestration.monitoring import record_monitoring

from datetime import datetime
from time import perf_counter
from uuid import uuid4


@task
def simulate_failure():

    logger.info("Starting failure test...")

    raise ValueError("Simulated pipeline failure")


@flow(name="Pipeline Failure Test")
def failure_flow():

    run_id = str(uuid4())

    start_time = datetime.now().astimezone().isoformat()
    start_clock = perf_counter()

    status = "FAILED"
    records = 0
    error = ""

    try:

        simulate_failure()

        status = "SUCCESS"

    except Exception as e:

        error = str(e)

        logger.exception("Failure test detected an error!")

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
    failure_flow()