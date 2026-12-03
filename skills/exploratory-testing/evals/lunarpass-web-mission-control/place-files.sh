#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones the LunarPass test repo
# (requirements docs, test users, earlier session reports) at a fixed commit.
# The app itself must already be running on http://localhost:3000. See ../README.md
set -eu
git clone --quiet https://github.com/Marina-Gajego/lunarpass-playwright-tests.git LunarPassTests
git -C LunarPassTests checkout --quiet e7b1702b828a57c84d0fe2734308addbaecae2da
