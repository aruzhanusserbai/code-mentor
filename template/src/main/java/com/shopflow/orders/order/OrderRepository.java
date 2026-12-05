package com.shopflow.orders.order;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;

public interface OrderRepository extends JpaRepository<Order, Long> {

    @Query(value = "SELECT o.* FROM orders o JOIN order_items i ON i.order_id = o.id ORDER BY o.id DESC",
            nativeQuery = true)
    List<Order> findAllWithItems();
}
