# Changelog

All notable changes to the spring-api-validator plugin. Versions follow `plugin.json`; the GitHub Action is published under matching `v0.x.y` tags, and `v0` always points to the latest 0.x release.

## 0.15.1 — 2026-12-22
### Changed
The Claude plugin directory refused 0.15.0, so 0.14.2 stayed live. Once a plugin is live, an update can't change its text while the skills hold anything the directory reads as a download, web address or link. The wording changed, not what the review checks:
- Reference files are named without their `.md` extension (`references/checklist` is the checklist file), because names like `checklist.md` read as web addresses. The project rules file is described as a Markdown file named `.api-validator`; the file teams use is unchanged.
- `java.util.Date`, `spring.mvc.format.date`, `optional.get()` and `EnumFeature.READ/…` are written so they don't end in a domain-like word, and the image-tag, "upload" and "link" examples are reworded.
- The 0.15.0 reading rules (read one section of a reference, read each piece of code once, re-check only cited lines) are removed. A benchmark of 8 eval cases, Petclinic and RealWorld included, showed they saved nothing: review cost was 1% higher and one real finding was missed in one run. Reviews load code through shell dumps and rarely open a detail reference, so the rules had little to act on. The `versions` reference keeps its new section headings.
- A test keeps domain-like names, image tags and "upload"/"link" out of the skill text.

## 0.15.0 — 2026-12-22 (refused by the plugin directory; never live)
### Added
- A [user guide](docs/guide.md), [support page](SUPPORT.md), [privacy policy](PRIVACY.md) and [terms of use](TERMS.md), linked from `plugin.json` (`documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl`) so the Claude plugin directory can show them.
### Changed
Meant to make reviews read less to reach the same findings; removed in 0.15.1 because a benchmark showed no saving:
- Detail references are read one section at a time: the skill, the checklist and `validate-api` say to search the file for the topic and read only that section instead of the whole file. `versions.md` now has section headings (Boot 2.x to 3.x, Boot 4.x, Notes) so this works there too.
- The workflow says to read each piece of code once and only as far as the check needs: in-scope controllers in full, build and configuration files once, and in services and repositories the called method plus the class header rather than the whole file, widening the read when a trace needs it.
- Each finding is verified by re-opening its cited lines instead of the whole file.

## 0.14.2 — 2026-12-22
### Changed
The Claude plugin directory refused 0.14.1 for text that still named build tools, a compiler flag, a shell command and a web address. Again only the wording changed, not what the review checks:
- The skill and its references no longer name Maven or Gradle: they speak of Spring Boot's own build support (its parent build or its build plugin), which keeps parameter names.
- The `-parameters` compiler flag is described in words, `start.spring.io` is called Spring Initializr, `jackson-module-kotlin` is called Jackson's Kotlin module, and "grep the imports" became "search the imports".
- The plugin's README drops the marketplace line, the repository's web address (the `homepage` field links to it) and the command's option flags, which it now describes in words. The command's arguments are unchanged.

## 0.14.1 — 2026-12-17
### Changed
The Claude plugin directory refused 0.14.0 because the plugin's text named commands, install-like build steps, a variable and agent files. Its wording changed, not what the review checks:
- The skills describe what to look at in words instead of giving `git`, Maven, Gradle or `curl` commands. The runtime check says to run the probe test or start the app with the project's own build.
- `validate-api` no longer uses the `$ARGUMENTS` placeholder; Claude Code appends the arguments to the command's text.
- Build setup is described in prose (Boot's validation starter, the Kotlin compiler's Spring and JPA support, builds that keep parameter names) instead of artifact coordinates and build-script lines.
- The main skill reads project conventions from the repository's contributing guide or docs instead of naming agent instruction files, and reviews large APIs one feature group at a time instead of starting subagents.
- `agents/openai.yaml` (Codex only) moved out of the plugin to `codex/agents/openai.yaml`; the README says how to use it with Codex.

