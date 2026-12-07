# Exemplos de Refatoração (Fase 3)

Três walkthroughs completos, um para cada ponto de partida que a Fase 1 pode diagnosticar. Os projetos são **fictícios**. O que importa é o raciocínio: como o diagnóstico define a estratégia, a ordem dos passos, o que preservar e como validar.

| Walkthrough | Maturidade | Stack | Domínio fictício |
|---|---|---|---|
| A | Monolito plano | Python / Flask / sqlite3 (SQL manual) | Biblioteca |
| B | God Class | Node.js / Express / sqlite3 em memória | Clínica |
| C | Camadas parciais | Python / Flask / Flask-SQLAlchemy | Eventos |

---

## Formato do plano de refatoração (passo 4 da Fase 3)

Antes de alterar qualquer arquivo, imprima o plano neste formato:

```
================================
REFACTORING PLAN
================================
Arquitetura-alvo: <árvore resumida>
Estratégia: <monolito → extração | God Class → decomposição | camadas parciais → consolidação>

| Ordem | Grupo | Findings | Padrões | Arquivos afetados | Risco | Validação |
|---|---|---|---|---|---|---|
| 1 | Fundação | F-03, F-06 | RP-01, RP-11 | config/, database/ | médio: inicialização do banco | boot + GET de listas |
| ... |

Remoções/movimentações previstas: <arquivo → destino | removido (motivo)>
Mudanças de contrato aprovadas: <F-xx: descrição> | nenhuma
Excluídos pelo usuário: <F-xx> | nenhum
Riscos: <lista>
================================
```

---

## Walkthrough A — Monolito plano (Flask + SQL manual)

### Diagnóstico (Fase 1)

```
server.py  (95 linhas)   rotas de 3 domínios + SECRET_KEY literal + app.run(debug=True)
logic.py   (310 linhas)  funções com SQL concatenado + regra de multa + montagem de dicts
db.py      (70 linhas)   conexão global (check_same_thread=False) + CREATE TABLE + seed dentro de get_db()
```
Maturidade: **monolito plano** (separação nominal). Comando documentado: `python server.py`.

### Findings aprovados (resumo)

F-01 AP-02 SQL injection · F-02 AP-01 segredo e debug · F-03 AP-03 senhas em texto puro · F-04 AP-04 senha na resposta (**contrato**) · F-05 AP-09 regras em `logic.py` · F-06 AP-11/12 conexão global e seed oculto · F-07 AP-14 N+1 em empréstimos · F-08 AP-17 `str(e)` em 12 rotas · F-09 AP-20 faixas de multa literais.

### Arquitetura-alvo

```
server.py                         # entry point preservado: create_app() + run
library/
├── __init__.py                   # create_app(): composition root
├── config/settings.py            # RP-01
├── database/connection.py        # RP-11: conexão por requisição (flask.g)
├── database/schema.py            # CREATE TABLE IF NOT EXISTS + seed_if_empty (antes escondidos em get_db)
├── repositories/                 # RP-10 + RP-02: book_repository.py, member_repository.py, loan_repository.py
├── services/loan_service.py      # RP-09: regra de multa e empréstimo
├── controllers/                  # handlers finos por domínio
├── routes/                       # blueprints: books.py, members.py, loans.py
├── schemas/                      # validação de entrada + serialize_member sem senha (RP-04)
├── models/constants.py           # RP-18: faixas de multa
├── middlewares/error_handler.py  # RP-15
└── utils/security.py             # RP-03: hash_password / verify_password
```

`logic.py` e `db.py` são removidos ao final, porque todo o conteúdo foi redistribuído (remoção prevista no plano aprovado).

### Passos

| Grupo | Ação |
|---|---|
| 0 | Baseline em workspace temporário: `python server.py`, 14 endpoints registrados |
| 1 | `settings.py`; `create_app()`; conexão por requisição; schema/seed chamados explicitamente em `create_app` (mesmo resultado no primeiro boot) |
| 2 | Funções de `logic.py` movidas **sem mudar lógica**: SQL → repositories; regras → `loan_service`; rotas → blueprints + controllers. Checagem de import após cada domínio |
| 3 | Parametrização (RP-02); hash de senha no cadastro e no seed, verificação no login (RP-03) |
| 4 | Exceções de domínio + handler central (RP-15); validação (RP-14) |
| 5 | JOIN para listar empréstimos com livro e membro (RP-13) |
| 6 | Constantes de multa (RP-18); limpeza (RP-20) |
| 7 | `serialize_member` sem `password` (RP-04, aprovado) |

### Trechos-chave

```python
# library/__init__.py
from flask import Flask
from .config.settings import Settings
from .database import connection, schema
from .middlewares.error_handler import register_error_handlers
from .routes import books, members, loans

def create_app(settings=Settings):
    app = Flask(__name__)
    app.config.from_object(settings)
    connection.init_app(app)
    with app.app_context():
        schema.create_tables(connection.get_db())
        schema.seed_if_empty(connection.get_db())
    for bp in (books.bp, members.bp, loans.bp):
        app.register_blueprint(bp)
    register_error_handlers(app, error_key="erro")   # chave já usada pelo projeto original
    return app
```

