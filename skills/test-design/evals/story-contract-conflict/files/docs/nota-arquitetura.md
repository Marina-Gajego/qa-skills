# Nota de arquitetura — Cadastro de clientes
- O endpoint POST /api/customers deve atender p95 ≤ 300 ms com 50 requisições por segundo sustentadas por 10 minutos.
- O CPF é armazenado em `customers.cpf` (CHAR(11), UNIQUE).
