# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html). One version covers the whole repository:
- **minor** (1.1.0) for a new skill or a new capability of an existing one;
- **patch** (1.0.1) for fixes;
- **major** (2.0.0) for changes that break existing users, such as renaming a skill or changing the `.qa-skills/` format.

Each pull request adds its line under **Unreleased**; a release turns that section into the new version. Entries before 1.0.0 are grouped by the date the pull request was merged, in Brasília time (UTC−3).

## [Unreleased]

## [1.1.1] - 2026-12-24

Fixes from the first judged runs of `test-stack-discovery` and `test-automation`: both are at 1.1.1; the other skills are unchanged.

### Changed
- `test-stack-discovery`: checks for existing `.qa-skills/` files in the test repo (not the working directory), and `inventory.py` flags them, so they're never overwritten; the reply shows what changed from the existing files before asking to replace them; the questions are one continuous numbered list and only a one-sentence closing follows them; the uncertainties get one line in the summary; the product README's one-time setup, start command and port are recorded in layouts A/B, and in layout C the environment question is asked even when the test repo's README describes a start command; recipe skeletons start with their imports. First judged run of its behavior evals: 97% with the skill vs 25% without (see its `RESULTS.md`) (#16).
- `test-automation`: the test file is written in its own step and listed with the runner before any implementation, also without the discovery files; static checks always run and are reported, with a type-check from the npx cache when the repo has no `typescript`; tests run in the foreground; the delivery gives the source (`path:line`) or `assumption` for each expected result. Evals with the tests run against the real apps: 94% (see its `RESULTS.md`) (#16).

### Fixed
- Evals: `scripts/grade_transcript.py` shows the judge the code and feature files the session wrote, not only Markdown, no longer counts files the setup script cloned, and gives the judge the final reply with a scripted word count (judges miscounted replies of 300–600 words as over 700); the setup scripts retry `git clone`; the LunarPass cases read local paths from a gitignored `.evals.env` because `claude plugin eval` doesn't pass environment variables to them (#16).

## [1.1.0] - 2026-12-17

Fixes for the gaps the first full eval run found: `bug-report-writer`, `exploratory-testing` and `test-stack-discovery` are at 1.1.0; `test-design` and `test-automation` stay at 1.0.0.

### Added
- `metadata.version` in every skill's frontmatter: the release in which the skill last changed. The validator checks the format and that it isn't newer than the plugin version (#13).
- The validator warns when a skill's description, body or `references/` changed after its last `evals/RESULTS.md` (#13).
- `bug-report-writer` can open the issue through an authenticated `gh` or `glab` CLI, not only a tracker MCP; still only after the user confirms the report (#14).

### Changed
- `bug-report-writer`: the description also triggers on "open an issue" / "abre uma issue"; Environment marks environment, product version and platform as not provided when missing; steps never add navigation or split one described action; the closing question starts with "where"; severity justifications carry no hedges or unstated consequences (evals: 96% vs 67% without the skill) (#14).
- `exploratory-testing`: one chat message before the first action on the product (what was found + preflight); every defect states its reproduction count and cites numbered evidence files that exist (text evidence too), or says why there are none; API defects quote the response body; "may be intentional" findings go to Questions and each finding goes in one section only; test data is checked against the product before it's listed; Not covered and Next charters are mandatory in the report; bug-report-writer is always offered. Known limitation: on the web eval the opening summary is often skipped (see its `RESULTS.md`) (#14).
- `test-stack-discovery`: the description also triggers on Portuguese requests to analyze a test repository or check whether it follows POM/OOP (#14).

## [1.0.0] - 2026-12-11

First versioned release: five skills (`test-stack-discovery`, `test-design`, `test-automation`, `exploratory-testing`, `bug-report-writer`), installable as a Claude Code plugin, with static CI and published eval results.

### Added
- Install as a Claude Code plugin: `.claude-plugin/marketplace.json` lists the five skills (`/plugin install qa-skills --marketplace Marina-Gajego/qa-skills`) (#9).
- `CHANGELOG.md` and `SECURITY.md` (#9).
- `docs/evals.md`: when to run evals locally, which ones, and how to record the results (#10).
- Pull request template with the CONTRIBUTING checklist (#6).
- Static CI with no agent and no API key: repository rules (`scripts/validate_skills.py`), the official `skills-ref validate`, unit tests of the helper scripts and an internal link check (#7).
- Reproducible evals: the cases that pointed to a local path now clone public test repos at a fixed commit (#8).
- Trigger evals (`evals/triggers.json`) for all five skills (#8).
- New eval cases: 5 for `bug-report-writer` and 3 for `exploratory-testing`, including a warning when the Playwright MCP isn't connected (#8).
- `evals/RESULTS.md` with the benchmark numbers for `test-design`, `test-automation` and `bug-report-writer` (#8).
- First full eval run (2026-12-10): trigger evals for all five skills (18–20 of 20 correct, no false positives), `bug-report-writer` with and without the skill (92% vs 72%), and `exploratory-testing` sessions on a real web app and API (`RESULTS.md` for every skill) (#11).
- `scripts/run_trigger_evals.py` and `scripts/grade_transcript.py` to run trigger evals and grade sessions `claude plugin eval` can't run, locally (#11).

### Changed
- `test-design`, `test-automation`, `test-stack-discovery` and `exploratory-testing` descriptions shortened to at most 1024 characters, the Agent Skills limit (#6).

### Fixed
- The exploratory LunarPass eval can log in: its setup copies the test users' `.env` when `LUNARPASS_TESTS_ENV` is set (#11).
- The `exploratory-testing` and `test-stack-discovery` frontmatter was invalid YAML for strict parsers (#6).

## 2026-12-03

### Added
- `test-design` skill: plans the tests for a story, feature or change from its documents, with visible test design techniques, Gherkin cases with concrete data and open questions with owners; blocks without a requirement document (#5).

## 2026-10-27

### Added
- `test-automation` skill: writes new automated tests the way the team already does, test case first, reusing existing steps, page objects and helpers (#3).

### Changed
- Docs on how the skills fit together, repository layout and contributing steps (#4).

## 2026-10-26

### Changed
- `test-stack-discovery` runs in focused sessions that each write one file in `.qa-skills/` (#2).

## 2026-10-20

### Changed
- `exploratory-testing` refined after real sessions on web apps and APIs (#1).

## 2026-10-06

### Added
- First skills: `bug-report-writer`, `exploratory-testing` (with the Playwright MCP) and `test-stack-discovery`.
- Issue templates, CONTRIBUTING and README.

[Unreleased]: https://github.com/Marina-Gajego/qa-skills/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/Marina-Gajego/qa-skills/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/Marina-Gajego/qa-skills/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Marina-Gajego/qa-skills/releases/tag/v1.0.0
