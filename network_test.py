
import requests
from prefect import flow, task

@task
def test_connection(url):
    print("Testing:", url)

    try:
        response = requests.get(url, timeout=20)
        print("HTTP status:", response.status_code)
        print("Connection successful")

    except Exception as e:
        print("Connection failed:", type(e).__name__, str(e))


@flow(name="IndiaDataPulse Network Test", log_prints=True)
def network_test():
    test_connection("https://www.google.com")
    test_connection("https://api.data.gov.in")


if __name__ == "__main__":
    network_test()
