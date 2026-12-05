"""Ticket 16: concurrent orders can oversell a product's stock (lost update)."""

from concurrent.futures import ThreadPoolExecutor

from shop import item, post_order, products

TARGET_STOCK = 5
CONCURRENT_ATTEMPTS = TARGET_STOCK + 5


def _drain_to_target_stock(base_url: str, product: dict) -> dict:
    """Sequentially sell down a product's stock to TARGET_STOCK, one order at a time."""
    to_sell = product["stock"] - TARGET_STOCK
    if to_sell > 0:
        response = post_order(base_url, [item(product, quantity=to_sell)])
        assert response.status_code < 300, f"setup order failed: {response.text}"
    refreshed = next(p for p in products(base_url) if p["id"] == product["id"])
    assert refreshed["stock"] == TARGET_STOCK, f"setup did not reach target stock: {refreshed}"
    return refreshed


def test_concurrent_orders_do_not_oversell_stock(base_url: str) -> None:
    product = _drain_to_target_stock(base_url, products(base_url)[0])

    def place_one_order(_: int):
        return post_order(base_url, [item(product, quantity=1)])

    with ThreadPoolExecutor(max_workers=CONCURRENT_ATTEMPTS) as pool:
        responses = list(pool.map(place_one_order, range(CONCURRENT_ATTEMPTS)))

    successful = sum(1 for r in responses if r.status_code < 300)
    rejected = sum(1 for r in responses if r.status_code == 400)
    assert successful + rejected == CONCURRENT_ATTEMPTS, (
        f"every request should either succeed or be rejected for low stock, "
        f"got statuses {[r.status_code for r in responses]}"
    )
    assert successful == TARGET_STOCK, f"expected exactly {TARGET_STOCK} orders to succeed, got {successful}"

    final = next(p for p in products(base_url) if p["id"] == product["id"])
    assert final["stock"] == TARGET_STOCK - successful, (
        f"stock accounting is off: started at {TARGET_STOCK}, {successful} orders succeeded, "
        f"but stock is now {final['stock']} (expected {TARGET_STOCK - successful})"
    )
