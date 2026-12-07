
import requests
import json

from utils.config import (
    API_BASE_URL,
    RESEARCH_ENDPOINT,
)

class APIService:

    @staticmethod
    def check_backend():
        try:
            response = requests.get(
                f"{API_BASE_URL}/health",
                timeout=10,
            )
            response.raise_for_status()
            return True, response.json()

        except requests.RequestException as error:
            return False, str(error)

    @staticmethod
    def run_research(question):
        try:
            response = requests.post(
                RESEARCH_ENDPOINT,
                json={"question": question},
                timeout=600,
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as error:
            raise RuntimeError(
                f"Research API request failed: {error}"
            ) from error

    @staticmethod
    def run_research_stream(question, on_progress):
        stream_url = f"{API_BASE_URL}/api/research/run/stream"

        try:
            with requests.post(
                stream_url,
                json={"question": question},
                stream=True,
                timeout=(10, None),
            ) as response:

                response.raise_for_status()

                for raw_line in response.iter_lines():
                    if not raw_line:
                        continue

                    if isinstance(raw_line, bytes):
                        line = raw_line.decode("utf-8")
                    else:
                        line = raw_line

                    if not line.startswith("data: "):
                        continue

                    event = json.loads(line[6:])

                    if event.get("type") == "progress":
                        on_progress(event)

                    elif event.get("type") == "complete":
                        return event["result"]

                    elif event.get("type") == "error":
                        raise RuntimeError(
                            event.get(
                                "message",
                                "Research execution failed."
                            )
                        )

            raise RuntimeError(
                "Research stream ended without returning a final result."
            )

        except requests.RequestException as error:
            raise RuntimeError(
                f"Research API request failed: {error}"
            ) from error

    @staticmethod
    def list_research_history(limit=20, offset=0):
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/research/history",
                params={
                    "limit": limit,
                    "offset": offset,
                },
                timeout=30,
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as error:
            raise RuntimeError(
                f"History listing API request failed: {error}"
            ) from error

    @staticmethod
    def get_research_history(run_id):
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/research/history/{run_id}",
                timeout=30,
            )

            response.raise_for_status()
            return response.json()

        except requests.RequestException as error:
            raise RuntimeError(
                f"History API request failed: {error}"
            ) from error


api_service = APIService()