## The bug

`src/main/java/com/shopflow/orders/order/dto/CreateOrderRequest.java`

The `items` field is annotated with `@Valid` but has no `@NotNull`/`@NotEmpty`:

```java
@Valid
private List<OrderItemRequest> items;
```

`@Valid` only cascades validation to the *elements* of the collection. It does not constrain the field itself, so a `null` list and an empty list both pass validation untouched. The controller's `@Valid @RequestBody` therefore never raises `MethodArgumentNotValidException`, and the request reaches `OrderService.create()`.

## Why it becomes a 500

`OrderService.create()` unconditionally inspects the first element:

```java
OrderItemRequest firstItem = request.getItems().get(0);
```

- `"items": []` → `IndexOutOfBoundsException: Index 0 out of bounds for length 0`
- `{}` (items is `null`) → `NullPointerException: Cannot invoke "java.util.List.get(int)" ...`

Both exceptions match the two log lines you pasted, in the same order the tests ran. `GlobalExceptionHandler` has no handler for either, so the catch-all `handleUnexpected(Exception)` turns them into `500 {"status":500,"error":"Internal server error"}` — and logs them at ERROR, which is what floods your monitoring.

## The fix

Add a constraint that rejects both `null` and empty, keeping `@Valid` for the per-item checks:

```java
import jakarta.validation.constraints.NotEmpty;

@NotEmpty
@Valid
private List<OrderItemRequest> items;
```

`@NotEmpty` covers the missing-`items` case as well, so one annotation satisfies all three acceptance criteria: constraint violation → `MethodArgumentNotValidException` → `400` with `items: must not be empty` in the existing `ErrorResponse` format, while valid orders still return `201`.

A service-level guard throwing `InvalidOrderException("...")` would also produce a 400, since that exception is already mapped, but you'd lose the field-level error format and the fix wouldn't generalize to other request DTOs.

Want me to create the `ticket-1-empty-cart` branch and apply the change?