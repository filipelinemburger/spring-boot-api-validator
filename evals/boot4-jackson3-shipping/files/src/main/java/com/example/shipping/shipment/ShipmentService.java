package com.example.shipping.shipment;

import com.example.shipping.common.ShipmentNotFoundException;
import java.time.LocalDate;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ShipmentService {

    private final ShipmentRepository repository;

    public ShipmentService(ShipmentRepository repository) {
        this.repository = repository;
    }

    @Transactional(readOnly = true)
    public List<Shipment> list(ShipmentStatus status) {
        return status == null ? repository.findAllByOrderByDeliveryDate()
                : repository.findByStatusOrderByDeliveryDate(status);
    }

    @Transactional(readOnly = true)
    public Shipment get(long id) {
        return repository.findById(id).orElseThrow(() -> new ShipmentNotFoundException(id));
    }

    @Transactional
    public Shipment create(CreateShipmentRequest request) {
        return repository.save(new Shipment(request.trackingCode(), request.parcels(), request.deliveryDate(),
                request.notes()));
    }

    @Transactional
    public Shipment changeStatus(long id, ShipmentStatus status) {
        Shipment shipment = get(id);
        shipment.setStatus(status);
        return shipment;
    }

    @Transactional
    public Shipment changePriority(long id, int priority) {
        Shipment shipment = get(id);
        shipment.setPriority(priority);
        return shipment;
    }

    public LocalDate estimateArrival(Shipment shipment) {
        return shipment.getDeliveryDate().plusDays(shipment.getParcels() > 10 ? 2 : 1);
    }
}
