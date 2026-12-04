import { test, expect } from '@playwright/test';

test('cliente finaliza pedido com boleto', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('E-mail').fill('comprador.qa@lojateste.com.br');
  await page.getByLabel('Senha').fill(process.env.QA_PASSWORD!);
  await page.getByRole('button', { name: 'Entrar' }).click();
  await page.goto('/produto/TENIS-RUN-42');
  await page.getByRole('button', { name: 'Adicionar ao carrinho' }).click();
  await page.goto('/checkout');
  await page.getByLabel('Boleto bancário').check();
  await page.getByRole('button', { name: 'Finalizar pedido' }).click();
  await expect(page.getByTestId('order-confirmation')).toBeVisible();
});
