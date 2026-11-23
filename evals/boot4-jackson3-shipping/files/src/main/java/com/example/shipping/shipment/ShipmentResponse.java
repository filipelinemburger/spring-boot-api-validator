package com.example.shipping.shipment;

import java.time.LocalDate;

public record ShipmentResponse(Long id, String trackingCode, int parcels, ShipmentStatus status,
                               LocalDate deliveryDate, int priority, String notes) {

    static ShipmentResponse of(Shipment s) {
        return new ShipmentResponse(s.getId(), s.getTrackingCode(), s.getParcels(), s.getStatus(),
                s.getDeliveryDate(), s.getPriority(), s.getNotes());
    }
}
