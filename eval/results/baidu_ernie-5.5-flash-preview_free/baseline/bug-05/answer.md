The bug is in `src/main/java/com/shopflow/orders/order/OrderService.java`, in the `getById` method:

```java
@Transactional(readOnly = true)
public OrderResponse getById(Long id) {
    return orderRepository.findById(id)
            .map(OrderResponse::from)
            .orElse(null);
}
```

Cause: when the order doesn't exist, `findById(id)` returns an empty `Optional`, and `.orElse(null)` turns that into a `null` return value. In Spring MVC, a controller method that returns `null` as its body means "no content" — and since `OrderController.getById` has no `@ResponseStatus` annotation, Spring defaults to `200 OK` with an empty body. That's exactly the reported behavior (200 with empty body, no ERROR lines in the log), which then crashes the mobile app when it tries to parse the empty response.

The contrast that confirms this is `ProductService.getById`, which does it correctly:

```java
public ProductResponse getById(Long id) {
    Product product = productRepository.findById(id)
            .orElseThrow(() -> new ProductNotFoundException(id));
    return ProductResponse.from(product);
}
```

It throws `ProductNotFoundException`, which `GlobalExceptionHandler` maps to a 404. The equivalent `OrderNotFoundException` handler already exists and returns 404 in the standard error format — the order path just never throws it.

The fix is to make `OrderService.getById` throw instead of returning null:

```java
@Transactional(readOnly = true)
public OrderResponse getById(Long id) {
    return orderRepository.findById(id)
            .map(OrderResponse::from)
            .orElseThrow(() -> new OrderNotFoundException(id));
}
```

Want me to apply this change?