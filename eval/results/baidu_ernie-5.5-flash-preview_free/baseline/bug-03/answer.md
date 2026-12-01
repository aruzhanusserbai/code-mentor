The bug is in `src/main/java/com/shopflow/orders/order/dto/CreateOrderRequest.java`.

Cause: the `items` field is missing the `@Valid` annotation.

```java
@NotEmpty
private List<OrderItemRequest> items;   // <-- no @Valid
```

Spring's `@Valid` on the controller method argument (`create(@Valid @RequestBody CreateOrderRequest request)`) only validates the constraints on the top-level `CreateOrderRequest` object itself — here that's just `@NotEmpty` on `items`. Jakarta Bean Validation does not automatically descend into the elements of a collection field. To make it cascade into each `OrderItemRequest`, the field must also be annotated with `@Valid`:

```java
@NotEmpty
@Valid
private List<OrderItemRequest> items;
```

Without that cascade, the `@NotNull @Min(1)` constraints on `OrderItemRequest.quantity` are never evaluated. So `quantity: 0` and `quantity: -1` pass validation, the service computes `total = price × quantity` (0 or negative), and the request returns 201.

Once `@Valid` is added, an out-of-range quantity produces a `MethodArgumentNotValidException`, which the existing `GlobalExceptionHandler.handleValidation` already maps to a 400 with the standard `{"status":400,"error":"items[0].quantity: ..."}` body — satisfying both acceptance criteria, while valid orders still return 201.

One related note (not the cause of this ticket): `OrderService.create` has no server-side quantity check, so it relies entirely on bean validation. The `@Valid` fix is the correct, minimal change here since the controller is already wired to validate the request body.