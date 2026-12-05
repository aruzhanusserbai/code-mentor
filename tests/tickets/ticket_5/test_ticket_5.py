"""Eval bug 05: GET /orders/{id} for a missing order must return 404."""

import requests

from helpers import assert_error_body
from shop import TIMEOUT_SECONDS, list_orders


def test_missing_order_returns_404(base_url: str) -> None:
    missing_id = max((order["id"] for order in list_orders(base_url)), default=0) + 1000

    response = requests.get(f"{base_url}/orders/{missing_id}", timeout=TIMEOUT_SECONDS)

    assert_error_body(response, 404)
