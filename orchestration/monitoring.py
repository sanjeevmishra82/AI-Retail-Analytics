import csv
from pathlib import Path

MONITORING_FILE = Path("logs/pipeline_monitoring.csv")


def record_monitoring(run_id, start_time, end_time,
                      duration, status, records, error=""):

    MONITORING_FILE.parent.mkdir(exist_ok=True)

    file_exists = MONITORING_FILE.exists()

    with open(MONITORING_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "run_id",
                "start_time",
                "end_time",
                "duration_seconds",
                "status",
                "records_processed",
                "error"
            ])

        writer.writerow([
            run_id,
            start_time,
            end_time,
            round(duration, 2),
            status,
            records,
            error
        ])

    print("Monitoring information saved successfully!")