# Review checklist

One line per check: what to look for → what happens at runtime → default severity (E Error, W Warning, S Suggestion). `→ file §` points to the detail; open it only to settle a finding you're unsure about (the runtime behaviour, the severity, or the right fix), and read only the section that settles it: search the file for the topic and read to the next heading. Severity is a default: rate by what happens in this code today.

## HTTP methods, statuses, URIs  (→ http-methods.md)
- Classify each handler by tracing service/repository calls: read / create / replace / partial update / delete / action. Writes hide in JPA dirty checking (setters on managed entities in a non-readOnly `@Transactional`), `@Modifying` queries, events, emails, external calls.
- GET (or HEAD — it runs the GET handler) that changes state → prefetch/crawler/retry/`<img>` triggers it → **E**. Counters/`lastViewedAt` writes → W.
- `@RequestMapping` on a method without `method` → answers every verb → **E** if it writes, else W.
- PUT on a collection that creates, or a PUT that isn't idempotent → **E**. PATCH that copies every field (absent → null) → data loss **E**. PUT that merges non-null fields → W (it's PATCH).
- POST used to read, POST/GET to update or delete a known resource, verb in path (`/getX`, `/deleteX`) → W. Body on GET/DELETE → W.
- Legit, don't flag: action sub-resources via POST (`/orders/{id}/cancel`), POST search with structured criteria, client-id upsert via PUT, soft delete via DELETE, batch POST.
- A 204 can't carry a body (`new ResponseEntity<>(dto, NO_CONTENT)` → the client gets nothing) → W. `Location` built from `"/…"` ignores the context path → W.
- Statuses: create → 201 + `Location`; DELETE → 204; missing single resource → 404 (not 200 null/empty, not 500); empty collection → 200 `[]`; conflict → 409. Plain return = 200 unless `@ResponseStatus`/`ResponseEntity`.
- Non-idempotent action with read-check-write and no `@Version`/lock/unique constraint → double submit runs twice → W (likely). A "complete" step that doesn't re-check the world still matches the stored offer (seller still owns item) → **E** if money moves. Acknowledge working sequential guards (status check → 409).

