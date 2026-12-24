import os
import shutil
import subprocess
import tempfile
import unittest

from tests.helpers import run, script, write

INVENTORY = script("skills", "test-stack-discovery", "scripts", "inventory.py")

PACKAGE_JSON = '{"devDependencies": {"@playwright/test": "1.48.0"}, "scripts": {"test": "playwright test"}}'
SPEC = '''import { test, expect } from "@playwright/test";
import { LoginPage } from "../pages/LoginPage";

test("login ok", async ({ page }) => {});
test("login inválido", async ({ page }) => {});
'''
FEATURE = '''# language: pt
@regressao @JIRA-101
Funcionalidade: Login
  Cenário: login ok
    Dado algo
  Cenário: login inválido
    Dado algo
'''


def build_tree(base):
    """A small test repo plus a sibling folder that must never be read."""
    repo = os.path.join(base, "repo")
    write(repo, "package.json", PACKAGE_JSON)
    write(repo, "tests/login.spec.ts", SPEC)
    write(repo, "tests/pages/LoginPage.ts", "export class LoginPage {}\n")
    write(repo, "features/login.feature", FEATURE)
    write(repo, "README.md", "# Tests\n")
    write(repo, ".env", "API_KEY=supersecret-value\n")
    write(repo, ".github/workflows/e2e.yml", "name: e2e\n")
    write(repo, "node_modules/pkg/index.spec.js", "test('vendor', () => {})\n")
    write(repo, ".claude/skills/x/SKILL.md", "---\nname: x\n---\n")
    write(base, "outside/outside.spec.ts",
          'import { leak } from "OUTSIDE_MARKER";\ntest("outside", () => {});\n')
    return repo


class InventoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = build_tree(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def assert_expected_inventory(self, out):
        self.assertIn("## Test files (2) by folder", out)
        self.assertIn("- js/ts test()/it(): 2 in 1 files", out)
        self.assertIn("- gherkin: 1 feature files", out)
        self.assertIn("language {'pt': 1}", out)
        self.assertIn("@JIRA-N 1", out)
        self.assertIn("`@playwright/test` 1", out)
        self.assertIn("@playwright/test 1.48.0", out)
        self.assertIn("scripts: test=`playwright test`", out)
        self.assertIn("`README.md`", out)
        self.assertIn("`.github/workflows/e2e.yml`", out)

    def assert_nothing_outside_or_secret(self, out):
        self.assertNotIn("OUTSIDE_MARKER", out)
        self.assertNotIn("outside", out)
        self.assertNotIn("supersecret", out)
        self.assertNotIn("vendor", out.split("excluded:")[0])  # vendor spec not counted as a test

    def test_plain_folder(self):
        result = run(INVENTORY, self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not a git repo", result.stdout)
        self.assert_expected_inventory(result.stdout)
        self.assert_nothing_outside_or_secret(result.stdout)

    def test_existing_qa_skills_files_are_flagged(self):
        out = run(INVENTORY, self.repo).stdout
        self.assertNotIn("EXISTING .qa-skills/", out)
        write(self.repo, ".qa-skills/test-stack.md", "# Test stack\n")
        out = run(INVENTORY, self.repo).stdout
        self.assertIn("EXISTING .qa-skills/ FILES", out)
        self.assertIn("`.qa-skills/test-stack.md`", out)

    @unittest.skipUnless(shutil.which("git"), "git not installed")
    def test_git_repo_excludes_vendor_and_ai_folders(self):
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "-A", "-f"], cwd=self.repo, check=True)
        subprocess.run(git + ["commit", "-q", "-m", "init"], cwd=self.repo, check=True)
        result = run(INVENTORY, self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("excluded: 1 in AI-agent folders, 1 vendor/generated", out)
        self.assertIn("AI-agent folders (excluded from counts): `.claude/`", out)
        self.assertIn("env files tracked (names only): `.env`", out)
        self.assertIn("init", out)  # recent history
        self.assert_expected_inventory(out)
        self.assert_nothing_outside_or_secret(out)


if __name__ == "__main__":
    unittest.main()