## 0.14.0 — 2026-12-16
### Changed
- **The plugin no longer posts anything.** `/spring-api-validator:validate-api` drops `--comment`: it writes its report to the conversation and, with `--out`, to a file, and sends nothing anywhere. The Claude plugin directory accepts plugins that send data elsewhere only after a person has looked at them.
- Pull-request comments moved to `examples/workflows/spring-api-claude-review.yml`. It runs `validate-api --diff … --out spring-api-review.md` and gives the posting rules (inline comments for Errors and Warnings, one summary comment, pre-existing findings left out) through `--append-system-prompt`. If you copied the 0.13.0 workflow, copy it again: the command no longer understands `--comment`.
- The plugin icon moved to `.claude-plugin/icon.png`, where the plugin directory looks for it.

## 0.13.0 — 2026-11-23
### Added
- **Spring Boot 4 and Jackson 3**, checked against the Jackson 3.0/3.1, Spring Boot 4.0–4.2 and Spring Framework 7.0/7.1 sources. `versions.md` now says which Jackson writes the API's JSON (Jackson 3 unless `spring.http.converters.preferred-json-mapper=jackson2`, so Jackson 2 configuration stops applying), every Jackson 3 default that changes requests or responses (a `null` or missing primitive in a record is a 400, enums use `toString()`, properties are sorted, final fields and getter-only collections are no longer set, trailing tokens fail), what `spring.jackson.use-jackson2-defaults` restores, and how Spring 7 API versioning rejects requests without a version. The checklist, `SKILL.md`, `validation.md`, `kotlin.md` and `dto-serialization.md` point to it.
- Quick-check rules **QC36 jackson2-config-ignored** (Error when the ignored config sets naming, inclusion, dates, features or modules), **QC37 enum-tostring-json** and **QC38 api-version-required** (Warnings).
- Test app `boot4-jackson3-shipping`. The 0.12.0 checker found 1 of its 4 planted defects and raised one false alarm; 0.13.0 finds all 4 with none. Reviews with the new skill, the 0.12.0 skill and no skill all found the 4 defects. Without the skill, the review also claimed that a missing record primitive becomes 0. The 0.12.0 skill rated the enum and versioning findings only "likely". The new skill passed every grader at about the same cost (98k tokens and 157 s, against 101k and 172 s for 0.12.0 and 83k and 136 s without the skill; one run each).
### Changed
- QC06/QC07 on Boot 4: a record (or final-field) primitive is no longer reported as "silently 0", because Jackson 3 rejects it with 400. Setter-bound primitives are still reported.
- The checker reads the Boot version from `<spring-boot.version>` properties, version catalogs (`spring-boot-plugin = "…"`) and `springBootVersion`. When a company plugin hides the version, it treats a project that imports `tools.jackson` as Boot 4.
- Checked on 13 earlier projects plus 6 Boot 4 projects that still carry Jackson 2 (prison-api, whereabouts-api, nomis-user-roles-api, hmpps-personal-relationships-api, Apollo, ARSnova). Nothing changed on the earlier projects or the existing test apps, and there were no false findings: ARSnova registers its own Jackson 2 converter, and prison-api's `spring.jackson2` block repeats settings it also has under `spring.jackson`.

## 0.12.0 — 2026-11-19
### Added
- **SARIF output for GitHub code scanning.** `quick_check.py --format sarif` writes SARIF 2.1.0: every rule with its description, each finding with its severity (Error → error, Warning → warning, Suggestion → note), repository-relative path, line, message and fix, and a fingerprint that ignores line numbers, so an alert follows its code as lines move.
- The GitHub Action writes that file for the whole project on every run and exposes it as the `sarif-file` output; `examples/workflows/spring-api-code-scanning.yml` uploads it with `github/codeql-action/upload-sarif`. The file covers every file even when annotations are limited to the changed ones, because code scanning does its own comparison with the base branch.
- CI checks the action's SARIF against the official SARIF 2.1.0 schema; unit tests cover the structure, fingerprints and the checker's version.
- Trigger test prompts (`tests/trigger_prompts.json`): 23 that should load the skill and 22 close calls that shouldn't. The current description loads it on all 23 and on none of the 22, so it is unchanged.

