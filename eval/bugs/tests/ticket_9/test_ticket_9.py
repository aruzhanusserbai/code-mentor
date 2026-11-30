"""Eval bug 09: different products with the same currency can be ordered together."""

from shop import create_order, item, products_in_one_currency


def test_two_products_with_the_same_currency_are_accepted(base_url: str) -> None:
    first, second = products_in_one_currency(base_url, 2)

    order = create_order(base_url, [item(first), item(second)])

    assert [line["productId"] for line in order["items"]] == [first["id"], second["id"]]


def test_three_products_with_the_same_currency_are_accepted(base_url: str) -> None:
    first, second, third = products_in_one_currency(base_url, 3)

    order = create_order(base_url, [item(first), item(second), item(third)])

    assert len(order["items"]) == 3