## Parameters & binding  (→ parameters.md)
- `@PathVariable` name not in the URI template → `MissingPathVariableException` → 500 **E**. Unnamed params break only when the build drops parameter names, on Spring 6.1+ (Spring Boot's own build support keeps them).
- `required = false` on a primitive (Java `int`, Kotlin non-null `Int`) without `defaultValue` → 500 when absent **E**.
- Missing required param → 400; wrong type → 400; enum params are case-sensitive.
- Date params without `@DateTimeFormat` (and no `spring.mvc.format.*`): ISO fails before 6.0 (Boot 2.x) → W; 6.0+ falls back to ISO → S.
- Two `@RequestBody`s → **E**. Two equally specific patterns (`/{id}` vs `/{name}`) → ambiguous 500 **E**. Context/base path and `configurePathMatch` prefixes change real URLs.

## Bean Validation  (→ validation.md)
- No Bean Validation provider on the classpath (Boot's validation starter or Hibernate Validator) → nothing validates **E**. `javax.validation` on Boot 3 / `jakarta.validation` on Boot 2 → silently ignored **E**.
- `@RequestBody` without `@Valid`/`@Validated` → constraints never run **E**. `BindingResult` param never checked → **E**.
- Nested object / list elements without `@Valid` (field or `List<@Valid T>`) → not cascaded **E**.
- Constraint on unsupported type (`@NotBlank`/`@Pattern`/`@Email` on non-String, `@Size` on number) → `UnexpectedTypeException` 500 once validation runs **E**.
- `@NotNull` on a primitive → can't fail, missing → 0/false W. Primitive in a request body without `@NotNull` wrapper → silently 0/false W. Boot 4 (Jackson 3): null, or missing in a record/constructor DTO → 400 instead; missing in a setter/field DTO → still 0/false.
- `null` passes every constraint except `@NotNull`/`@NotEmpty`/`@NotBlank`. Required text → `@NotBlank`.
- Limits wider than the DB column (`VARCHAR`, `NUMERIC(p,s)`, incl. values copied later into a narrower column) → DB error 500 W/E. BCrypt passwords: `@Size(max > 72)` → 500 on encode W.
- Param constraints (`@PathVariable @Min`): built in on 6.1+ (400); before 6.1 need class `@Validated` (→ `ConstraintViolationException`, 500 unless handled). Class `@Validated` on 6.1+ switches back to that path. On 6.1+, a constrained parameter next to `@Valid @RequestBody` makes body errors arrive as `HandlerMethodValidationException`, not `MethodArgumentNotValidException` — check the advice formats both the same way → W.
- Same DTO for create and partial update with `@NotNull` everywhere → W (separate DTOs or groups via `@Validated(Group)`).

## Request/response objects & Jackson  (→ dto-serialization.md)
- Entity as `@RequestBody` → mass assignment (ids, roles, status) **E**. Entity returned → W; **E** when it recurses (bidirectional), lazy-loads with open-in-view off, or leaks secrets/internal fields. Write endpoints commit before serialization fails → client sees 500 for a saved write.
- Can Jackson build the DTO? Lombok `@Builder`/`@Value` without `@Jacksonized`/no-arg ctor → 500 "Type definition error" **E**.
- Money as `double` W; huge `Long` ids for JS clients W; `LocalDateTime` for instants S; unknown JSON fields ignored by default (typos vanish).
- Global naming strategy + `@JsonProperty` override → inconsistent names W. Records + global naming on Jackson < 2.15 (Boot ≤ 3.0) → snake_case fields don't bind (likely) **E**.
- Boot 4 (Jackson 3, unless `spring.jackson.use-jackson2-defaults=true`): Jackson 2 config (`com.fasterxml` `ObjectMapper` bean, `Jackson2ObjectMapperBuilderCustomizer`, `spring.jackson2.*`) no longer shapes the HTTP JSON → its naming/date/inclusion rules vanish from the wire **E**. Enum overriding `toString()` without `@JsonValue` → written as `toString()`, constant names rejected with 400 W/E. Properties sorted alphabetically S. Final-field-only or getter-only collection properties dropped from requests W. (→ versions.md)
- Spring 7 API versioning: `version` in mappings without a resolver → startup failure; with one, every request without a version → 400 unless `spring.mvc.apiversion.default` or `required=false` — unversioned clients break **E**. (→ versions.md)
- Lombok `@Data` on bidirectional entities: `toString` recurses; `hashCode` only for `Set` associations → W unless something triggers it.

## Responses & errors  (→ responses-errors.md)
- `.orElseThrow()` / `.get()` / Kotlin `!!` on a client-supplied id → unmapped exception 500 instead of 404 W (E if common path). `return null`/`Optional.empty()`/empty `Mono` → 200 empty body W.
- Custom exceptions without `@ResponseStatus`/advice mapping → 500. `DataIntegrityViolationException` → 500 (should be 409/400).
- One error format: check the advice covers framework exceptions (missing param, type mismatch, unreadable body, method validation) or extends `ResponseEntityExceptionHandler`. A catch-all turning 4xx into 500 → **E**. Stack traces/internal messages in bodies → **E**.
- `ResponseStatusException` gives ProblemDetail only with `spring.mvc.problemdetails.enabled` or a matching advice; otherwise Boot's `/error` body without the reason.
- Spring Security 5 (Boot 2.x) `antMatchers("/x").authenticated()` doesn't match `/x/`, which Spring MVC still serves — if a broader rule permits it (`/parent/**` permitAll), the slash variant skips authentication **E** (use `mvcMatchers`).
- App-wide, once: stateless token filter + `/error` not permitted → unhandled errors reach clients as 401 (check what the client does on 401) **E** (likely; confirm against a running server, not MockMvc).
- `Page<T>` returned directly → unstable JSON (warning on Spring Data 3.3+) S/W. Unbounded `findAll()` lists W.

## Structure, ownership, consistency  (→ structure.md)
- Every id in path/body scoped to the caller: top-level `requireOwned`, children filtered by parent. "Belongs to the user's scope" vs "may act on": a write with a weaker check than its siblings (save-level vs managed-club) → **E**.
- Same business rule on every path that does the same thing (caps, funds, state checks) → missing on one path W.
- What a DELETE really removes: `cascade = ALL`/`REMOVE` on a `@ManyToOne` or `@ManyToMany` removes the shared row (a type, a category, a specialty) that other records still use → with `ON DELETE CASCADE` in the DDL it silently deletes other users' data, otherwise the delete fails with a constraint error (500 or 404 per the advice) **E**. Check the entity mappings *and* the schema's foreign keys. Cascade removal on `@OneToMany`/`@OneToOne` composition (an owner's own pets) is fine.
- Controllers doing repository work/transactions → W. Field `@Autowired` → S. `@CrossOrigin("*")` → W. Deleted user's token still valid → W.

## API contract (OpenAPI/Swagger spec or springdoc annotations)  (→ openapi.md)
- Documented operation with no handler → clients get 404/405 **E**. Documented 2xx ≠ returned status, schema/DTO name or type drift, documented-required field not enforced, `@ApiResponse`/`@Schema(required)` contradicting the code → W. Undocumented endpoints/fields → S.
- Documented error responses must happen: a documented 404 that's really a 500 (bare `orElseThrow()`), a documented 400 for an unvalidated body → W.

## Stack-specific  (read only when it applies)
- Kotlin sources → `kotlin.md`. WebFlux or functional routes (`RouterFunction`, `coRouter`, WebMvc.fn) → `webflux.md`. A published spec or springdoc annotations → `openapi.md`. Boot 2.x or 4.x, or any finding that depends on a version → `versions.md`.
