# PED-310 — Atualização de status do pedido

Como operador do centro de distribuição, quero atualizar o status dos pedidos para que o cliente acompanhe a entrega.

## Status e transições permitidas
| De | Para | Quem pode |
|---|---|---|
| CRIADO | PAGO | sistema (confirmação do pagamento) |
| CRIADO | CANCELADO | cliente ou operador |
| PAGO | SEPARADO | operador |
| PAGO | CANCELADO | operador (gera estorno) |
| SEPARADO | ENVIADO | operador (exige código de rastreio) |
| ENVIADO | ENTREGUE | sistema (retorno da transportadora) |

Qualquer outra transição é inválida.

## API
`PATCH /api/orders/{id}/status` — body `{ "status": "ENVIADO", "trackingCode": "BR123456789" }`
- 200 com o pedido atualizado.
- 409 `{"message": "Transição de status inválida"}` para transição não permitida.
- 422 `{"message": "Código de rastreio obrigatório"}` ao mudar para ENVIADO sem `trackingCode`.
- 403 quando o perfil não pode fazer a transição.

## Evento
A cada mudança de status é publicado na fila `order.status-changed` o evento:
`{ "orderId": "...", "from": "PAGO", "to": "SEPARADO", "changedBy": "operador:123", "changedAt": "ISO-8601" }`

## E-mail
O cliente recebe e-mail quando o pedido vai para ENVIADO (com o código de rastreio) e para ENTREGUE.

## Banco
`orders.status`, `orders.tracking_code`, `order_status_history (order_id, from_status, to_status, changed_by, changed_at)`.

## Estorno
Cancelar um pedido PAGO dispara o estorno no gateway de pagamento.
