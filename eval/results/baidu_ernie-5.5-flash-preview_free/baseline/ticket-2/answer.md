**File:** `src/main/java/com/shopflow/orders/order/OrderService.java` — in `OrderService.create()`:

```java
BigDecimal lineTotal = product.getPrice().multiply(BigDecimal.valueOf(itemRequest.getQuantity()));
total.add(lineTotal);   // <-- result thrown away
```

**Cause:** `BigDecimal` is immutable. `add()` returns a *new* value and leaves the receiver unchanged, so the return value being ignored means `total` never changes after being initialised from the first line item. `total` therefore stays equal to the first item's `unitPrice * quantity`.

That matches every failure exactly:

- 2 items → `2 * 32000 = 64000` (reported 64000 vs expected 72500/76990)
- 3 items, and same product on two lines → `32000`, the first line only
- Single-item orders never enter the loop, so they stay correct
- No exceptions are thrown and no ERROR lines are logged, consistent with a silently discarded value

The wrong `total` is persisted via `order.setTotal(total)` and `orderRepository.save(order)`, which is why `GET /orders/{id}` returns the same wrong number — no separate bug in the read path or in `OrderResponse`.

**Fix:** assign the result.

```java
total = total.add(lineTotal);
```

A slightly more robust alternative is to accumulate the lines first and compute the total in one pass at the end, so the total can't drift from `items`:

```java
for (OrderItemRequest itemRequest : request.getItems()) { /* build items + currency check */ }
order.setTotal(items.stream()
        .map(i -> i.getUnitPrice().multiply(BigDecimal.valueOf(i.getQuantity())))
        .reduce(BigDecimal.ZERO, BigDecimal::add));
```

Both satisfy the ticket's acceptance criteria, including two lines of the same product. Tell me if you want me to apply the change on a `ticket-2-order-total` branch and run the ticket 2 tests.