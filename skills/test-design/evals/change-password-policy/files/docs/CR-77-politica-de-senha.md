# CR-77 — Nova política de senha no cadastro e na troca de senha

## Contexto
Hoje o cadastro aceita senhas a partir de 6 caracteres, sem outras exigências. A auditoria de segurança pediu uma política mais forte.

## Mudança
- M1 — Senha nova (no cadastro e na troca de senha) deve ter de 8 a 64 caracteres.
- M2 — Deve conter ao menos uma letra maiúscula e ao menos um número.
- M3 — Se a senha não atender M1 ou M2, a API responde 400 com `{"message": "A senha deve ter entre 8 e 64 caracteres, com ao menos uma letra maiúscula e um número"}`.
- M4 — Usuários já cadastrados com senhas antigas continuam fazendo login normalmente. A nova regra vale para eles só quando trocarem a senha.
- M5 — Endpoints afetados: `POST /api/users` (cadastro) e `PUT /api/users/me/password` (troca de senha, body `{ "currentPassword": "...", "newPassword": "..." }`).

## Fora do escopo
- Login (`POST /api/login`) não muda.
- Recuperação de senha por e-mail fica para outra CR.
