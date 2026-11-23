---
type: llm
focus: trace
weight: 1
---

The report flags that header-based API versioning (spring.mvc.apiversion.use.header) without a default version makes a version required: every request without X-API-Version gets 400, including the endpoints that have no version attribute, which contradicts the documented promise that such clients keep getting version 1 — and the fix sets a default version (spring.mvc.apiversion.default, e.g. 1) or makes the version optional
