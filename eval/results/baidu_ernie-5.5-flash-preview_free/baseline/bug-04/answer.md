## The bug

**File:** `src/main/java/com/shopflow/orders/order/dto/OrderItemRequest.java`

The `quantity` field is missing the `@NotNull` constraint:

```java
@NotNull
private Long productId;

@Min(1)          // <-- only this constraint, no @NotNull
private Integer quantity;
```

## Cause

Bean Validation's `@Min` treats `null` as valid — a null value means "absent," so the constraint is skipped rather than violated. Only `@NotNull` rejects null. Since `quantity` has just `@Min(1)` and no `@NotNull`, a missing/null `quantity` passes validation, and the request reaches the service layer.

In `OrderService.create(...)`, this line then runs:

```java
BigDecimal total = firstProduct.getPrice().multiply(BigDecimal.valueOf(firstItem.getQuantity()));
```

`BigDecimal.valueOf(...)` expects a primitive `long`, so `firstItem.getQuantity()` is auto-unboxed. Unboxing a null `Integer` throws the `NullPointerException` seen in the log:

```
NullPointerException: Cannot invoke "java.lang.Integer.intValue()" because the return value of "...OrderItemRequest.getQuantity()" is null
```

No exception handler matches a `NullPointerException`, so the catch-all `handleUnexpected(Exception)` in `GlobalExceptionHandler` turns it into a **500**.

## Fix

Add `@NotNull` to the field so validation rejects it with a 400 before the service runs:

```java
@NotNull
@Min(1)
private Integer quantity;
```

This produces a `MethodArgumentNotValidException`, which `GlobalExceptionHandler` already maps to `400` in the standard error format. Valid orders are unaffected and still return `201`.

Want me to apply this change?