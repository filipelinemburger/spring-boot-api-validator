# spring-api-validator

Reviews the REST API of a Spring Boot application (Java or Kotlin, Spring MVC or WebFlux) and reports what is actually broken, with `file:line`, the runtime consequence, a fix and a confidence level for each finding. It reads what each endpoint *does* — tracing handlers into services and repositories — and compares that with what the API *claims*: HTTP verbs and statuses, parameter binding, Bean Validation, request/response DTOs and Jackson, error handling, resource ownership, database column limits and, when the project publishes one, its OpenAPI/Swagger contract. It is version-aware (Spring Boot 2.x to 4.x) and follows the team's own rules from an optional `.api-validator.md`.

## Use

- Ask in plain words in a Spring project: "validate the REST API in this project", "check my endpoints' HTTP methods and status codes", "review the new ProductController before I open the PR". The `spring-api-validator` skill loads on its own.
- The `/spring-api-validator:validate-api` command reviews the whole API, one controller or endpoint, or only what a branch changes. It can keep the report to Errors only and write it to a file as well as the conversation; its arguments are listed in the command's hint.

The plugin is instructions and reference files only. The project's repository, linked from this plugin's homepage, also offers a standalone checker that works without AI, for use in CI.

## What it runs, reads and sends

- **The review** reads the project's code, build files, configuration, migrations and OpenAPI specs through Claude Code's normal tools, and may read the repository's history to find what a branch changed. It writes a report file only when you ask for one, and changes code only if you ask it to apply fixes.
- **Optional runtime check**: only when you ask for it (or approve it for a finding that needs it), it may start the application locally and send HTTP requests to that local or test instance — never to other hosts, and write requests only against local data.
- **Nothing is sent anywhere**: the plugin posts no comments, uploads nothing and calls no outside service. To get reviews as pull-request comments, use the example CI workflow in the project's repository; the posting is done by that workflow, not by the plugin.
- **No bundled programs**, no telemetry, no data collection.

## License

MIT — see [LICENSE](LICENSE).
