# Ticket 11 — Order list shows the same order several times

**Type:** bug · **Reported by:** back office

## Description

In the order list some orders appear two or three times. It looks like orders with several products are affected.

## Steps to reproduce

```bash
curl -i http://localhost:8080/orders
```

## Acceptance criteria

- Every order appears in `GET /orders` exactly once, ordered by `id`.
