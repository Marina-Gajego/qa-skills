# Security policy

## What counts as a security problem here

The skills in this repository are instructions and small read-only scripts, but they run inside AI agents that can reach real systems. Report it privately if a skill or script could:

- leak secrets: copy tokens, passwords, `.env` values or tracker credentials into chat, reports, `.qa-skills/` files or tickets;
- change something it shouldn't: write outside the folders it documents, run commands the user didn't ask for, or change shared or production environments without asking;
- be steered by untrusted content: make an agent follow instructions found in a page, API response, log or document it was only meant to read;
- send data somewhere unexpected: to an external service, MCP server or tracker the user didn't choose.

Wrong or invented test content (a bad expected result, an invented step) is a quality bug, not a security problem: open a normal issue for it.

## How to report

Use **[Report a vulnerability](https://github.com/Marina-Gajego/qa-skills/security/advisories/new)** in this repository's Security tab. It opens a private advisory that only the maintainer can see. Please don't open a public issue for security problems.

Include:
- the skill and file involved;
- the agent and model you used;
- what you asked;
- what happened;
- how to reproduce it.

Remove real credentials and customer data from anything you send.

## What to expect

This is a project maintained by one person in their spare time:
- you'll get an answer as soon as possible;
- confirmed problems are fixed in the skill and noted in [CHANGELOG.md](CHANGELOG.md);
- you'll be credited if you want.

## Supported versions

Only the latest version on `main` is supported.
