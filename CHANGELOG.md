# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions will follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

There are no version tags yet. Until the first one, entries are grouped by the date the pull request was merged, in Brasília time (UTC−3). When the first version is tagged, the **Unreleased** section becomes that version.

## [Unreleased]

### Added
- Install as a Claude Code plugin: `.claude-plugin/marketplace.json` lists the five skills (`/plugin install qa-skills --marketplace Marina-Gajego/qa-skills`).
- `CHANGELOG.md` and `SECURITY.md`.
- Pull request template with the CONTRIBUTING checklist (#6).
- Static CI with no agent and no API key: repository rules (`scripts/validate_skills.py`), the official `skills-ref validate`, unit tests of the helper scripts and an internal link check (#7).
- Reproducible evals: the cases that pointed to a local path now clone public test repos at a fixed commit (#8).
- Trigger evals (`evals/triggers.json`) for all five skills (#8).
- New eval cases: 5 for `bug-report-writer` and 3 for `exploratory-testing`, including a warning when the Playwright MCP isn't connected (#8).
- `evals/RESULTS.md` with the benchmark numbers for `test-design`, `test-automation` and `bug-report-writer` (#8).
- First full eval run (2026-12-10): trigger evals for all five skills (18–20 of 20 correct, no false positives), `bug-report-writer` with and without the skill (92% vs 72%), and `exploratory-testing` sessions on a real web app and API (`RESULTS.md` for every skill).
- `scripts/run_trigger_evals.py` and `scripts/grade_transcript.py` to run trigger evals and grade sessions `claude plugin eval` can't run, locally.

### Changed
- `test-design`, `test-automation`, `test-stack-discovery` and `exploratory-testing` descriptions shortened to at most 1024 characters, the Agent Skills limit (#6).

### Fixed
- The exploratory LunarPass eval can log in: its setup copies the test users' `.env` when `LUNARPASS_TESTS_ENV` is set.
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
