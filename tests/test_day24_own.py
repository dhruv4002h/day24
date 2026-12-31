"""Regression checks for the Docker network settings used by the two services."""
from pathlib import Path

import yaml


def test_api_listens_on_a_container_reachable_interface():
    dockerfile = Path("Dockerfile").read_text(encoding="utf-8")
    assert '"0.0.0.0"' in dockerfile


def test_dashboard_uses_the_api_service_address():
    compose = yaml.safe_load(Path("docker-compose.yml").read_text(encoding="utf-8"))
    dashboard_env = compose["services"]["dashboard"]["environment"]
    assert dashboard_env["STORE_API_URL"] == "http://api:8000"
