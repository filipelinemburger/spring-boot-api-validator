# Version-dependent behaviour

Read the Spring Boot version from the build file (the version of the Boot parent, of Boot's build plugin, or of the imported Boot dependency list) and use this table before reporting a version-dependent finding. Spring Framework version follows Boot: Boot 2.7 → Framework 5.3, Boot 3.0 → 6.0, 3.1 → 6.0, 3.2 → 6.1, 3.3 → 6.1, 3.4 → 6.2, 3.5 → 6.2, 4.0 → 7.0, 4.1 → 7.0, 4.2 → 7.1.

## Boot 2.x to 3.x

| Topic | Boot 2.x (Spring 5.3) | Boot 3.0–3.1 (Spring 6.0) | Boot 3.2+ (Spring 6.1+) |
|---|---|---|---|
| Validation / Servlet / JPA namespace | `javax.*` | `jakarta.*` | `jakarta.*` |
| Java baseline | 8+ | 17+ | 17+ |
| Validation starter needed | yes (since 2.3) | yes | yes |
| Parameter names when the build drops them | work (debug info fallback) | work, with a deprecation warning | **fail → 500** (Boot's own build support keeps them) |
| Trailing slash `/orders/` matches `/orders` | yes | **no** | no |
| Constraints on `@PathVariable`/`@RequestParam` | need class-level `@Validated`; `ConstraintViolationException` (500 unless handled) | same as 2.x | **built-in** method validation → `HandlerMethodValidationException` (400); class-level `@Validated` switches back to the AOP path |
| `ProblemDetail` (RFC 7807/9457) | not available | available; `spring.mvc.problemdetails.enabled` | available |
| Missing static resource / unknown path | `NoHandlerFoundException` only if configured | same | `NoResourceFoundException` → 404 (make sure catch-all advice doesn't turn it into 500) |
| Path matching default | `PathPatternParser` since 2.6 | `PathPatternParser` | `PathPatternParser` |
| Spring Data `deleteById(missing)` | throws `EmptyResultDataAccessException` (Data 2.x) | silently ignores (Data 3.x) | silently ignores |
| `Page<T>` JSON serialization | serialized as-is (verbose) | as-is | 3.3+: warning, use `PagedModel` / `VIA_DTO` |
| `spring.jpa.open-in-view` default | true (warns) | true (warns) | true (warns) |

## Boot 4.x

**Boot 4.x (Spring Framework 7, Security 7, Data 4, Hibernate 7, Java 17+)** — Boot 4.0 → Framework 7.0 and Jackson 3.0, 4.1 → 7.0 and 3.1, 4.2 → 7.1 and 3.1. It builds on the 3.2+ column: method validation, parameter names from the compiler only, no trailing-slash match, Data's silent `deleteById`, `Page<T>` serialized as-is by default, `spring.mvc.problemdetails.enabled` off by default all carry over. What changes for a review (confirm against the dependency tree when a finding depends on one):

- **Which Jackson writes the API's JSON.** Jackson 3 is the default: databind is `tools.jackson.*` (`tools.jackson.databind.json.JsonMapper`), annotations stay in `com.fasterxml.jackson.annotation`. Spring MVC uses Jackson 2 only when `spring.http.converters.preferred-json-mapper=jackson2` or Jackson 3 isn't on the classpath (or the project registers its own Jackson 2 converter). So on a migrated project, Jackson 2 configuration — a `com.fasterxml.jackson.databind.ObjectMapper` `@Bean`, a `Jackson2ObjectMapperBuilderCustomizer` or `Jackson2ObjectMapperBuilder`, `spring.jackson2.*` properties — no longer shapes the HTTP JSON; `spring.jackson.*` and `JsonMapperBuilderCustomizer` do. A naming strategy, date format or inclusion rule set only there is gone from the wire (snake_case fields turn camelCase) → **Error** when clients depend on it.
- **Jackson 3 defaults, kept by Boot** unless `spring.jackson.use-jackson2-defaults=true`:
  - `FAIL_ON_NULL_FOR_PRIMITIVES` on: an explicit `null` for a primitive → 400, and a *missing* primitive in a record, a constructor-bound DTO or a Kotlin data class → 400 too. A missing primitive in a setter- or field-bound class still silently stays `0`/`false`.
  - Enums are read and written with `toString()` (`EnumFeature`'s `READ_ENUMS_USING_TO_STRING` and `WRITE_ENUMS_USING_TO_STRING`): an enum that overrides `toString()` without `@JsonValue` now goes out as its `toString()` and accepts only that, so a client sending the constant name gets 400. Enums without a `toString()` override are unaffected.
  - Properties are sorted alphabetically (`SORT_PROPERTIES_ALPHABETICALLY`) unless `@JsonPropertyOrder`; record component order no longer decides the response order. Matters only to clients that depend on order → S at most.
  - `FIX_FIELD_NAME_UPPER_CASE_PREFIX` on: a getter like `getXCoordinate()` for field `xCoordinate` is now `xCoordinate` in JSON (Jackson 2: `xcoordinate`).
  - `FAIL_ON_TRAILING_TOKENS` on: anything after the JSON value → 400.
  - `ALLOW_FINAL_FIELDS_AS_MUTATORS` and `USE_GETTERS_AS_SETTERS` off: a property backed only by a `final` field (no setter, not a constructor parameter), or a collection with only a getter, is no longer filled from the request — the value is dropped without an error.
  - `FAIL_ON_EMPTY_BEANS` off: an object with no visible properties serializes as `{}` instead of failing with 500.
  - Parameter names and `java.time` are built in; `FAIL_ON_UNKNOWN_PROPERTIES`, `WRITE_DATES_AS_TIMESTAMPS` and `DEFAULT_VIEW_INCLUSION` are off, as in Boot 2/3. Date features moved to `spring.jackson.datatype.datetime.*`, enum features to `spring.jackson.datatype.enum.*`.
  - `spring.jackson.use-jackson2-defaults=true` restores the 2.x behaviour for all of the above. On Boot 4.0.0–4.0.5 it also turned `FAIL_ON_UNKNOWN_PROPERTIES` back on, so unknown fields → 400.
- **API versioning** (Spring 7): `version` on a mapping (`@GetMapping(path = "/x", version = "1.1")`) needs a version resolver — `spring.mvc.apiversion.use.header` / `.query-parameter` / `.path-segment` / `.media-type-parameter`, or `configureApiVersioning` — or the app fails at startup. Once one is configured, every request to annotated controllers, versioned or not, must carry a supported version unless `spring.mvc.apiversion.default` is set or `spring.mvc.apiversion.required=false`: a missing version → 400 "API version is required", an unsupported one → 400. Supported versions default to the ones found in mappings (`detect-supported`). `"1.2"` matches only 1.2; `"1.2+"` matches 1.2 and later, until a higher mapping takes over. Check that existing clients that send no version still work, and that each endpoint exists for every supported version clients use.
- `HttpStatus.UNPROCESSABLE_ENTITY` is superseded by `UNPROCESSABLE_CONTENT` (same 422).
- Spring Security 7 still authorises every dispatcher type, so the error-dispatch problem in `responses-errors` applies.

## Notes

- **Boot 2.x is out of open-source support** (2.7 OSS support ended in 2023). Mention once in the summary as context, not as a finding per endpoint, and don't recommend Boot 3-only features (like `ProblemDetail`) as fixes for a Boot 2 project — offer the Boot 2 equivalent and, optionally, note the upgrade path.
- **WebFlux** projects: replace servlet-specific advice (context path, `HttpServletRequest`) with the reactive equivalents; validation and Jackson rules are the same.
- **Kotlin**: check Jackson's Kotlin module is among the dependencies (Spring Initializr includes it for Kotlin projects); without it, data classes without default values can't be deserialized.
- If the version can't be determined (multi-module build with the version elsewhere), find the parent POM/version catalog; if still unknown, state the assumption in the report.
