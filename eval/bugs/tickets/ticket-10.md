# Ticket 10 — Orders with mixed currencies are accepted

**Type:** bug · **Reported by:** finance team

## Description

We found orders that contain both KZT and USD products. The total of such an order makes no sense. CONTRACT.md says one order has one currency.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 1}, {"productId": 6, "quantity": 1}]}'
```

## Acceptance criteria

- Products with different currencies in one order → `400` in the standard error format.
- Orders in one currency are still created with `201`.
