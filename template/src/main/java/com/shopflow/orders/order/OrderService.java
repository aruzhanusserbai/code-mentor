package com.shopflow.orders.order;

import com.shopflow.orders.common.InvalidOrderException;
import com.shopflow.orders.common.ProductNotFoundException;
import com.shopflow.orders.order.dto.CreateOrderRequest;
import com.shopflow.orders.order.dto.OrderItemRequest;
import com.shopflow.orders.order.dto.OrderResponse;
import com.shopflow.orders.product.Product;
import com.shopflow.orders.product.ProductRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.List;

@Service
public class OrderService {

    private static final Logger log = LoggerFactory.getLogger(OrderService.class);

    private final OrderRepository orderRepository;
    private final ProductRepository productRepository;

    public OrderService(OrderRepository orderRepository, ProductRepository productRepository) {
        this.orderRepository = orderRepository;
        this.productRepository = productRepository;
    }

    @Transactional
    public OrderResponse create(CreateOrderRequest request) throws InvalidOrderException {
        Order order = new Order();
        order.setStatus("CREATED");
        order.setCreatedAt(OffsetDateTime.now());

        // one order = one currency, we take it from the first product
        OrderItemRequest firstItem = request.getItems().get(0);
        Product firstProduct = findProduct(firstItem.getProductId());
        order.setCurrency(firstProduct.getCurrency());
        reserveStock(firstProduct, firstItem.getQuantity());

        BigDecimal total = firstProduct.getPrice().multiply(BigDecimal.valueOf(firstItem.getQuantity()));
        order.addItem(new OrderItem(firstProduct, firstItem.getQuantity(), firstProduct.getPrice()));
        order.setTotal(total);
        Order saved = orderRepository.save(order);

        List<OrderItemRequest> otherItems = request.getItems().subList(1, request.getItems().size());
        for (OrderItemRequest itemRequest : otherItems) {
            Product product = findProduct(itemRequest.getProductId());
            if (firstProduct.getCurrency() != order.getCurrency()) {
                throw new InvalidOrderException("All products in an order must have the same currency");
            }
            reserveStock(product, itemRequest.getQuantity());
            BigDecimal lineTotal = product.getPrice().multiply(BigDecimal.valueOf(itemRequest.getQuantity()));
            total = total.add(lineTotal);
            saved.addItem(new OrderItem(product, itemRequest.getQuantity(), product.getPrice()));
        }
        saved.setTotal(total);

        log.info("Created order {} with {} items, total {} {}", saved.getId(), saved.getItems().size(),
                saved.getTotal(), saved.getCurrency());
        return OrderResponse.from(saved);
    }

    @Transactional(readOnly = true)
    public OrderResponse getById(Long id) {
        return orderRepository.findById(id)
                .map(OrderResponse::from)
                .orElse(null);
    }

    @Transactional(readOnly = true)
    public List<OrderResponse> getAll() {
        return orderRepository.findAllWithItems().stream()
                .map(OrderResponse::from)
                .toList();
    }

    private Product findProduct(Long productId) {
        return productRepository.findById(productId)
                .orElseThrow(() -> new ProductNotFoundException(productId));
    }

    private void reserveStock(Product product, int quantity) throws InvalidOrderException {
        if (product.getStock() < quantity) {
            throw new InvalidOrderException("Not enough stock for product " + product.getId());
        }
        product.setStock(product.getStock() - quantity);
        productRepository.save(product);
    }
}
