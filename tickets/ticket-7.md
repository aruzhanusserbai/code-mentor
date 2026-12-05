# Ticket 7 — Order with an unknown product returns 404

**Type:** bug · **Reported by:** frontend team

## Description

An order that refers to a product that does not exist returns **404 Not Found**. The frontend shows "page not found" instead of a validation message.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 99999, "quantity": 1}]}'
```

## Acceptance criteria

- Unknown `productId` in an order → `400` in the standard error format, as in CONTRACT.md.
