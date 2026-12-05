# Ticket 16 — Concurrent orders can oversell a product

**Type:** bug · **Reported by:** warehouse team

## Description

When many customers order the last units of a popular product at almost the same time, the warehouse ends up with more sold units than the product ever had in stock. The API never returns an error for these orders — they are all accepted.

## Steps to reproduce

1. Note a product's `stock` from `GET /products`.
2. Send several `POST /orders` requests for that product at the same time (for example with a small script firing requests in parallel), enough that their combined quantity exceeds the stock.
3. Check `GET /products` again: the final `stock` does not match `initial stock - total quantity actually sold` (orders that got a `201`).

## Acceptance criteria

- However requests for the same product arrive, the number of accepted orders never lets the total sold exceed the product's stock.
- After all requests finish, `stock` is exactly `initial stock - sum of quantities from accepted orders` — no units are "lost" or double-counted.
