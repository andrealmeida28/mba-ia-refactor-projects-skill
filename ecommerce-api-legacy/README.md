# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Configuração

Variáveis de ambiente (veja `.env.example`; um arquivo `.env` na raiz é carregado automaticamente se existir):

| Variável | Padrão | Uso |
|---|---|---|
| `PORT` | `3000` | Porta HTTP |
| `DATABASE_PATH` | `:memory:` | Arquivo do SQLite |
| `PAYMENT_GATEWAY_KEY` | vazio | Chave do gateway (obrigatória com `NODE_ENV=production`) |
| `ADMIN_API_TOKEN` | vazio | Token das rotas administrativas (obrigatório em produção; sem ele as rotas admin respondem 401) |
| `LOG_LEVEL` | `info` | `debug`, `info`, `warn`, `error` |

As rotas `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem o cabeçalho `Authorization: Bearer <ADMIN_API_TOKEN>`.

## Arquitetura

```
src/
├── app.js            # entry point: carrega config, cria o app e sobe o servidor
├── createApp.js      # composition root (injeção de dependências)
├── config/           # leitura de variáveis de ambiente
├── database/         # conexão SQLite promisificada, schema/seed, transações
├── models/           # acesso a dados por entidade (SQL parametrizado) e constantes de domínio
├── services/         # regras de negócio: checkout, relatório, usuários, gateway simulado
├── controllers/      # handlers HTTP finos
├── routes/           # mapeamento URL → controller
├── validators/       # validação de entrada
├── middlewares/      # autenticação admin, asyncHandler, tratamento de erros
└── utils/            # senha (scrypt), logger, erros de domínio
```
