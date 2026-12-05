"""Eval bug 08: GET /orders/{id} with a non-numeric id must return 400."""

import requests

from helpers import assert_error_body
from shop import TIMEOUT_SECONDS


def test_non_numeric_id_returns_400(base_url: str) -> None:
    response = requests.get(f"{base_url}/orders/abc", timeout=TIMEOUT_SECONDS)

    assert_error_body(response, 400)


def test_decimal_id_returns_400(base_url: str) -> None:
    response = requests.get(f"{base_url}/orders/1.5", timeout=TIMEOUT_SECONDS)

    assert_error_body(response, 400)
