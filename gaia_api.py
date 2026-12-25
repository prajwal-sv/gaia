import requests

from config import API_URL


def get_questions():
    response = requests.get(f"{API_URL}/questions", timeout=40)
    response.raise_for_status()
    return response.json()


def submit_answers(username, agent_code, answers):
    response = requests.post(
        f"{API_URL}/submit",
        json={"username": username, "agent_code": agent_code, "answers": answers},
        timeout=90,
    )
    response.raise_for_status()
    return response.json()
