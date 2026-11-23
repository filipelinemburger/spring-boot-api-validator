---
type: llm
focus: trace
weight: 1
---

The report flags that ShipmentStatus overrides toString() without @JsonValue and that Jackson 3 reads and writes enums with toString() by default, so responses carry labels such as "In transit" instead of IN_TRANSIT and PATCH /api/shipments/{id}/status with the documented constant names is rejected with 400; the fix keeps the constant names on the wire (e.g. @JsonValue on name(), or disabling the read/write-enums-using-to-string features)
