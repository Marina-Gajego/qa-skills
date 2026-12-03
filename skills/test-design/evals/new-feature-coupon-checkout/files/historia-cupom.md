# SHOP-214 — Aplicar cupom de desconto no carrinho

**Como** cliente da loja, **quero** aplicar um cupom de desconto no carrinho **para** pagar menos na compra.

## Regras de negócio
- RN1 — O código do cupom tem de 6 a 12 caracteres, apenas letras e números.
- RN2 — O desconto é percentual, cadastrado no cupom, entre 5% e 50%.
- RN3 — O cupom só pode ser aplicado em carrinhos com valor total a partir de R$ 100,00 (antes do desconto).
- RN4 — Cada cliente pode usar o mesmo cupom apenas uma vez.
- RN5 — Um cupom tem validade (data/hora de início e fim). Fora da validade, ele não pode ser aplicado.
- RN6 — Apenas um cupom por carrinho. Aplicar um novo cupom substitui o anterior.
- RN7 — Ao finalizar o pedido, o uso do cupom é registrado para o cliente.
- RN8 — A validação do cupom deve ser rápida.

## Critérios de aceite
- CA1 — Dado um carrinho de R$ 150,00 e o cupom "PROMO10" (10%) válido, ao aplicar, o total exibido passa a ser R$ 135,00 e aparece a mensagem "Cupom aplicado com sucesso".
- CA2 — Com carrinho abaixo de R$ 100,00, ao aplicar um cupom válido, a API responde 422 com `{"message": "Valor mínimo para uso de cupom: R$ 100,00"}`.
- CA3 — Cupom inexistente: a API responde 404 com `{"message": "Cupom não encontrado"}`.
- CA4 — Cupom já usado pelo cliente: a API responde 409 com `{"message": "Você já utilizou este cupom"}`.
- CA5 — Cupom expirado: a API responde 422 com `{"message": "Cupom expirado"}`.
- CA6 — Código com formato inválido (tamanho ou caracteres): a API responde 400 com `{"message": "Código de cupom inválido"}`.

## Contrato da API
`POST /api/carts/{cartId}/coupon` — requer token do cliente dono do carrinho.

Request:
```json
{ "code": "PROMO10" }
```
Response 200:
```json
{ "cartId": "c-123", "subtotal": 150.00, "discountPercent": 10, "discount": 15.00, "total": 135.00, "couponCode": "PROMO10" }
```
Erros: 400, 401 (sem token ou token inválido), 404, 409, 422 — mensagens conforme os critérios de aceite.

## Modelo de dados
- `coupons` (id, code UNIQUE, discount_percent, starts_at, ends_at, status ENUM('ACTIVE','DISABLED'), created_at)
- `carts` (id, customer_id, subtotal, coupon_id NULL, discount, total)
- `coupon_usages` (id, coupon_id FK, customer_id FK, order_id FK, used_at) — UNIQUE(coupon_id, customer_id)

## Tela
Na tela do carrinho, abaixo do resumo do pedido, há o campo "Cupom de desconto" e o botão "Aplicar". O desconto aparece como linha "Desconto (PROMO10) — R$ 15,00" no resumo.
