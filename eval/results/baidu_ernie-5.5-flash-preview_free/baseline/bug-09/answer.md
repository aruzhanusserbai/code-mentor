The bug is in `src/main/java/com/shopflow/orders/order/OrderService.java`.

Cause: the currency check uses reference comparison instead of value comparison.

```java
if (product.getCurrency() != order.getCurrency()) {
    throw new InvalidOrderException("All products in an order must have the same currency");
}
```

`getCurrency()` returns a `String`, and `!=` on String objects compares object identity (references), not the character content. Each product's currency is loaded as a separate `String` instance from the database via JPA, so even when both are `"KZT"` they are different objects. The `!=` therefore evaluates to `true` and throws `InvalidOrderException`, which `GlobalExceptionHandler` maps to a `400`.

Why single-product orders work: `subList(1, size)` is empty when there's only one item, so the loop body (and the faulty check) never runs.

The fix is to compare by value:

```java
if (!product.getCurrency().equals(order.getCurrency())) {
    throw new InvalidOrderException("All products in an order must have the same currency");
}
```

This satisfies both acceptance criteria: same-currency items pass and yield `201`, while genuinely mixed currencies (e.g., a KZT product with product 6 in USD) still fail the check and return `400`.