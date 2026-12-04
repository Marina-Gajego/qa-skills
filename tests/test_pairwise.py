import itertools
import json
import tempfile
import unittest

from tests.helpers import run, script, write

PAIRWISE = script("skills", "test-design", "scripts", "pairwise.py")


def generate(spec):
    with tempfile.TemporaryDirectory() as tmp:
        path = write(tmp, "params.json", json.dumps(spec))
        result = run(PAIRWISE, path)
    assert result.returncode == 0, result.stderr
    json_part = result.stdout.rsplit("\n\n", 1)[0]
    return json.loads(json_part), result.stdout


def covered_pairs(rows, names):
    return {((a, r[a]), (b, r[b])) for r in rows for a, b in itertools.combinations(names, 2)}


class PairwiseTest(unittest.TestCase):
    PARAMS = {
        "browser": ["Chrome", "Firefox", "Safari", "Edge"],
        "role": ["admin", "customer", "guest"],
        "payment": ["pix", "card", "boleto"],
        "device": ["desktop", "mobile"],
        "locale": ["pt-BR", "en", "es"],
    }

    def test_every_pair_appears_in_at_least_one_row(self):
        rows, _ = generate({"parameters": self.PARAMS})
        names = list(self.PARAMS)
        expected = {((a, va), (b, vb)) for a, b in itertools.combinations(names, 2)
                    for va in self.PARAMS[a] for vb in self.PARAMS[b]}
        self.assertEqual(expected - covered_pairs(rows, names), set())

    def test_far_fewer_rows_than_the_cartesian_product(self):
        rows, _ = generate({"parameters": self.PARAMS})
        product = 1
        for values in self.PARAMS.values():
            product *= len(values)  # 216
        self.assertLessEqual(len(rows), 20)
        self.assertLess(len(rows), product / 5)

    def test_excluded_combinations_never_appear_and_required_rows_do(self):
        exclude = [{"browser": "Safari", "payment": "boleto"}]
        require = [{"browser": "Chrome", "role": "admin", "payment": "pix", "device": "mobile", "locale": "es"}]
        rows, _ = generate({"parameters": self.PARAMS, "exclude": exclude, "require": require})
        self.assertFalse(any(r["browser"] == "Safari" and r["payment"] == "boleto" for r in rows))
        self.assertIn(require[0], rows)
        names = list(self.PARAMS)
        expected = {((a, va), (b, vb)) for a, b in itertools.combinations(names, 2)
                    for va in self.PARAMS[a] for vb in self.PARAMS[b]}
        expected.discard((("browser", "Safari"), ("payment", "boleto")))
        self.assertEqual(expected - covered_pairs(rows, names), set())

    def test_markdown_output_has_one_table_row_per_combination(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "params.json", json.dumps({"parameters": self.PARAMS}))
            md = run(PAIRWISE, path, "--markdown").stdout
            rows, _ = generate({"parameters": self.PARAMS})
        table = [line for line in md.splitlines() if line.startswith("| ") and not line.startswith("| #")]
        self.assertEqual(len(table), len(rows))


if __name__ == "__main__":
    unittest.main()
