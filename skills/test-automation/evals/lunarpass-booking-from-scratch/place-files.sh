#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones LunarPassTests at a fixed commit and adds the .qa-skills/ files test-stack-discovery wrote for it.
# Prerequisites and how to run: ../README.md
set -eu
# `claude plugin eval` doesn't pass environment variables to this script, so values not set
# in the environment are read from the repo root's .evals.env (gitignored), e.g.
#   LUNARPASS_APP_DIR=/path/to/LunarPass
root="$(cd "$(dirname "$0")/../../../.." && pwd)"
if [ -f "$root/.evals.env" ]; then
  while IFS='=' read -r k v; do
    case "$k" in LUNARPASS_APP_DIR|LUNARPASS_TESTS_ENV) [ -z "${!k:-}" ] && export "$k=$v" ;; esac
  done < "$root/.evals.env"
fi
here="$(cd "$(dirname "$0")" && pwd)"

# Retry: a dropped connection mid-clone would fail the whole eval run.
for i in 1 2 3; do git clone --quiet https://github.com/Marina-Gajego/lunarpass-playwright-tests.git LunarPassTests && break; rm -rf LunarPassTests; [ $i = 3 ] && exit 1; sleep 20; done
git -C LunarPassTests checkout --quiet e7b1702b828a57c84d0fe2734308addbaecae2da
cp -R "$here/files/." .

# The LunarPass app is a course package that can't be redistributed: link your own copy
# as a sibling folder, like Metodo-ADT/LunarPass next to Metodo-ADT/LunarPassTests.
if [ -n "${LUNARPASS_APP_DIR:-}" ] && [ -d "$LUNARPASS_APP_DIR" ]; then
  ln -s "$(cd "$LUNARPASS_APP_DIR" && pwd)" LunarPass
else
  echo "warning: LUNARPASS_APP_DIR not set or not a folder; the agent can't read the product or run the app" >&2
fi
# .env of the test repo (DATABASE_URL, users), only needed to run the generated tests
if [ -n "${LUNARPASS_TESTS_ENV:-}" ]; then cp "$LUNARPASS_TESTS_ENV" LunarPassTests/.env; fi
# dependencies, so type-checks and `playwright test --list` work
if command -v yarn >/dev/null 2>&1; then (cd LunarPassTests && yarn install --frozen-lockfile --silent); fi
