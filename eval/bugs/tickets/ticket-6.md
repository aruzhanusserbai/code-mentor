# Ticket 6 — Creating an order returns 200 instead of 201

**Type:** bug · **Reported by:** integration partner

## Description

Our partner's client checks for **201 Created** after `POST /orders` and now treats every order as failed: the service answers **200 OK**.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 1}]}'
```

## Acceptance criteria

- A created order → `201 Created` with the order in the body.
