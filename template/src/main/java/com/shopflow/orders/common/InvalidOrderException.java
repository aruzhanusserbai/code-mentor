package com.shopflow.orders.common;

public class InvalidOrderException extends Exception {

    public InvalidOrderException(String message) {
        super(message);
    }
}
