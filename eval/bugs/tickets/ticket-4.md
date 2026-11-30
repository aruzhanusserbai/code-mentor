# Ticket 4 — Order line without quantity returns 500

**Type:** bug · **Reported by:** frontend team

## Description

When the frontend forgets the `quantity` field of an order line, the service answers **500 Internal Server Error**.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1}]}'
```

## Acceptance criteria

- Missing or `null` `quantity` → `400` in the standard error format.
- Valid orders are still created with `201`.