```python
# server.py — mesmo comando: python server.py
from library import create_app
from library.config.settings import Settings

app = create_app()

if __name__ == "__main__":
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
```

```python
# library/routes/loans.py (View/Routes) → controller → service → repository
bp = Blueprint("loans", __name__)
bp.add_url_rule("/loans", view_func=loan_controller.list_loans, methods=["GET"])
bp.add_url_rule("/loans", view_func=loan_controller.create_loan, methods=["POST"])
```

### Validação (trecho do relatório final)

| # | Método | Caminho | Baseline | Depois | Resultado |
|---|---|---|---|---|---|
| 3 | GET | /members/1 | 200 (com `password`) | 200 (sem `password`) | esperada — F-04 |
| 6 | POST | /login (credenciais do seed) | 200 | 200 | igual |
| 9 | POST | /loans `{"days": "x"}` | 500 (`'<' not supported...`) | 400 | esperada — F-08 |
| 11 | GET | /loans | 200 (21 consultas) | 200 (1 consulta) | igual |

---

## Walkthrough B — God Class (Express + sqlite3 em memória)

### Diagnóstico (Fase 1)

```
src/index.js    (12 linhas)   new Core(); core.bootstrap(); core.routes(app); app.listen(PORT)
src/Core.js     (160 linhas)  conexão :memory:, CREATE TABLE, seed, 4 rotas, cobrança, histórico, relatório
src/helpers.js  (30 linhas)   objeto de config com chaves live, cache global, função de "hash"
```
Maturidade: **God Class**. Comando documentado: `npm start` → `node src/index.js`. O banco é **em memória**: a conexão precisa ser única por processo.

### Findings aprovados (resumo)

F-01 AP-08 God Class · F-02 AP-01 chaves no código · F-03 AP-05 número do cartão no log · F-04 AP-03 "hash" reversível · F-05 AP-13 agendamento sem transação, em callbacks aninhados · F-06 AP-16 tipo de `card` derruba o processo (HIGH) · F-07 AP-14 N+1 no relatório · F-08 AP-17 erros ignorados · F-09 AP-15 exclusão deixa órfãos (**política perguntada ao usuário: remover dependentes na mesma transação**) · F-10 AP-11 cache global sem leitor.

### Arquitetura-alvo

```
src/
├── index.js                     # entry point preservado (npm start inalterado): composição + listen
├── config/index.js              # RP-01
├── database/connection.js       # abre :memory:, schema, seed — antes de listen
├── database/query.js            # run/get/all promisificados (RP-10)
├── database/transaction.js      # withTransaction com fila (RP-12)
├── repositories/                # Patient, Appointment, Invoice, History
├── services/AppointmentService.js, ReportService.js, PatientService.js
├── services/FakeBillingGateway.js   # regra de aprovação nomeada (RP-18)
├── controllers/                 # handlers async finos
├── routes/index.js              # express.Router (View/Routes)
├── middlewares/errorHandler.js  # asyncHandler + handler central (RP-15)
├── validators/appointment.js    # RP-14
└── utils/password.js, logger.js # RP-03, RP-05
```

`Core.js` e `helpers.js` são removidos ao final (previsto no plano). O cache global é removido porque não tinha leitor (F-10).

### Passos

| Grupo | Ação |
|---|---|
| 0 | `npm install` + `npm start` no workspace; baseline dos 4 endpoints com os exemplos do arquivo `.http` do projeto |
| 1 | `config/` com `process.env` e defaults de desenvolvimento; `database/connection.js` executa schema e seed antes de `listen` |
| 2 | Extrair repositories, services, controllers e routes de `Core.js` sem mudar a lógica; `index.js` passa a compor tudo |
| 3 | `scryptSync` com salt no lugar do "hash" (seed incluído); log com os últimos 4 dígitos (RP-05) |
| 4 | `asyncHandler` + `errorHandler`; validação de tipo de `card` (o processo não cai mais); `withTransaction` no agendamento; exclusão transacional dos dependentes + 404 |
| 5 | Relatório com uma consulta `LEFT JOIN` mantendo a mesma estrutura de saída |
| 6 | Constantes de status; nomes internos claros com o contrato preservado; remoção do código morto |

### Trecho-chave: o que garante a preservação

```javascript
// src/index.js — mesmo arquivo de entrada, mesmo comando
const express = require("express");
const config = require("./config");
const { createDatabase } = require("./database/connection");
const { buildRoutes } = require("./routes");
const { errorHandler } = require("./middlewares/errorHandler");

createDatabase().then((db) => {              // :memory: aberto uma vez, injetado em tudo
  const app = express();
  app.use(express.json());
  app.use(buildRoutes({ db, config }));
  app.use(errorHandler);
  app.listen(config.port, () => console.log(`Server listening on ${config.port}`));
});
```

### Validação (trecho)

