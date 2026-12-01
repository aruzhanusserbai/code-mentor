The bug is in `src/main/java/com/shopflow/orders/order/OrderRepository.java`, in the `findAllWithItems()` query.

```java
@Query(value = "SELECT o.* FROM orders o JOIN order_items i ON i.order_id = o.id ORDER BY o.id",
        nativeQuery = true)
List<Order> findAllWithItems();
```

Cause: the query inner-joins `orders` to `order_items`, which produces one result row per matching order item. An order with N line items therefore comes back as N rows, and `getAll()` maps each row to an `OrderResponse` without de-duplicating. That's exactly what the tests show:

- order 1 has 2 items → listed 2 times
- order 2 has 3 items → listed 3 times

Orders with a single item are unaffected, which matches the report ("orders with several products").

Note that this is a native query returning entities. Hibernate's in-memory distinct de-duplication (the thing that usually hides this for JPQL) does not apply here, so the duplicate rows flow straight through to the response.

Fix: make the result set distinct. Either add `DISTINCT` to the columns you select:

```java
@Query(value = "SELECT DISTINCT o.* FROM orders o JOIN order_items i ON i.order_id = o.id ORDER BY o.id",
        nativeQuery = true)
List<Order> findAllWithItems();
```

or drop the join entirely, since the query only selects order columns and the items are lazy-loaded later inside the `@Transactional(readOnly = true)` method when `OrderResponse.from(...)` reads `order.getItems()`:

```java
@Query(value = "SELECT o.* FROM orders o ORDER BY o.id", nativeQuery = true)
List<Order> findAllWithItems();
```

Either change satisfies the acceptance criteria (each order once, ordered by `id`); removing the join is the cleaner option since the join was never contributing columns to the select.