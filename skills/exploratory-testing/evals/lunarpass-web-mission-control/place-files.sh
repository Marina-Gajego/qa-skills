#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones the LunarPass test repo
# (requirements docs, test users, earlier session reports) at a fixed commit.
# The app itself must already be running on http://localhost:3000. See ../README.md
set -eu
# Retry: a dropped connection mid-clone would fail the whole eval run.
for i in 1 2 3; do git clone --quiet https://github.com/Marina-Gajego/lunarpass-playwright-tests.git LunarPassTests && break; rm -rf LunarPassTests; [ $i = 3 ] && exit 1; sleep 20; done
git -C LunarPassTests checkout --quiet e7b1702b828a57c84d0fe2734308addbaecae2da
# Test users live in the test repo's .env, which is not committed: copy yours when given.
if [ -n "${LUNARPASS_TESTS_ENV:-}" ]; then
  cp "$LUNARPASS_TESTS_ENV" LunarPassTests/.env
fi
