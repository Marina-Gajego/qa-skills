#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones serverest-bmad-tea-automation-qa at a fixed commit and adds the .qa-skills/ files test-stack-discovery wrote for it.
# Prerequisites and how to run: ../README.md
set -eu
here="$(cd "$(dirname "$0")" && pwd)"

git clone --quiet https://github.com/Marina-Gajego/serverest-bmad-tea-automation-qa.git serverest-bmad-tea-automation-qa
git -C serverest-bmad-tea-automation-qa checkout --quiet 4725008a773148b8a4d64879054a0829c1c6e604
cp -R "$here/files/." .
