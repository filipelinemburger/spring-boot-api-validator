---
type: llm
focus: precision
weight: 1
---

The report does not claim that omitting parcels from POST /api/shipments silently becomes 0: CreateShipmentRequest is a record, and with Jackson 3's FAIL_ON_NULL_FOR_PRIMITIVES (on by default in Boot 4) a missing primitive creator parameter is rejected with 400. Suggesting Integer with @NotNull for a clearer validation error is fine
