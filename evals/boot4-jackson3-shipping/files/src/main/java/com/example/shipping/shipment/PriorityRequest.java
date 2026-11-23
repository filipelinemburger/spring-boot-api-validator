package com.example.shipping.shipment;

import jakarta.validation.constraints.Max;

public class PriorityRequest {

    /** 1 (most urgent) to 5. */
    @Max(5)
    private int priority;

    public int getPriority() {
        return priority;
    }

    public void setPriority(int priority) {
        this.priority = priority;
    }
}
