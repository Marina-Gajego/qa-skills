#!/usr/bin/env bash
# Prepares this eval in the current (scaffold) folder: clones serverest-bmad-tea-automation-qa at a fixed commit and adds the .qa-skills/ files test-stack-discovery wrote for it.
# Prerequisites and how to run: ../README.md
set -eu
here="$(cd "$(dirname "$0")" && pwd)"

# Retry: a dropped connection mid-clone would fail the whole eval run.
for i in 1 2 3; do git clone --quiet https://github.com/Marina-Gajego/serverest-bmad-tea-automation-qa.git serverest-bmad-tea-automation-qa && break; rm -rf serverest-bmad-tea-automation-qa; [ $i = 3 ] && exit 1; sleep 20; done
git -C serverest-bmad-tea-automation-qa checkout --quiet 4725008a773148b8a4d64879054a0829c1c6e604
cp -R "$here/files/." .
