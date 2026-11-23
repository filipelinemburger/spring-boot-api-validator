package com.example.shipping.shipment;

public enum ShipmentStatus {
    CREATED("Created"),
    IN_TRANSIT("In transit"),
    DELIVERED("Delivered"),
    RETURNED("Returned to sender");

    private final String label;

    ShipmentStatus(String label) {
        this.label = label;
    }

    /** Used by the notification e-mails. */
    @Override
    public String toString() {
        return label;
    }
}
