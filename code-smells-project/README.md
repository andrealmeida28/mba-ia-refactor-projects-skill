# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`, refatorada para MVC.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo. Bancos antigos com senhas em texto puro são migrados para hash no boot.

### Configuração

Toda a configuração vem de variáveis de ambiente (ver `.env.example`). Sem `SECRET_KEY`, uma chave aleatória é gerada a cada boot (tokens deixam de valer ao reiniciar); com `APP_ENV=production` a `SECRET_KEY` é obrigatória. O debug fica desligado por padrão (`APP_DEBUG=1` para ligar).

### Autenticação

`POST /login` devolve um campo `token`. As rotas administrativas exigem `Authorization: Bearer <token>` de um usuário `admin`:

- `POST /produtos`, `PUT /produtos/<id>`, `DELETE /produtos/<id>`
- `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`

Credencial de exemplo: `admin@loja.com` / `admin123`.

```bash
curl -s -X POST localhost:5000/login -H "Content-Type: application/json" \
  -d '{"email":"admin@loja.com","senha":"admin123"}'
```

### Manutenção

O reset do banco não é mais exposto via HTTP. Ele virou um comando de CLI:

```bash
flask --app app reset-db        # pede confirmação; --yes para pular
```

`DELETE /produtos/<id>` de um produto que já tem vendas apenas o desativa (`ativo = 0`), preservando o histórico de pedidos.

## Estrutura

```
app.py                  # entry point: create_app() + app.run()
loja/
  __init__.py           # create_app(): composition root (config, banco, DI, rotas, erros, CLI)
  container.py          # monta repositórios → serviços
  config/settings.py    # variáveis de ambiente, defaults seguros
  database/             # conexão por requisição + transação; schema, seed, migração, reset
  models/               # entidades (dataclasses), regras próprias e constantes de domínio
  repositories/         # SQL parametrizado por domínio
  services/             # regras de negócio, transações, notificações, autenticação
  controllers/          # handlers HTTP finos
  routes/               # blueprints (URL → controller), camada View/Routes
  schemas/              # validação de entrada e serialização de saída
  middlewares/          # autenticação e tratamento centralizado de erros
  utils/security.py     # hash de senha e tokens assinados
  errors.py             # exceções de domínio
```
