# Ticket 14 — Every order is rejected with 400

**Type:** bug · **Reported by:** frontend team

## Description

After the last deploy every `POST /orders` returns **400**, even requests that worked yesterday. `GET /products` still works. Field names in the order responses look different too.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 1}]}'
```

## Acceptance criteria

- Valid orders → `201`.
- Request and response field names match CONTRACT.md.
