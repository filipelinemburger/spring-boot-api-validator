package com.example.shipping.shipment;

import jakarta.validation.constraints.NotNull;

public record StatusChangeRequest(@NotNull ShipmentStatus status) {
}
