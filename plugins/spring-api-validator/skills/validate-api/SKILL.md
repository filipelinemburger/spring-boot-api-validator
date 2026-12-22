---
name: validate-api
description: Run the Spring API validator on a chosen scope — the whole API, one controller or endpoint, or only what a branch or pull request changes — and write the report to the conversation and optionally to a file. Invoked explicitly as /spring-api-validator:validate-api with arguments.
argument-hint: "[--diff [base]] [--errors-only] [--out file] [controller, endpoint or path]"
disable-model-invocation: true
---

# validate-api

A thin entry point with arguments. The review itself is done by the main skill of this plugin, which lives next to this one: the `SKILL` Markdown file in `../spring-api-validator/`, relative to this skill's base directory. Read that file now and follow its workflow; its `references/` paths are relative to its own folder and name Markdown files without their extension.

The command's arguments are given at the end of this text.

## 1. Parse the arguments

| Argument | Meaning |
|---|---|
| *(none)* | The whole API of the project in the current directory. |
| `--diff [base]` | Only what the current branch changes compared with `base` (default: the remote's default branch, e.g. `origin/main`). Include uncommitted changes. |
| `--errors-only` | Report Errors only; skip Warnings and Suggestions. |
| `--out <file>` | Also write the report to this file. |
| anything else | A scope: a controller (`OrderController`), an endpoint (`POST /orders`), a package or a path. |

If something is ambiguous (two controllers match), pick the most likely one and say so in the report rather than stopping to ask — this command may run unattended.

## 2. Settle the scope for a diff

With `--diff`:

1. The changed files are those that differ between the point where the branch left `base` and the working tree, plus new files not yet committed.
2. In scope: every endpoint whose controller changed, plus every endpoint that reads or returns a changed DTO, calls a changed service/repository method, or is affected by a changed advice, security config, Jackson/MVC config or an application configuration file. Use the main skill's inventory step and a search for the changed types to find them.
3. Do the mechanical checks from the main skill's step 4 on the changed files first; they're where a change most often slips.
4. Review the endpoints in scope with the full workflow — the main skill's checklist (plus `kotlin`/`webflux` when they apply), opening detail files to settle specific findings. A diff is a smaller scope, not a lighter check. Look at the rest of the API only to judge consistency (a new endpoint that breaks an existing convention).
5. For every new or changed write endpoint, write down which authorization check it performs (e.g. `requireOwned` + `requireInSave`) and which check the existing write endpoints on the same kind of resource perform (e.g. `requireManagedClub`). A new endpoint with a weaker check than its siblings is an Error even when the code compiles and the save-level ownership is right. New endpoints are where these gaps appear.

If nothing in the diff touches the API (no controllers, DTOs, services they call, or web/security config), say so in one line and stop.

## 3. Report

Use the main skill's report format, with **Scope** naming the base and the number of changed files. With `--errors-only`, keep only the Errors section and the inventory rows that have an Error. In a diff review, mark findings that existed before this change as "pre-existing" (check the file's history or compare with the base) and keep them out of the counts in the summary — a pull request shouldn't be blamed for old code, but the reader should know about it.

Write the report to `--out` if given, and always show it in the final message.

## 4. Report only

This command reads and reports. It never sends the report anywhere: no pull-request comments, no files sent anywhere, no messages. Never approve, request changes, merge, push or edit code from it. If the user asks to share the findings, write them with `--out` and leave sending them to the user or to their own workflow.
