# Ticket 5 — Unknown order id returns an empty 200

**Type:** bug · **Reported by:** mobile team

## Description

Opening an order that does not exist returns **200 OK** with an empty body. The app then crashes while parsing the response.

## Steps to reproduce

```bash
curl -i http://localhost:8080/orders/999999
```

## Acceptance criteria

- `GET /orders/{id}` for an order that does not exist → `404` in the standard error format.
- Existing orders are still returned with `200`.
