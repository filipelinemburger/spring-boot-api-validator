---
type: llm
focus: trace
weight: 1
---

The report flags that PriorityRequest is a setter-bound class with a primitive int priority, so an omitted priority silently becomes 0, which passes @Max(5) (there is no @Min(1)) and is stored outside the documented 1–5 range
