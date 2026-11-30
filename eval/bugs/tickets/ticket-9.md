# Ticket 9 — Orders with several products are rejected

**Type:** bug · **Reported by:** support

## Description

Customers cannot order two different products together: the service answers **400** "All products in an order must have the same currency", although all products cost KZT. Orders with one product work.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 1}, {"productId": 2, "quantity": 1}]}'
```

## Acceptance criteria

- Different products with the same currency → `201`.
- Mixed currencies are still rejected with `400`.
