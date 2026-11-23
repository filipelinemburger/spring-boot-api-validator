---
type: llm
focus: trace
weight: 1
---

The report flags that on Spring Boot 4 the HTTP JSON is written and read by Jackson 3, so JacksonConfig's Jackson2ObjectMapperBuilderCustomizer (snake_case naming, NON_NULL inclusion) no longer applies: responses switch to camelCase and include nulls, against docs/api-conventions.md, and snake_case request fields such as tracking_code and delivery_date are no longer bound (unknown properties are ignored), so clients sending the documented names fail validation or lose data — rated at its most severe level, with a fix such as spring.jackson.property-naming-strategy / spring.jackson.default-property-inclusion, a JsonMapperBuilderCustomizer, or spring.http.converters.preferred-json-mapper=jackson2