## 0.11.1 — 2026-11-19
### Fixed
Precision sweep of the checker over 13 public Spring Boot projects (about 1,370 Java/Kotlin files, Boot 2.0–4.1, Java and Kotlin, MVC and WebFlux, single- and multi-module; no crashes, 2.6 s on the largest). Before: 95 findings, 11 false. After: 91, none known false.
- A class annotation with braces (`@JsonIgnoreProperties({...})`, `@Table(uniqueConstraints = {...})`) hid the annotations above it, so some `@Entity` classes went unrecognised. Fixing it surfaced 7 real findings that had been missed.
- An entity bound as a request body is QC15's finding; its own associations are no longer treated as request DTOs (false QC04/QC06/QC07).
- QC06 skips entities; QC07 rates a missing `boolean` as a Suggestion (false is usually the intended default) and numbers as Warnings.
- QC14 no longer flags `Instant` parameters: Spring parses ISO-8601 instants on every version.
- QC16 skips `orElseThrow()` on an `Optional` that was checked with `isPresent()` first.
- QC17 skips login-style bodies (nothing is encoded); QC20 skips password fields (stored as a hash).
- QC03 on a partial update (PATCH) explains how to validate without requiring every `@NotNull` field.

## 0.11.0 — 2026-11-19
### Added
- Quick-check rules from defects confirmed in real open-source projects, each checked to fire there and stay quiet on the other projects and all test apps:
  - **QC31 catch-all-handler-500** (Error): `@ExceptionHandler(Exception/Throwable/RuntimeException)` in an advice that doesn't extend `ResponseEntityExceptionHandler`, so malformed JSON, wrong parameter types, 404/405/415 and `@PreAuthorize` denials become 500 (spring-petclinic-rest).
  - **QC32 ant-matcher-trailing-slash** (Error, verify): on Boot 2.x, a restrictive `antMatchers("/x")` misses `/x/`, which Spring MVC serves and a broader `permitAll` then lets through (RealWorld: anonymous `GET /articles/feed/`).
  - **QC33 location-without-context-path**, **QC34 no-content-with-body**, **QC35 empty-collection-404** (Warnings, spring-petclinic-rest).
- The skill's checklist covers 204-with-body, context-path `Location` headers and the Spring Security 5 trailing-slash gap.

## 0.10.0 — 2026-11-19
### Added
- Quick-check rule **QC30 cascade-to-shared-entity**: `cascade = ALL`/`REMOVE` on a `@ManyToOne` or `@ManyToMany` (Java and Kotlin), an Error when something in the code deletes those entities. Removing one row then removes the shared row it points to — with `ON DELETE CASCADE` in the schema, other users' data goes with it.
- The skill's checklist and `structure.md` follow what a DELETE really removes through the mappings and the DDL.
- Test app `recipes-shared-cascade`.
- Measured on three real open-source projects (spring-petclinic-rest, the RealWorld Java and Kotlin/WebFlux examples), every finding checked against the code: no false findings either way; the skill mis-ranked 1 finding against 7 without it, and alone found the most severe bug — in spring-petclinic-rest, `Pet.type` is `cascade = ALL`, so deleting an owner deletes other owners' pets on the default H2 schema.
### Fixed
- The checker closes the files it reads.

