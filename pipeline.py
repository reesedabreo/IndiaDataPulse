
import subprocess
import sys
from pathlib import Path

from prefect import flow, task

PROJECT_DIR = Path(__file__).resolve().parent


@task(name="Fetch CPCB Air Quality Data", retries=3, retry_delay_seconds=60)
def fetch_data():
    print("Fetching official CPCB air quality data...")

    result = subprocess.run(
        [sys.executable, "fetch_aqi.py"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("CPCB data fetching failed")


@task(name="Clean and Transform Data", retries=2, retry_delay_seconds=30)
def clean_data():
    print("Cleaning and transforming air quality data...")

    result = subprocess.run(
        [sys.executable, "clean_data.py"],
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("Data cleaning failed")


@flow(name="IndiaDataPulse Pipeline", log_prints=True)
def india_datapulse():
    fetch_data()
    clean_data()


if __name__ == "__main__":
    if "--run-once" in sys.argv:
        india_datapulse()
    else:
        india_datapulse.serve(
            name="indiadatapulse-hourly",
            cron="0 * * * *"
        )
