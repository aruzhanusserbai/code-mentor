The bug is in `src/main/java/com/shopflow/orders/order/OrderService.java`, in the currency validation inside the `create` method's loop over the remaining items:

```java
Product product = findProduct(itemRequest.getProductId());
if (!firstProduct.getCurrency().equals(order.getCurrency())) {
    throw new InvalidOrderException("All products in an order must have the same currency");
}
```

Cause: the condition compares `firstProduct.getCurrency()` against `order.getCurrency()`, but those two values are always identical. A few lines earlier the code does:

```java
order.setCurrency(firstProduct.getCurrency());
```

So `order.getCurrency()` *is* `firstProduct.getCurrency()`. The expression `!firstProduct.getCurrency().equals(order.getCurrency())` is therefore always `false`, the exception is never thrown, and any mixed-currency order passes through.

The check should compare the *current* product's currency (`product.getCurrency()`) against the order's currency, not the first product against itself:

```java
if (!product.getCurrency().equals(order.getCurrency())) {
    throw new InvalidOrderException("All products in an order must have the same currency");
}
```

This matches the test output: for `[product 1 (KZT), product 6 (USD)]` the loop checks `"KZT".equals("KZT")` → no throw → `201` with currency KZT; reversing the order makes it compare `"USD".equals("USD")` → no throw → `201` with USD. With the fix, the second product's currency would be compared against the order currency and correctly produce a `400` via the existing `InvalidOrderException` → `GlobalExceptionHandler` path.

Want me to apply the one-line fix?