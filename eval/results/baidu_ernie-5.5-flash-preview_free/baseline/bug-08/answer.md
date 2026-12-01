**File:** `src/main/java/com/shopflow/orders/order/OrderController.java`

**Cause:** The endpoint binds `id` as a `String` and manually parses it:

```java
@GetMapping("/{id}")
public OrderResponse getById(@PathVariable String id) {
    return orderService.getById(Long.parseLong(id));
}
```

For `abc` or `1.5`, `Long.parseLong(id)` throws `NumberFormatException` inside the controller. This is not a `MethodArgumentTypeMismatchException`—that only occurs when Spring fails to convert the path variable during binding—so the existing type-mismatch handler is not invoked. The exception falls through to the generic `@ExceptionHandler(Exception.class)`, which returns HTTP 500.

**Fix:** Bind the path variable directly as `Long`:

```java
@GetMapping("/{id}")
public OrderResponse getById(@PathVariable Long id) {
    return orderService.getById(id);
}
```

Then invalid ids such as `abc` and `1.5` trigger `MethodArgumentTypeMismatchException`, which the existing `GlobalExceptionHandler.handleTypeMismatch` maps to HTTP 400.