
import requests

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