
import os
import json
import subprocess
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("DATA_GOV_API_KEY")
RESOURCE_ID = "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69"

PROJECT_DIR = Path(__file__).resolve().parent
RAW_FOLDER = PROJECT_DIR / "data" / "raw"
RAW_FOLDER.mkdir(parents=True, exist_ok=True)


def fetch_aqi():

    if not API_KEY:
        raise RuntimeError("DATA_GOV_API_KEY is missing")

    url = "https://api.data.gov.in/resource/" + RESOURCE_ID
    params = {
        "api-key": API_KEY,
        "format": "json",
        "limit": 100
    }

    print("Fetching official CPCB air quality data...")

    try:
        try:
            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            data = response.json()

        except requests.RequestException:
            print("Requests failed. Trying curl fallback...")

            curl_command = "curl.exe" if os.name == "nt" else "curl"

            result = subprocess.run(
                [
                    curl_command,
                    "-sS",
                    "--fail",
                    "--connect-timeout", "15",
                    "--max-time", "60",
                    requests.Request("GET", url, params=params).prepare().url
                ],
                capture_output=True,
                text=True,
                check=True
            )

            data = json.loads(result.stdout)

        records = data.get("records", [])

        if not records:
            raise RuntimeError("API returned no records")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = RAW_FOLDER / f"aqi_{timestamp}.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print("Fetch successful!")
        print("Records received:", len(records))
        print("Saved to:", output_file)

    except Exception as e:
        raise RuntimeError("AQI fetching failed: " + str(e))


if __name__ == "__main__":
    fetch_aqi()
