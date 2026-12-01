## Bug: `src/main/resources/application.yml`

The cause is this block:

```yaml
spring:
  jackson:
    property-naming-strategy: SNAKE_CASE
```

### Why it breaks every order

With `SNAKE_CASE` set, Jackson rewrites **all** JSON property names — both for deserialization (incoming request bodies) and serialization (responses). So the `productId` field on `OrderItemRequest` is expected on the wire as `product_id`.

The frontend (and `CONTRACT.md`) sends camelCase:

```json
{"items": [{"productId": 1, "quantity": 1}]}
```

Jackson looks for `product_id`, doesn't find it, and leaves `productId` null. The `@NotNull` on `OrderItemRequest.productId` then fires, producing exactly the error in the test output:

```
items[0].productId: must not be null
```

The controller's `@Valid` rejects it with **400** before the request ever reaches `OrderService`. Note there are no ERROR lines in the log — correct, because this is normal bean-validation failure handled by `GlobalExceptionHandler.handleValidation`, not an exception.

This matches the ticket's "worked yesterday" clue: adding the `SNAKE_CASE` line in the last deploy changed the contract that previously worked.

### Why `GET /products` still works

`ProductResponse` fields are all single words (`id`, `name`, `price`, `currency`), which are identical in camelCase and snake_case. So the naming strategy is a no-op for products, and that endpoint keeps working — a good red herring that hides the global change.

The second failure (`test_order_fields_match_the_contract`) is the same root cause on the response side: multi-word fields like `createdAt` → `created_at`, `productId` → `product_id`, `unitPrice` → `unit_price` would no longer match `CONTRACT.md`.

### Fix

Remove the naming-strategy override so Jackson uses the default camelCase that the DTOs and contract already assume:

```yaml
spring:
  jackson:
    property-naming-strategy: SNAKE_CASE   # ← delete these two lines
```

The DTO field names (`productId`, `quantity`, `createdAt`, `unitPrice`) and the camelCase request body in the ticket then align, and both tests should pass.

One thing to confirm: verify `CONTRACT.md` really specifies camelCase rather than snake_case. The curl example and the Java field names strongly imply camelCase, so dropping the override is almost certainly correct — but if the contract genuinely wants snake_case, the real fix would be to revert the frontend, not the config. Given "GET /products works" and the camelCase payload, the config change is the culprit.