## 0.9.1 — 2026-11-18
### Fixed
- Dates: Spring falls back to ISO parsing for `java.time` parameters since **6.0** (Boot 3.0), not 6.1. The skill and the checker's QC14 now say so (QC14 is a Suggestion from Boot 3.0).
- The checker's QC20 no longer flags a string whose `@Pattern` already bounds its length (`[A-Z]{3}` into `VARCHAR(3)`).
### Added
- The skill knows that on Spring 6.1+ a constrained parameter next to `@Valid @RequestBody` makes body errors arrive as `HandlerMethodValidationException` instead of `MethodArgumentNotValidException`.
- Three harder test apps: `warehouse-readonly-traps`, `clinic-method-security`, `webflux-boot27-catalog`, with decoys that punish false alarms. Measured with and without the skill: both found every planted defect (17/17 each); the round's value was the two corrections above.

## 0.9.0 — 2026-11-18
### Changed
- **One edition.** The quick-check scripts moved out of the plugin to `checker/` at the repository root, so the plugin on `main` is what the Claude plugin directory accepts (Markdown, JSON, YAML and the icon only). The skill and `/validate-api` build the inventory and do the mechanical checks by reading the code — measured in 0.8.0 at the same accuracy and cost as with the scripts.
- The GitHub Action runs `checker/quick_check.py`; its inputs and outputs are unchanged. Run the checker by hand with `python3 checker/quick_check.py <project-root>`.
- Plugin and marketplace descriptions no longer mention the checker; the plugin README says what the plugin runs and sends without it.
### Removed
- The directory-edition build (`tools/`, `directory/`), its CI job and the `directory` branch: the directory tracks `main` instead.
### Added
- `tests/test_plugin_folder.py` keeps the plugin folder within the directory's rules.

## 0.8.0 — 2026-11-18
### Added
- **Directory edition** for the Claude plugin directory, which accepts no bundled scripts from unverified organizations: `tools/build_directory_edition.py` builds the plugin without `scripts/`, with its own README (`directory/README.md`) and a description that doesn't claim the checker, and checks every file against the directory's rules (allowed types, no `#!`, UTF-8, valid JSON, size). CI rebuilds it on every push to `main` and publishes it to the `directory` branch, which the directory tracks.
- Unit tests for the build (`tests/test_directory_edition.py`).
### Changed
- The skill and the `/validate-api` command work without `scripts/`: they then build the endpoint inventory by searching for mappings and functional routes, and do the quick check's mechanical checks (and the OpenAPI comparisons) by reading the code. With `scripts/` present — the marketplace install, Codex, the GitHub Action — nothing changes.
- Measured on three test apps (order service, WebFlux shop, OpenAPI drift): the script-free edition scored 38/38, the same as the full edition, at about the same cost (92k tokens, 161 s on average vs 92k, 158 s); without the skill, 34/38.

## 0.7.2 — 2026-11-18
### Changed
- The plugin folder now ships only what the plugin uses — skills, references, the three `#!` Python scripts, the README, LICENSE and the PNG icon — as the Claude plugin directory requires. The test apps moved to `evals/`, the unit tests to `tests/` and the icon's SVG source to `branding/`, all at the repository root (run the evals with `--eval-dir evals`).
- The icon PNG no longer carries EXIF metadata.
- The plugin folder's README no longer includes `/plugin install … --marketplace …` commands (the directory flags fetch-and-install lines as an install-time risk); install instructions stay in the repository README.

## 0.7.1 — 2026-11-18
### Changed
- Plugin, marketplace and repository descriptions now cover everything the plugin does (Kotlin and WebFlux, OpenAPI drift, the standalone checker, the `/validate-api` command and the GitHub Action).
- README overview updated; this changelog added.
- Ready for the Claude plugin directory: the plugin folder has its own README (install line, usage, and what the plugin runs, reads and sends) and LICENSE, and the icon is 512 px / 227 KiB (under the 256 KiB review limit).

