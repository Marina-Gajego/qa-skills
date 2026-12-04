#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones LunarPassTests at a fixed commit.
# Prerequisites and how to run: ../README.md
set -eu
here="$(cd "$(dirname "$0")" && pwd)"

git clone --quiet https://github.com/Marina-Gajego/lunarpass-playwright-tests.git LunarPassTests
git -C LunarPassTests checkout --quiet e7b1702b828a57c84d0fe2734308addbaecae2da

# The LunarPass app is a course package that can't be redistributed: link your own copy
# as a sibling folder, like Metodo-ADT/LunarPass next to Metodo-ADT/LunarPassTests.
if [ -z "${LUNARPASS_APP_DIR:-}" ] || [ ! -d "$LUNARPASS_APP_DIR" ]; then
  echo "LUNARPASS_APP_DIR must point to your LunarPass app folder (see ../README.md)" >&2
  exit 1
fi
ln -s "$(cd "$LUNARPASS_APP_DIR" && pwd)" LunarPass
