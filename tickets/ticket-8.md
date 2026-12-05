# Ticket 8 — Non-numeric order id returns 500

**Type:** bug · **Reported by:** QA

## Description

`GET /orders/abc` returns **500 Internal Server Error**, and the error monitoring gets an alert every time a crawler hits such a URL.

## Steps to reproduce

```bash
curl -i http://localhost:8080/orders/abc
```

## Acceptance criteria

- Non-numeric `id` → `400` in the standard error format.
- Numeric ids work as before.
