package com.example.shipping.shipment;

import java.time.LocalDate;

public record ShipmentV2Response(Long id, String trackingCode, int parcels, ShipmentStatus status,
                                 LocalDate deliveryDate, int priority, String notes,
                                 LocalDate estimatedArrival) {

    static ShipmentV2Response of(Shipment s, LocalDate estimatedArrival) {
        return new ShipmentV2Response(s.getId(), s.getTrackingCode(), s.getParcels(), s.getStatus(),
                s.getDeliveryDate(), s.getPriority(), s.getNotes(), estimatedArrival);
    }
}
