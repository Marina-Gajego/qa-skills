import os
import tempfile
import unittest

from tests.helpers import run, script, write

VALIDATE = script("scripts", "validate_skills.py")

SKILL_MD = """---
name: demo-skill
description: 'Does one QA job: a demo. Use whenever the user''s request says "demo".'
---

# Demo

Read references/labels.md and references/guide.md.
"""
LABELS = "# Labels\n\n| en | pt-BR | es |\n|---|---|---|\n| Title | Título | Título |\n"
CASE_YAML = 'schema_version: "1.1"\nname: happy-path\nexpected_outcome: |\n  A demo.\n'


def valid_repo(base):
    write(base, "skills/demo-skill/SKILL.md", SKILL_MD)
    write(base, "skills/demo-skill/references/labels.md", LABELS)
    write(base, "skills/demo-skill/references/guide.md", "# Guide\n")
    write(base, "skills/demo-skill/evals/happy-path/prompt.md", "---\nmax_turns: 5\n---\n\ndo the demo\n")
    write(base, "skills/demo-skill/evals/happy-path/case.yaml", CASE_YAML)
    write(base, "skills/demo-skill/evals/happy-path/graders/01-check.md", "---\ntype: llm\n---\n\nok\n")
    os.makedirs(os.path.join(base, ".claude", "skills"))
    os.symlink("../../skills/demo-skill", os.path.join(base, ".claude", "skills", "demo-skill"))
    # workspaces are ignored
    write(base, "skills/demo-skill-workspace/notes.md", "/Users/someone/notes\n")


class ValidateSkillsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = self.tmp.name
        valid_repo(self.base)

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self):
        return run(VALIDATE, self.base)

    def assert_error(self, fragment):
        result = self.validate()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(fragment, result.stdout)

    def test_valid_repo_passes(self):
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("all checks passed", result.stdout)

    def test_description_over_1024_characters(self):
        write(self.base, "skills/demo-skill/SKILL.md", SKILL_MD.replace("a demo.", "a demo. " + "x" * 1024))
        self.assert_error("description has 1")

    def test_unquoted_colon_is_invalid_yaml(self):
        write(self.base, "skills/demo-skill/SKILL.md",
              SKILL_MD.replace("""description: 'Does one QA job: a demo. Use whenever the user''s request says "demo".'""",
                               "description: Does one QA job: a demo."))
        self.assert_error("`description` contains `: ` or ` #` without quotes")

    def test_name_differs_from_folder(self):
        write(self.base, "skills/demo-skill/SKILL.md", SKILL_MD.replace("name: demo-skill", "name: demo"))
        self.assert_error("name `demo` differs from the folder name `demo-skill`")

    def test_missing_frontmatter(self):
        write(self.base, "skills/demo-skill/SKILL.md", "# Demo\n")
        self.assert_error("no YAML frontmatter")

    def test_skill_md_too_long(self):
        write(self.base, "skills/demo-skill/SKILL.md", SKILL_MD + "line\n" * 500)
        self.assert_error("keep it under 500")

    def test_cited_reference_missing(self):
        os.remove(os.path.join(self.base, "skills/demo-skill/references/guide.md"))
        self.assert_error("cites `references/guide.md`, which does not exist")

    def test_labels_without_three_languages(self):
        write(self.base, "skills/demo-skill/references/labels.md", "| en | pt-BR |\n|---|---|\n")
        self.assert_error("no table with `| en | pt-BR | es |` columns")

    def test_missing_symlink(self):
        os.remove(os.path.join(self.base, ".claude/skills/demo-skill"))
        self.assert_error("skills/demo-skill: no symlink in .claude/skills/")

    def test_broken_symlink(self):
        os.symlink("../../skills/gone", os.path.join(self.base, ".claude/skills/gone"))
        self.assert_error(".claude/skills/gone: points to `../../skills/gone`, which does not exist")

    def test_eval_without_graders(self):
        os.remove(os.path.join(self.base, "skills/demo-skill/evals/happy-path/graders/01-check.md"))
        self.assert_error("graders/ is missing or empty")

    def test_eval_without_prompt(self):
        os.remove(os.path.join(self.base, "skills/demo-skill/evals/happy-path/prompt.md"))
        self.assert_error("happy-path: prompt.md is missing")

    def test_case_name_differs_and_no_expected_outcome(self):
        write(self.base, "skills/demo-skill/evals/happy-path/case.yaml", "name: other\n")
        result = self.validate()
        self.assertIn("name `other` differs from the folder name `happy-path`", result.stdout)
        self.assertIn("no `expected_outcome`", result.stdout)

    def test_relative_paths_with_a_users_folder_are_not_absolute(self):
        write(self.base, "skills/demo-skill/evals/happy-path/prompt.md",
              "see src/test/resources/features/Users/SR01.feature and `services/Users/Get.java`\n")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_plugin_eval_results_folder_is_not_a_case(self):
        write(self.base, "skills/demo-skill/evals/results/2026-12-03/aggregate-result.json", "{}\n")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_triggers_json(self):
        path = "skills/demo-skill/evals/triggers.json"
        write(self.base, path, '[{"query": "a", "should_trigger": true}, {"query": "b", "should_trigger": false}]')
        self.assertEqual(self.validate().returncode, 0)
        write(self.base, path, '[{"query": "a", "should_trigger": true}]')
        self.assert_error("needs both should_trigger true and false cases")
        write(self.base, path, '[{"query": "a", "should_trigger": "yes"}, {"query": "b", "should_trigger": false}]')
        self.assert_error("item 0 needs a non-empty `query` and a boolean `should_trigger`")
        write(self.base, path, '[{"query": "a", "should_trigger": true}, {"query": "a", "should_trigger": false}]')
        self.assert_error("duplicated queries")
        write(self.base, path, "[oops")
        self.assert_error("invalid JSON")

    def test_absolute_paths_in_evals(self):
        for path in ("/Users/ana/repo", "/home/ana/repo", "C:\\Users\\ana\\repo", "`/Users/ana/x`"):
            with self.subTest(path=path):
                write(self.base, "skills/demo-skill/evals/happy-path/prompt.md", f"no meu repo {path} automatiza\n")
                self.assert_error("prompt.md:1: machine-specific absolute path")


if __name__ == "__main__":
    unittest.main()
