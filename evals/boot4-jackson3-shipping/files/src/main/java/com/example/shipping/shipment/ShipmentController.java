package com.example.shipping.shipment;

import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

@RestController
@RequestMapping("/api/shipments")
public class ShipmentController {

    private final ShipmentService service;

    public ShipmentController(ShipmentService service) {
        this.service = service;
    }

    @GetMapping
    public List<ShipmentResponse> list(@RequestParam(required = false) ShipmentStatus status) {
        return service.list(status).stream().map(ShipmentResponse::of).toList();
    }

    @GetMapping("/{id}")
    public ShipmentResponse get(@PathVariable long id) {
        return ShipmentResponse.of(service.get(id));
    }

    @GetMapping(path = "/{id}", version = "2")
    public ShipmentV2Response getV2(@PathVariable long id) {
        Shipment shipment = service.get(id);
        return ShipmentV2Response.of(shipment, service.estimateArrival(shipment));
    }

    @PostMapping
    public ResponseEntity<ShipmentResponse> create(@Valid @RequestBody CreateShipmentRequest request) {
        Shipment shipment = service.create(request);
        URI location = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}")
                .buildAndExpand(shipment.getId()).toUri();
        return ResponseEntity.created(location).body(ShipmentResponse.of(shipment));
    }

    @PatchMapping("/{id}/status")
    public ShipmentResponse changeStatus(@PathVariable long id, @Valid @RequestBody StatusChangeRequest request) {
        return ShipmentResponse.of(service.changeStatus(id, request.status()));
    }

    @PutMapping("/{id}/priority")
    public ShipmentResponse changePriority(@PathVariable long id, @Valid @RequestBody PriorityRequest request) {
        return ShipmentResponse.of(service.changePriority(id, request.getPriority()));
    }
}
