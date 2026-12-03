"""Shared helpers for the script tests: run a repo script as a subprocess, isolated (-I)."""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def script(*parts):
    return os.path.join(ROOT, *parts)


def run(path, *args, cwd=None):
    return subprocess.run([sys.executable, "-I", path, *args], capture_output=True, text=True,
                          cwd=cwd, timeout=120)


def write(base, rel, text):
    path = os.path.join(base, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path
