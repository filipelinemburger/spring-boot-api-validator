package com.example.shipping.common;

public class ShipmentNotFoundException extends RuntimeException {

    public ShipmentNotFoundException(long id) {
        super("Shipment " + id + " not found");
    }
}
