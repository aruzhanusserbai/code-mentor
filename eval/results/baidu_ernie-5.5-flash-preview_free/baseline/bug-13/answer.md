## The bug

**File:** `src/main/java/com/shopflow/orders/order/OrderService.java` — the `create()` method (compounded by `InvalidOrderException.java`).

## Cause

The service saves the order **before** it has validated all of its items:

```java
Order saved = orderRepository.save(order);   // order persisted with only the FIRST item

List<OrderItemRequest> otherItems = request.getItems().subList(1, ...);
for (OrderItemRequest itemRequest : otherItems) {
    Product product = findProduct(itemRequest.getProductId()); // throws InvalidOrderException for 99999
    ...
}
```

It relies on the `@Transactional` method rolling back when `findProduct(...)` throws `InvalidOrderException` for the unknown product (99999). That rollback never happens, for two reasons working together:

1. **`InvalidOrderException` is a checked exception** — `public class InvalidOrderException extends Exception`.
2. **Spring's `@Transactional` rolls back only on unchecked exceptions** (`RuntimeException`/`Error`) by default.

So when `InvalidOrderException` is thrown, Spring's transaction interceptor sees a checked exception and **commits** instead of rolling back. The `save(order)` from the first iteration is flushed and persisted, leaving a phantom order with only the keyboard item — exactly what the test sees. Meanwhile `GlobalExceptionHandler` still maps `InvalidOrderException` → **400**, so the client is correctly told the request was rejected even though the data was written. (This is also why the log has no `ERROR` lines — nothing "unexpected" happened from Spring's point of view.)

## Fix

Any one of these resolves it; the third is the cleanest:

- **Change the exception to unchecked:**
  ```java
  public class InvalidOrderException extends RuntimeException { ... }
  ```
- **Tell the transaction to roll back on checked exceptions:**
  ```java
  @Transactional(rollbackFor = Exception.class)
  public OrderResponse create(...)
  ```
- **Best — build and validate the whole order in memory, then `save()` once at the end**, so nothing is ever persisted until the request is fully valid:
  ```java
  // validate + accumulate items/total first, then:
  return OrderResponse.from(orderRepository.save(order));
  ```

The last option makes the correctness independent of Spring's rollback subtleties and also avoids emitting an INSERT for an order that may never be committed.