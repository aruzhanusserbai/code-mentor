# Ticket 13 — Rejected orders appear in the order list

**Type:** bug · **Reported by:** finance team

## Description

An order whose second line asks for more units than are in stock is correctly rejected with **400**, but it still shows up in `GET /orders`, with only the first line saved. Finance counts these phantom orders.

## Steps to reproduce

```bash
curl -i -X POST http://localhost:8080/orders \
     -H "Content-Type: application/json" \
     -d '{"items": [{"productId": 1, "quantity": 1}, {"productId": 1, "quantity": 999999999}]}'
```

## Acceptance criteria

- A rejected order (`400`) is not saved at all: `GET /orders` does not change.
