# User guide

How to run a Spring API Validator review, choose its scope, read the report and teach it your team's rules. For what the plugin checks, see the [README](../README.md). For help, see [Support](../SUPPORT.md).

- [Requirements](#requirements)
- [Install and update](#install-and-update)
- [Run a review](#run-a-review)
- [Read the report](#read-the-report)
- [Add your team's rules](#add-your-teams-rules)
- [Confirm a finding at runtime](#confirm-a-finding-at-runtime)
- [Run it in CI](#run-it-in-ci)
- [Troubleshooting](#troubleshooting)

## Requirements

- Claude Code, signed in to an account that can run it. Reviews use your normal Claude usage.
- A Spring Boot 2.x, 3.x or 4.x project in Java or Kotlin, with Spring MVC or WebFlux.

The project doesn't need to build or run: the review reads the source. The plugin itself contains only instructions and reference files, so there is nothing else to set up.

## Install and update

In Claude Code:

```
/plugin marketplace add filipelinemburger/spring-boot-api-validator
/plugin install spring-api-validator@spring-tools
```

To get a new version, run `/plugin marketplace update spring-tools`. To remove the plugin, run `/plugin uninstall spring-api-validator@spring-tools`.

If you installed it from the Claude plugin directory instead, update and remove it from there.

## Run a review

Open your project in Claude Code and ask in plain words. The skill loads on its own:

- "validate the REST API in this project"
- "review the new ProductController before I open the PR"
- "check whether my endpoints use the right HTTP methods and status codes"

When you want an exact scope, use the command:

| Command | What it reviews |
|---|---|
| `/spring-api-validator:validate-api` | The whole API |
| `/spring-api-validator:validate-api OrderController` | One controller |
| `/spring-api-validator:validate-api POST /orders` | One endpoint |
| `/spring-api-validator:validate-api --diff` | What your branch changes compared with the remote's default branch, including uncommitted changes |
| `/spring-api-validator:validate-api --diff origin/develop` | The same, compared with another base |

Two options work with any scope:

- `--errors-only` leaves out Warnings and Suggestions.
- `--out api-review.md` also writes the report to a file.

A `--diff` review covers every endpoint the change affects, not only the controllers you edited. If you change a DTO, a service or the exception handler, the endpoints that use it are in scope.

A review changes no code. To apply the fixes, ask for them after you have read the report, for example "fix errors 1 and 3".

## Read the report

| Section | What it tells you |
|---|---|
| Scope, stack, project rules | What was reviewed, the Spring Boot version it detected, and which rules file it used. Check this first: many findings depend on the version. |
| Summary | Overall health, the top problems and the number of findings by severity |
| Endpoint inventory | Each endpoint in scope and what its handler really does: read, create, replace, partial update, delete or action |
| Findings | Each problem with its `file:line`, what happens at runtime, the fix and a confidence level |
| Looks good | Things that were checked and are correct, with evidence |

**Severity** describes what happens today:

- **Error**: wrong behaviour now, such as validation that never runs, a binding that returns 500, a GET that writes, or data loss.
- **Warning**: it works but breaks its contract, such as a wrong status or a missing 404.
- **Suggestion**: naming, style and polish.

**Confidence** is either *confirmed*, meaning the code settles it, or *likely*, meaning it depends on something the review couldn't see, such as production configuration. A *likely* finding says what would confirm it.

In a `--diff` review, problems that were there before your change are marked *pre-existing* and left out of the counts.

The review is done by an AI model. It can miss defects or be wrong about one, so check a finding against your code before you act on it.

## Add your team's rules

Put a file named `.api-validator.md` at the root of your repository. Its rules take precedence over the plugin's defaults. Write only the sections you care about:

```markdown
# API rules

## HTTP methods and statuses
- Update: PATCH for partial updates; PUT is not used
- Search with complex filters: POST /{resource}/search is allowed

## Errors
- All errors use ProblemDetail via GlobalExceptionHandler

## Exceptions / accepted deviations
- LegacyReportController is frozen; report issues as suggestions only
```

The [full template](../plugins/spring-api-validator/skills/spring-api-validator/references/project-rules-template.md) also covers paths, request and response objects, pagination and security. A rule doesn't hide a real runtime defect: the review still reports the defect and mentions the rule.

## Confirm a finding at runtime

Reviews only read code by default. If you want proof, ask for a runtime check: "confirm finding 2 with a runtime check". Claude then either runs a temporary test of the web layer, or starts your application and sends requests to it.

Before you agree to start the application, check which profile it will use. Starting it can run migrations and scheduled jobs and connect to whatever its configuration names. Use a local or test profile, never production.

## Run it in CI

The repository also has a standalone checker that needs no AI and no API key, and ready-made GitHub Actions workflows for:

- the quick check on every pull request
- findings in GitHub code scanning
- a full review by Claude, posted as pull request comments

See [Quick check](../README.md#quick-check-no-ai-ci-friendly) and [GitHub Actions](../README.md#github-actions) in the README.

## Troubleshooting

**The skill doesn't load when I ask for a review.** Run `/spring-api-validator:validate-api` instead. If Claude Code doesn't know the command, check in `/plugin` that the plugin is installed and enabled, then start a new session.

**`--diff` finds nothing to review.** The change may not touch the API, which the report says in one line. If it should have found something, check the base: fetch it first, or name it, as in `--diff origin/develop`.

**It reports something we do on purpose.** Write the convention in `.api-validator.md`. The "Exceptions / accepted deviations" section is meant for this.

**It detected the wrong Spring Boot version or stack.** Run Claude Code from the folder that holds your `pom.xml` or `build.gradle`. In a repository with several applications, name the one you want reviewed.

**A review of a large API takes long or uses a lot of tokens.** Review one controller or package at a time, or use `--diff`.

**A finding is wrong.** Please [report it](../SUPPORT.md#report-a-wrong-or-missing-finding). False alarms are treated as bugs.
