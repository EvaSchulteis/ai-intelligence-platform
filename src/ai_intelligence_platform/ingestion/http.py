import requests
import time
from collections.abc import Callable


def get_source_response(
        url: str, 
        max_retries: int, 
        retry_delay_seconds: int, 
        should_retry: Callable, 
        params: dict | None = None, 
        headers: dict | None = None,
    ) -> dict:
    

    for attempt in range(max_retries):
        try:
            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as error:
            if should_retry(error) and attempt < max_retries - 1:
                print(f"Attempt {attempt + 1} failed")
                time.sleep(retry_delay_seconds)
                print("Retrying...")
            else:
                raise error

