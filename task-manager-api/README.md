# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Organizada em MVC: `routes/` (mapeamento HTTP), `controllers/` (fluxo da requisição), `services/` (regras de negócio e transações), `models/` (entidades e regras de domínio), `schemas/` (validação e serialização), `middlewares/` (autenticação e erros), com `app_factory.py` como composition root.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Configuração

As configurações vêm de variáveis de ambiente ou de um arquivo `.env` (copie `.env.example`). Principais:

| Variável | Padrão | Observação |
|---|---|---|
| `SECRET_KEY` | — | Assina os tokens. Sem ela, em desenvolvimento é gerada uma chave aleatória por processo (tokens deixam de valer a cada reinício); com `APP_ENV=production` a aplicação não sobe sem ela |
| `HOST` / `PORT` | `0.0.0.0` / `5000` | |
| `FLASK_DEBUG` | `0` | Debug desligado por padrão |
| `DATABASE_URL` | `sqlite:///tasks.db` | |
| `SMTP_*` | vazio | Notificações de atribuição de task por e-mail; desligadas enquanto não configuradas |

## Autenticação

`POST /login` devolve um `token`. Envie-o nas demais rotas no cabeçalho `Authorization: Bearer <token>`.

- Públicas: `GET /health`, `GET /`, `POST /login`, `POST /users` (cadastro com role `user`).
- Exigem token: todas as demais.
- Exigem admin: `DELETE /users/<id>`, criar usuário com role diferente de `user`, alterar `role`/`active` ou dados de outro usuário.

Usuários do seed: `joao@email.com` / `1234` (admin), `maria@email.com` / `abcd` (user), `pedro@email.com` / `pass` (manager).
