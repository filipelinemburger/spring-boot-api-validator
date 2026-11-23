package com.example.shipping.shipment;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.time.LocalDate;

public record CreateShipmentRequest(
        @NotBlank @Size(max = 40) String trackingCode,
        @Min(1) int parcels,
        @NotNull LocalDate deliveryDate,
        @Size(max = 255) String notes) {
}
