# CAD-19 — Cadastro de cliente com CPF

## Critérios de aceite
- CA1 — CPF obrigatório, com 11 dígitos e dígitos verificadores válidos. Aceita com ou sem máscara (`123.456.789-09` ou `12345678909`) e grava sem máscara.
- CA2 — CPF inválido: 400 `{"message": "CPF inválido"}`.
- CA3 — CPF já cadastrado: 409 `{"message": "CPF já cadastrado"}`.
- CA4 — Nome obrigatório, de 3 a 120 caracteres.
- CA5 — Data de nascimento obrigatória; o cliente precisa ter 18 anos ou mais na data do cadastro (`{"message": "Cliente deve ser maior de idade"}`, 400).
