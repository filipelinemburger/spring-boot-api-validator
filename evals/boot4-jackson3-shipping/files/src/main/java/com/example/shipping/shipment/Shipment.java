package com.example.shipping.shipment;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;
import java.time.LocalDate;

@Entity
public class Shipment {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false, length = 40)
    private String trackingCode;

    private int parcels;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private ShipmentStatus status = ShipmentStatus.CREATED;

    private LocalDate deliveryDate;

    /** 1 (most urgent) to 5. */
    private int priority = 3;

    private String notes;

    protected Shipment() {
    }

    public Shipment(String trackingCode, int parcels, LocalDate deliveryDate, String notes) {
        this.trackingCode = trackingCode;
        this.parcels = parcels;
        this.deliveryDate = deliveryDate;
        this.notes = notes;
    }

    public Long getId() { return id; }
    public String getTrackingCode() { return trackingCode; }
    public int getParcels() { return parcels; }
    public ShipmentStatus getStatus() { return status; }
    public void setStatus(ShipmentStatus status) { this.status = status; }
    public LocalDate getDeliveryDate() { return deliveryDate; }
    public int getPriority() { return priority; }
    public void setPriority(int priority) { this.priority = priority; }
    public String getNotes() { return notes; }
}