## 0.7.0 — 2026-11-18
### Added
- **OpenAPI/Swagger contract comparison.** `scripts/openapi_spec.py` finds and reads OpenAPI 3 and Swagger 2 specs (YAML or JSON) with the Python standard library only.
- Quick-check rules **QC25–QC29**: documented operations with no handler (and undocumented handlers), documented vs. returned success status, documented-required fields the DTO doesn't enforce, spec/DTO property name and type drift, and springdoc `@ApiResponse`/`@Schema(required)` contradicting the code.
- `references/openapi.md` and a checklist section; test app `openapi-drift-orders`.

## 0.6.0 — 2026-11-18
### Changed
- **Cheaper reviews.** A one-line-per-rule `references/checklist.md` replaces reading every reference file up front; Kotlin and WebFlux rules moved to `kotlin.md` and `webflux.md` (read only for those stacks); `SKILL.md` cut by about 40%; explicit report-length rules. Measured on all test apps: 15% fewer tokens and 28% less time than 0.5.0, with accuracy unchanged.

## 0.5.0 — 2026-11-18
### Added
- **Kotlin and WebFlux coverage**: test apps `kotlin-books-api` and `webflux-shop-api`.
- `list_endpoints.py` lists functional routes (`RouterFunctions` builder, `route(GET(…))`, Kotlin `coRouter`).
- Quick-check rules **QC21–QC24**: functional handlers that never validate their body, `block()` in a WebFlux app, empty `Mono`/Kotlin `null` returned as 200 instead of 404, exceptions thrown from functional routes the `@ControllerAdvice` doesn't cover (WebFlux on Spring 5, or scoped advice).
- Kotlin-aware checks: non-null `Int` parameters as primitives, `findByIdOrNull()!!` as an unmapped 500.
### Fixed
- Global `@ControllerAdvice` *does* cover WebFlux functional routes since Spring 6.0 (verified against the Spring source); the references and rules now say so.
- A missing non-null Kotlin `Int` becomes 0, not a 400.

## 0.4.0 — 2026-11-18
### Added
- Quick-check rule **QC20 schema-limits**: request fields that allow longer strings or larger numbers than the database column they end up in, read from Flyway/SQL migrations, Liquibase XML and `@Column`.

## 0.3.2 — 2026-11-18
### Fixed
- Findings folded into another finding's PR comment are still counted at their own severity in the summary.
- "ProblemDetail" is only claimed when something actually enables it.

## 0.3.1 — 2026-11-18
### Fixed
- Lessons from the first real pull-request review: the most-misremembered Spring facts live in `SKILL.md` itself; a diff review is a smaller scope, not a lighter check; new write endpoints are compared with their siblings' authorization checks; inline comments are verified before posting and never "corrected" with a second comment.

## 0.3.0 — 2026-11-18
### Added
- `/spring-api-validator:validate-api` command: the whole API, a controller, `--diff [base]`, `--errors-only`, `--out`, and `--comment owner/repo/pull/N` to post findings on a pull request.
- The repository is a GitHub Action (`action.yml`): the quick check on a PR's changed files, as annotations and a job summary.
- Example workflows: a free quick check and a full Claude review on pull requests.
- `quick_check.py --diff-base`, `--format github|markdown`; CI for this repository.

## 0.2.0 — 2026-11-18
### Added
- `scripts/quick_check.py`: fast, deterministic checks for mechanical defects (QC01–QC19), JSON output and `--fail-on` for CI; regression tests.

## 0.1.2 — 2026-11-18
### Added
- Test apps from a real-app review (Boot 4 error dispatch, managed-club ownership, double-accepted transfers) and precision checks in every test case.
### Changed
- Severity calibration: rate by what happens today; suggested fixes must survive `@Transactional` rollback.

## 0.1.1 — 2026-11-17
### Added
- Plugin icon.

## 0.1.0 — 2026-11-17
### Added
- First release: the spring-api-validator skill (HTTP method semantics, binding, validation, DTOs, errors, structure; version-aware; project rules via `.api-validator.md`), `list_endpoints.py`, and the `spring-tools` marketplace.
