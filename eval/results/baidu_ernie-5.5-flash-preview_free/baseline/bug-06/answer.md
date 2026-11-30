**File:** `src/main/java/com/shopflow/orders/order/OrderController.java`

**Cause:** The `POST /orders` handler:

```java
@PostMapping
public OrderResponse create(@Valid @RequestBody CreateOrderRequest request) {
    return orderService.create(request);
}
```

returns a plain `OrderResponse` body without declaring a `201 Created` HTTP status. In Spring MVC, when a controller method returns a normal object from an `@RestController` method, the default HTTP status is **200 OK**.

The `"status":"CREATED"` value inside the JSON response is just the order’s domain status, not the HTTP response status.

**Fix:** Add a response status annotation:

```java
@PostMapping
@ResponseStatus(HttpStatus.CREATED)
public OrderResponse create(@Valid @RequestBody CreateOrderRequest request) {
    return orderService.create(request);
}
```

or return `ResponseEntity<OrderResponse>` with `ResponseEntity.status(HttpStatus.CREATED).body(...)`.