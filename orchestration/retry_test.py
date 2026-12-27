from prefect import flow, task
from logger_config import logger

attempt_count = 0


@task(retries=3, retry_delay_seconds=2)
def test_retry():

    global attempt_count
    attempt_count += 1

    logger.info(f"Attempt number: {attempt_count}")

    if attempt_count < 3:
        logger.warning("Simulated failure! Retrying...")
        raise ValueError("Temporary connection failure")

    logger.info("Task successful on third attempt!")


@flow(name="Retry Mechanism Test")
def retry_flow():

    test_retry()


if __name__ == "__main__":
    retry_flow()