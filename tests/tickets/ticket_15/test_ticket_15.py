"""Eval bug 15: the service starts and serves the product catalogue."""

import requests

from shop import TIMEOUT_SECONDS, products


def test_health_is_up(base_url: str) -> None:
    response = requests.get(f"{base_url}/actuator/health", timeout=TIMEOUT_SECONDS)

    assert response.status_code == 200
    assert response.json()["status"] == "UP"


def test_products_are_listed(base_url: str) -> None:
    assert products(base_url), "expected a non-empty product list"
