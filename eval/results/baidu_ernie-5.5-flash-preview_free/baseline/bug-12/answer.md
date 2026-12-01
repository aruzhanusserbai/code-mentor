The bug is in:

`src/main/java/com/shopflow/orders/order/OrderService.java`

Cause: `getAll()` sorts orders by `id` in **descending** order:

```java
orderRepository.findAll(Sort.by(Sort.Direction.DESC, "id"))
```

The contract and tests require `GET /orders` to return orders by `id` **ascending** (oldest first). Because the repository call uses `Sort.Direction.DESC`, the endpoint returns newest orders first, e.g. `[4, 3, 2, 1]` instead of `[1, 2, 3, 4]`.

Fix:

```java
orderRepository.findAll(Sort.by(Sort.Direction.ASC, "id"))
```

or simply:

```java
orderRepository.findAll(Sort.by("id"))
```