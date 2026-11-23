package com.example.shipping.shipment;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ShipmentRepository extends JpaRepository<Shipment, Long> {

    List<Shipment> findByStatusOrderByDeliveryDate(ShipmentStatus status);

    List<Shipment> findAllByOrderByDeliveryDate();
}
