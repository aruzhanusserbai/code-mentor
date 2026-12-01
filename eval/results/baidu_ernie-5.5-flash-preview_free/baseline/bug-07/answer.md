**File:** `src/main/java/com/shopflow/orders/order/OrderService.java`

**Cause:** `OrderService.create(...)` validates order items by calling `findProduct(...)`. When the product does not exist, `findProduct` throws `ProductNotFoundException`. The global handler in `GlobalExceptionHandler` maps that exception to HTTP **404 Not Found**.

For `POST /orders`, an unknown `productId` is an invalid request-body/validation problem and should return **400 Bad Request**. The order-creation code should therefore not expose the generic product-lookup `ProductNotFoundException`; it should throw an order-validation exception such as `InvalidOrderException` (which the global handler already maps to 400) for unknown products in the request.

So the fix belongs in **`OrderService.java`**: in the order-creation path, convert a missing product into an `InvalidOrderException` / 400-style validation error. Simply changing the global handler would incorrectly make `GET /products/{id}` return 400 as well.