| # | Caso | Baseline | Depois | Resultado |
|---|---|---|---|---|
| 1 | POST /appointments (exemplo do `.http`) | 200 `{"msg":"ok","appointmentId":1}` | igual | igual |
| 2 | POST /appointments com `card` numérico | conexão recusada (processo caiu) | 400 | esperada — F-06 |
| 3 | GET /reports/revenue | 200 | 200 (mesma estrutura e valores) | igual |
| 4 | DELETE /patients/999 | 200 "removido" | 404 | esperada — F-09 |

---

## Walkthrough C — Camadas parciais (Flask + Flask-SQLAlchemy)

### Diagnóstico (Fase 1)

```
app.py                  Flask(), config literal, db.create_all() no import, registra blueprints
models/                 Event, Reservation, Account — com is_sold_out() e validate_seats() nunca chamados
routes/                 event_routes.py, reservation_routes.py, account_routes.py — 80-150 linhas por handler
services/notifier.py    Notifier — nunca importado
utils/validators.py     validate_reservation_payload() — nunca chamado; constantes não usadas
```
Maturidade: **camadas parciais**. A estrutura existe, mas a lógica está nas rotas. Comando documentado: `python load_fixtures.py` e depois `python app.py`.

### Estratégia

**Preservar** `models/`, `routes/`, `services/` e `utils/` com os mesmos nomes. **Reconectar** o que já existe e **criar apenas o que falta**:

```
app.py                     ~ vira entry point: create_app() + run (create_all sai do import)
config.py                  + RP-01
extensions.py              + db = SQLAlchemy() (init_app na factory)
models/                    ~ is_sold_out()/validate_seats() passam a ser usados; to_dict sem password (RP-04)
routes/                    ~ apenas mapeamento URL → controller (View/Routes)
controllers/               + handlers finos (extraídos das rotas)
services/                  ~ notifier.py reconectado; + reservation_service.py, report_service.py (regras das rotas)
utils/validators.py        ~ passa a ser O validador (consolidando as 3 cópias inline)
utils/time.py              + utcnow() (RP-17)
middlewares/error_handler.py + RP-15
```
Legenda: `+` novo · `~` modificado. Nenhuma pasta existente é renomeada. Não se cria `repositories/`: o ORM com métodos de classe nos models é suficiente (regra "sem camadas vazias").

### Findings aprovados (resumo)

F-01 AP-01 config literal · F-02 AP-03 SHA-1 · F-03 AP-04 hash na resposta (**contrato**) · F-04 AP-06 sem autenticação (**excluído pelo usuário** → risco residual) · F-05 AP-09 regras nas rotas · F-06 AP-10 serviço, validador e métodos de model órfãos · F-07 AP-14 N+1 em listagens · F-08 AP-18 regra de lotação duplicada em 4 rotas · F-09 AP-17 `except:` sem tipo · F-10 AP-19 `Query.get` e `utcnow` · F-11 AP-20 literais de status.

### Trechos-chave

```python
# controllers/reservation_controller.py — usa o que já existia
from utils.validators import validate_reservation_payload      # antes órfão
from services.reservation_service import ReservationService

def create_reservation(event_id):
    payload = validate_reservation_payload(request.get_json(silent=True))
    reservation = service.reserve(event_id, payload["seats"], payload["email"])
    return jsonify(reservation.to_dict()), 201

# services/reservation_service.py
def reserve(self, event_id, seats, email):
    event = db.session.get(Event, event_id)                     # RP-17 (era Event.query.get)
    if event is None:
        raise NotFoundError("Evento não encontrado")
    if event.is_sold_out(extra_seats=seats):                     # método do model, antes órfão
        raise ValidationError("Lotado")
    ...
    self.notifier.reservation_confirmed(reservation)             # serviço antes órfão
```

### Validação (trecho)

| # | Caso | Baseline | Depois | Resultado |
|---|---|---|---|---|
| 1 | `python load_fixtures.py` + boot | ok, 6 `LegacyAPIWarning` / `DeprecationWarning` | ok, 0 avisos | igual + F-10 |
| 4 | GET /accounts/1 | 200 (com `password`) | 200 (sem `password`) | esperada — F-03 |
| 8 | GET /events | 200 (12 consultas) | 200 (2 consultas) | igual |
| 12 | DELETE /accounts/2 sem token | 200 | 200 | igual — F-04 excluído (risco residual registrado) |

---

## Lições comuns

1. **Baseline primeiro.** Sem ele, "os endpoints continuam respondendo" é uma afirmação sem prova.
2. **Mover antes de corrigir.** Diffs separados para "mudou de lugar" e "mudou de comportamento" tornam as regressões rastreáveis.
3. **O comando de inicialização é contrato.** O entry point continua o mesmo; ele apenas delega para o composition root.
4. **O diagnóstico define o volume de mudança.** Monolito e God Class geram estrutura nova; camadas parciais pedem consolidação e reconexão, não reconstrução.
5. **Diferenças em relação ao baseline sempre têm dono.** Cada diferença aponta para um finding aprovado; as que não apontam são regressões.
6. **Itens recusados pelo usuário viram risco residual documentado**, nunca mudanças silenciosas.
