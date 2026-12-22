# Privacy policy

*Last updated: 22 December 2026*

This policy covers Spring API Validator: the Claude Code plugin, the standalone quick checker and the GitHub Action in the [filipelinemburger/spring-boot-api-validator](https://github.com/filipelinemburger/spring-boot-api-validator) repository. "The maintainer" is the owner of that repository.

## Summary

The maintainer doesn't collect, receive, store or sell your code, your review reports or any personal data through this software. It has no telemetry, no analytics, no accounts and no server of its own.

The plugin works inside Claude Code, so the code it reviews is processed by the AI provider you use with Claude Code, under your agreement with that provider.

## The plugin

**What it reads.** During a review, Claude Code reads the parts of your project the review needs: source code, build files, configuration, database migrations, API specifications and, for a branch review, the repository's history. Configuration files can contain secrets. Keep real credentials out of the project, or use Claude Code's permission settings to block files you don't want read.

**Where that goes.** Claude Code sends what it reads to the AI model that does the review. This is how Claude Code works with or without this plugin. By default the provider is Anthropic. See Anthropic's [privacy policy](https://www.anthropic.com/legal/privacy) and [how Claude Code uses data](https://code.claude.com/docs/en/data-usage), which cover retention, model training and your choices. If you use Claude Code through another provider, or use the skill with another agent such as Codex, that provider's terms apply instead.

**What it writes.** The report appears in your conversation. It is saved to a file only if you ask for one. The plugin's instructions tell Claude never to send the report anywhere.

**The optional runtime check.** If you ask for or approve one, Claude may start your application on your machine and send requests to it, or to a test environment you name. Your application may then connect to the services in its own configuration.

## The quick checker

The checker is a Python program that runs on your machine. It reads your project's files and prints its findings. It makes no network requests.

## The GitHub Action and example workflows

These run in your own GitHub account, on the runner you choose. The maintainer has no access to them.

- **Quick check**: fetches the base branch from your own repository, then writes findings to the job's log, annotations and summary. Anyone who can see your workflow runs can see them.
- **Code scanning example**: uploads the findings to GitHub code scanning in your repository.
- **Claude review example**: sends the code under review to Anthropic with the API key you provide, and posts the findings as comments on your pull request.

GitHub handles this data under its [privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

## What the maintainer can see

- **What you post.** Issues, comments and pull requests in the repository are public and show your GitHub username. They are used only to answer you and improve the project. You can edit or delete your own comments. To have an issue removed, ask in that issue.
- **Totals.** GitHub, and any directory that lists the plugin, may show the maintainer total figures such as page views, clones or installs. The maintainer doesn't use them to identify anyone.

## How long data is kept

The maintainer holds no data from your use of the software, so there is nothing to keep or delete. Issues and comments stay on GitHub until you or the maintainer removes them. Your AI provider and GitHub keep data for the periods set in their own policies, linked above. Reports saved on your machine stay there until you delete them.

## Changes

Changes to this policy are published in this file, with a new date at the top. The file's history in the repository shows every earlier version.

## Questions

[Open an issue](https://github.com/filipelinemburger/spring-boot-api-validator/issues), without including personal or confidential information. See [Support](SUPPORT.md).
