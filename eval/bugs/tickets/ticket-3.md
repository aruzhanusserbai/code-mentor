# Ticket 3 — Orders with zero or negative quantity are accepted

**Type:** bug · **Reported by:** QA

## Description

An order line with `"quantity": 0` or `"quantity": -1` is accepted with **201 Created**. With a negative quantity the order even gets a negative total.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 0}]}'
```

## Acceptance criteria

- `quantity` below 1 → `400` in the standard error format.
- Valid orders are still created with `201`.
