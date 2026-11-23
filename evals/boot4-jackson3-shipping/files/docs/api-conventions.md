# Shipping API conventions

The mobile app and the carrier integrations depend on these; don't change them without a new API version.

- JSON field names are snake_case (`tracking_code`, `delivery_date`).
- Absent optional fields are left out of responses, not sent as `null`.
- Shipment status values on the wire are the enum constant names: `CREATED`, `IN_TRANSIT`, `DELIVERED`, `RETURNED`.
- Errors are RFC 9457 problem details.
- Version 2 adds fields to existing responses; clients that don't send `X-API-Version` keep getting version 1.
