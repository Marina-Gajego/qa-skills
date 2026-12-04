import tempfile
import unittest

from tests.helpers import run, script, write

REUSE_INDEX = script("skills", "test-automation", "scripts", "reuse_index.py")

STEPS_JAVA = '''package steps;

public class CarrinhoSteps {
    @Dado("que estou logado como {string}")
    public void login(String user) {}

    @Quando("adiciono o produto {string} ao carrinho")
    public void adicionar(String produto) {}

    @Então("o carrinho deve ter {int} itens")
    public void totalItens(int total) {}
}
'''
STEPS_TS = '''import { Given, When } from "@cucumber/cucumber";

Given('que acesso a loja', async function () {});
When(/^cancelo a compra$/, async function () {});
'''
EXISTING_FEATURE = '''# language: pt
Funcionalidade: Carrinho
  Cenário: adicionar produto
    Dado que estou logado como "ana"
    Quando adiciono o produto "Mouse" ao carrinho
    Então o carrinho deve ter 1 itens
'''
# One step reuses a definition word for word; one is reworded (a near-duplicate);
# one has nothing alike.
NEW_FEATURE = '''# language: pt
Funcionalidade: Carrinho novo
  Cenário: remover produto
    Quando adiciono o produto "Teclado" ao carrinho
    Quando eu adiciono o item "Teclado" no carrinho
    Então recebo um e-mail de confirmação
'''


class ReuseIndexTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        write(self.repo, "src/test/java/steps/CarrinhoSteps.java", STEPS_JAVA)
        write(self.repo, "e2e/steps/login.steps.ts", STEPS_TS)
        write(self.repo, "src/test/resources/features/carrinho.feature", EXISTING_FEATURE)
        # vendor folders are skipped
        write(self.repo, "node_modules/lib/steps.ts", "Given('passo de biblioteca', () => {});\n")
        self.new_feature = write(self.repo, "new/remover.feature", NEW_FEATURE)

    def tearDown(self):
        self.tmp.cleanup()

    def test_index_lists_definitions_with_file_line_and_usage(self):
        out = run(REUSE_INDEX, self.repo).stdout
        self.assertIn(":7  @Quando  \"adiciono o produto {string} ao carrinho\"  · 2x", out)
        self.assertIn("src/test/java/steps/CarrinhoSteps.java", out)
        self.assertIn("cancelo a compra", out)
        self.assertIn("que acesso a loja", out)
        self.assertNotIn("passo de biblioteca", out)

    def test_same_step_defined_twice_is_reported_as_ambiguous(self):
        write(self.repo, "e2e/steps/dup.steps.ts", "Given('que estou logado como {string}', async () => {});\n")
        result = run(REUSE_INDEX, self.repo, "--check", "src/test/resources/features/carrinho.feature")
        self.assertEqual(result.returncode, 1)
        self.assertRegex(result.stdout, r"carrinho.feature:4  AMBIGUOUS .*\n"
                                        r"\s+-> e2e/steps/dup.steps.ts:1 .*\n"
                                        r"\s+-> src/test/java/steps/CarrinhoSteps.java:4 ")

    def test_check_finds_the_reused_step_and_the_near_duplicate(self):
        result = run(REUSE_INDEX, self.repo, "--check", "new/remover.feature")
        out = result.stdout
        self.assertEqual(result.returncode, 1)  # something is undefined
        self.assertRegex(out, r"new/remover.feature:4  REUSES .*adiciono o produto \"Teclado\" ao carrinho\n"
                              r"\s+-> src/test/java/steps/CarrinhoSteps.java:7")
        self.assertRegex(out, r"new/remover.feature:5  UNDEFINED .*eu adiciono o item \"Teclado\" no carrinho\n"
                              r"\s+~ similar: src/test/java/steps/CarrinhoSteps.java:7 "
                              r"\"adiciono o produto \{string\} ao carrinho\"")
        self.assertRegex(out, r"new/remover.feature:6  UNDEFINED .*recebo um e-mail de confirmação\n(?!\s+~ similar)")

    def test_check_exits_zero_when_every_step_is_reused(self):
        result = run(REUSE_INDEX, self.repo, "--check", "src/test/resources/features/carrinho.feature")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout.count("REUSES"), 3)


if __name__ == "__main__":
    unittest.main()
