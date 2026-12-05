# Ticket 12 — Order list is in the wrong order

**Type:** bug · **Reported by:** back office

## Description

`GET /orders` returns the newest orders first. Our reports read the list as documented (by `id`, oldest first) and now show the wrong orders.

## Steps to reproduce

```bash
curl -i http://localhost:8080/orders
```

## Acceptance criteria

- `GET /orders` is ordered by `id` ascending, as in CONTRACT.md.
