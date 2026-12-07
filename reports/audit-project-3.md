================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python (não fixada; ambiente 3.14.5) + Flask 3.0.0 + SQLite / Flask-SQLAlchemy 3.1.1 (ORM)
Files:   15 analyzed | ~1158 lines of code
Date:    2026-12-06
Skill:   refactor-arch

## 1. Caracterização do projeto

| Item | Valor |
|---|---|
| Linguagem | Python, versão não fixada (ambiente local 3.14.5) |
| Framework | Flask 3.0.0 |
| Dependências relevantes | flask-sqlalchemy 3.1.1, flask-cors 4.0.0; sem uso: marshmallow, requests, python-dotenv |
| Banco de dados | SQLite em arquivo (`tasks.db`), ORM, schema via `db.create_all()` |
| Ponto de entrada / comando | `app.py`: `pip install -r requirements.txt && python seed.py && python app.py` |
| Domínio | Gestão de tarefas: usuários, tarefas (status/prioridade/prazo/tags), categorias e relatórios de produtividade |
| Endpoints | 22 |
| Tabelas / entidades | users, tasks (FK users, categories), categories |

### Endpoints (todos sem autenticação)

| Método | Caminho | Handler | Arquivo:linha |
|---|---|---|---|
| GET | /health · / | `health` · `index` | app.py:22 · 26 |
| GET/POST | /tasks | `get_tasks` · `create_task` | routes/task_routes.py:11 · 85 |
| GET/PUT/DELETE | /tasks/<int:task_id> | `get_task` · `update_task` · `delete_task` | routes/task_routes.py:65 · 156 · 225 |
| GET | /tasks/search · /tasks/stats | `search_tasks` · `task_stats` | routes/task_routes.py:240 · 273 |
| GET/POST | /users | `get_users` · `create_user` | routes/user_routes.py:10 · 42 |
| GET/PUT/DELETE | /users/<int:user_id> | `get_user` · `update_user` · `delete_user` | routes/user_routes.py:27 · 92 · 134 |
| GET | /users/<int:user_id>/tasks | `get_user_tasks` | routes/user_routes.py:153 |
| POST | /login | `login` | routes/user_routes.py:185 |
| GET | /reports/summary · /reports/user/<int:user_id> | `summary_report` · `user_report` | routes/report_routes.py:12 · 103 |
| GET/POST | /categories | `get_categories` · `create_category` | routes/report_routes.py:157 · 167 |
| PUT/DELETE | /categories/<int:cat_id> | `update_category` · `delete_category` | routes/report_routes.py:190 · 211 |

## 2. Visão geral da arquitetura

O projeto tem **camadas parciais**. A estrutura de pastas sugere MVC com serviços e utilitários, mas o fluxo real ignora essas camadas. Todos os handlers validam, aplicam regras de domínio (atraso, taxa de conclusão), acessam o ORM, controlam a transação e serializam à mão. O serviço de notificação, os helpers/constantes e os métodos de domínio dos models não têm nenhum chamador. Não há autenticação, error handler central, app factory nem leitura de configuração do ambiente.

Fluxo típico: `request → routes/*.py (validação + regra + Model.query / db.session.commit) → SQLite → dict manual → jsonify`

## 3. Summary

CRITICAL: 2 | HIGH: 4 | MEDIUM: 6 | LOW: 5 | Total: 17

| ID | Severidade | Anti-pattern | Arquivo principal | Altera contrato |
|---|---|---|---|---|
| F-01 | CRITICAL | Hardcoded Secrets & Insecure Configuration (AP-01) | `app.py` | Não |
| F-02 | CRITICAL | Insecure Password Storage (AP-03) | `models/user.py` | Não |
| F-03 | HIGH | Sensitive Data Exposure in Responses (AP-04) | `models/user.py` | **Sim** |
| F-04 | HIGH | Broken Access Control (AP-06) | `routes/user_routes.py` | **Sim** |
| F-05 | HIGH | Mixed Responsibilities / Fat Controllers (AP-09) | `routes/*.py` | Não |
| F-06 | HIGH | Bypassed or Orphaned Layers (AP-10) | `services/`, `utils/helpers.py`, `models/` | Não |
| F-07 | MEDIUM | Insufficient Input Validation (AP-16) | `routes/task_routes.py` | **Sim** (500 → 400) |
| F-08 | MEDIUM | Improper Error Handling (AP-17) | `routes/*.py` | Não |
| F-09 | MEDIUM | N+1 Queries (AP-14) | `routes/task_routes.py`, `routes/report_routes.py` | Não |
| F-10 | MEDIUM | Code Duplication (AP-18) | `routes/*.py` | Não |
| F-11 | MEDIUM | Deprecated / Legacy APIs (AP-19) | todos os módulos | Não |
| F-12 | MEDIUM | Hidden Initialization Side Effects / sem app factory (AP-12) | `app.py` | Não |
| F-13 | LOW | Dead Code & Unused Dependencies (AP-21) | vários | Não |
| F-14 | LOW | Improper Logging (AP-23, + AP-05 LOW) | `routes/*.py` | Não |
| F-15 | LOW | Magic Numbers & Strings (AP-20) | `routes/*.py` | Não |
| F-16 | LOW | Convoluted / Non-idiomatic Code (AP-24) | `models/`, `routes/` | Não |
| F-17 | LOW | Poor Naming (AP-22) | `routes/*.py` | Não |

## 4. Problemas prioritários

1. **F-01**: a `SECRET_KEY` e a senha SMTP estão no repositório, e o servidor sobe com o debugger do Werkzeug em `0.0.0.0`.
2. **F-02**: as senhas usam MD5 sem salt e a política mínima é de 4 caracteres, então as senhas podem ser recuperadas trivialmente.
3. **F-03**: o hash de senha volta em 4 endpoints, incluindo o login. Junto com F-02, isso dá ao cliente o insumo para quebrar as senhas.
4. **F-04**: não há autenticação. Qualquer pessoa pode se cadastrar como `admin`, apagar usuários ou ler dados alheios.
5. **F-05/F-06**: as outras correções dependem destes, porque é preciso tirar a lógica das rotas antes de reaproveitar os models e helpers que já existem.

## 5. Findings

### [CRITICAL] F-01: Segredos e configuração insegura no código (AP-01)

- **Categoria:** Segurança
- **Arquivo:** `app.py:11-13` (adicionais: `app.py:34`, `services/notification_service.py:7-10`)
- **Localização:** configuração do app; `NotificationService.__init__`
- **Evidência:**

  ```python
  11 | app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
  13 | app.config['SECRET_KEY'] = 'super-secret-key-123'
  ...
  34 |     app.run(debug=True, host='0.0.0.0', port=5000)
  ```
  ```python
   9 |         self.email_user = 'taskmanager@gmail.com'
  10 |         self.email_password = 'senha123'
  ```

- **Descrição técnica:** a chave de assinatura de sessão do Flask e a credencial SMTP são literais no código. Nenhum ponto do projeto lê `os.environ`/`os.getenv`, e o `python-dotenv` está declarado mas nunca é importado. O servidor sobe com `debug=True` em todas as interfaces, o que ativa o debugger interativo do Werkzeug.
- **Princípio violado:** Twelve-Factor III (Config); OWASP A05:2021.
- **Impacto:** quem lê o repositório pode forjar cookies de sessão assinados e usar a conta SMTP. Com o debugger exposto na rede, qualquer exceção (há várias, ver F-07) mostra tracebacks e o console de depuração.
- **Justificativa da severidade:** "credenciais hardcoded" é exemplo literal de CRITICAL na escala do curso. São segredos reais (chave de assinatura e senha SMTP) sem override por ambiente.
- **Direcionamento de melhoria:** criar um módulo `config.py` que leia do ambiente (via `python-dotenv`, que já está declarado), com debug desligado por padrão, `.env.example` e falha explícita se faltar segredo fora do modo dev. Recomenda-se rotacionar as credenciais expostas (RP-01).
- **Altera contrato:** Não. O comando `python app.py` continua igual; a porta e o host passam a ter default com override.

---

### [CRITICAL] F-02: Senhas com MD5 sem salt e política trivial (AP-03)

- **Categoria:** Segurança
- **Arquivo:** `models/user.py:27-32` (adicionais: `routes/user_routes.py:64`, `routes/user_routes.py:115`, `seed.py:19`, `seed.py:26`, `seed.py:33`)
- **Localização:** `User.set_password`, `User.check_password`; `POST /users`, `PUT /users/<id>`, `POST /login`
- **Evidência:**

  ```python
  27 |     def set_password(self, pwd):
  28 | 
  29 |         self.password = hashlib.md5(pwd.encode()).hexdigest()
  30 | 
  31 |     def check_password(self, pwd):
  32 |         return self.password == hashlib.md5(pwd.encode()).hexdigest()
  ```
  ```python
  64 |     if len(password) < 4:
  ```

- **Descrição técnica:** o hash é rápido, sem salt e sem custo, e a comparação não é em tempo constante. O mínimo de 4 caracteres e as senhas do seed (`'1234'`, `'abcd'`, `'pass'`) agravam o quadro.
- **Princípio violado:** OWASP A02:2021; OWASP Password Storage Cheat Sheet.
- **Impacto:** se o banco vazar (ou pela exposição de F-03), as senhas caem por rainbow table em segundos.
- **Justificativa da severidade:** pelo catálogo, hash rápido sem salt é CRITICAL.
- **Direcionamento de melhoria:** usar `werkzeug.security.generate_password_hash`/`check_password_hash` (o Werkzeug já vem com o Flask, então não entra dependência nova). Na verificação, manter compatibilidade com hashes MD5 antigos e refazer o hash no login. Aplicar o novo hash ao seed. O mínimo de 4 caracteres fica como está, para não quebrar contrato; elevar exige decisão de negócio (RP-03).
- **Altera contrato:** Não

---

### [HIGH] F-03: Hash de senha devolvido nas respostas (AP-04)

- **Categoria:** Segurança
- **Arquivo:** `models/user.py:16-25` (consumidores: `routes/user_routes.py:33`, `:85`, `:129`, `:209`)
- **Localização:** `User.to_dict`; `GET /users/<id>`, `POST /users`, `PUT /users/<id>`, `POST /login`
- **Evidência:**

  ```python
  16 |     def to_dict(self):
  17 |         return {
  18 |             'id': self.id,
  19 |             'name': self.name,
  20 |             'email': self.email,
  21 |             'password': self.password,
  ```

- **Descrição técnica:** o serializador da entidade inclui o hash da senha. `GET /users` (linhas 15-23) monta o dict à mão e omite o campo, o que mostra que a exposição nos outros endpoints não é intencional.
- **Princípio violado:** OWASP A01/A02:2021 (Excessive Data Exposure); separação entre entidade e DTO.
- **Impacto:** qualquer cliente anônimo chama `GET /users/1` e recebe o hash MD5 do admin. Combinado com F-02, isso equivale à senha.
- **Justificativa da severidade:** é HIGH porque o dado exposto é derivado (hash), não a senha em claro (regra de rebaixamento, Caso 6). Não foi agravado pela combinação com F-02.
- **Direcionamento de melhoria:** tirar `password` do `to_dict` e manter um serializador público com lista explícita de campos (RP-04).
- **Altera contrato:** **Sim**. O campo `password` deixa de aparecer nas respostas de `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.

---

### [HIGH] F-04: Ausência de autenticação/autorização e escalonamento de privilégio (AP-06)

- **Categoria:** Segurança
- **Arquivo:** `routes/user_routes.py:207-211` (adicionais: `routes/user_routes.py:52`, `:71-72`, `:119-125`, `:134-151`; `models/user.py:34-38`; todas as rotas de escrita/exclusão em `routes/*.py`)
- **Localização:** `login`, `create_user`, `update_user`, `delete_user` e todas as rotas
- **Evidência:**

  ```python
  207 |     return jsonify({
  208 |         'message': 'Login realizado com sucesso',
  209 |         'user': user.to_dict(),
  210 |         'token': 'fake-jwt-token-' + str(user.id)
  ```
  ```python
   52 |     role = data.get('role', 'user')
  ...
  124 |     if 'active' in data:
  125 |         user.active = data['active']
  ```

- **Descrição técnica:** não existe nenhum decorator ou `before_request` de autenticação. O token do login é previsível e nenhuma rota o verifica. O cadastro público aceita `role: "admin"`, e o `PUT` permite alterar `role`/`active` de qualquer usuário. `User.is_admin()` nunca é chamado.
- **Princípio violado:** OWASP A01:2021, A07:2021; deny by default; menor privilégio.
- **Impacto:** qualquer cliente pode se criar como admin, desativar ou apagar qualquer usuário (com todas as tarefas dele), ler os relatórios e os e-mails de todos.
- **Justificativa da severidade:** rotas destrutivas e de dados de terceiros sem autenticação, com escalonamento pelo cliente, se enquadram em HIGH no catálogo.
- **Direcionamento de melhoria:** emitir no login um token assinado com `itsdangerous`, que já vem com o Flask (sem dependência nova), e criar decorators `auth_required`/`admin_required`. Exigir autenticação nas rotas de escrita, exclusão e relatórios. Só admin altera `role`/`active` ou cria usuários com papel diferente de `user` (RP-06). Exige decisão sobre quais rotas ficam públicas.
- **Altera contrato:** **Sim**. As rotas protegidas passam a exigir `Authorization: Bearer <token>` (401/403), o token muda de formato e o cadastro público não aceita mais `role` privilegiado.

---

### [HIGH] F-05: Regras de negócio, persistência e transação nos handlers (AP-09)

- **Categoria:** Arquitetura
- **Arquivo:** `routes/task_routes.py:85-154` (adicionais: `routes/task_routes.py:156-223`, `:273-299`; `routes/report_routes.py:12-101`, `:103-155`; `routes/user_routes.py:42-90`, `:92-132`)
- **Localização:** praticamente todos os 20 handlers dos blueprints
- **Evidência:**

  ```python
  110 |     if status not in ['pending', 'in_progress', 'done', 'cancelled']:
  ...
  116 |     if user_id:
  117 |         user = User.query.get(user_id)
  ...
  146 |     try:
  147 |         db.session.add(task)
  148 |         db.session.commit()
  ```
  ```python
  30 |     all_tasks = Task.query.all()
  ...
  42 |                         'days_overdue': (datetime.utcnow() - t.due_date).days
  ```

- **Descrição técnica:** cada handler mistura parsing HTTP, validação, regra de domínio (atraso, taxa de conclusão, agregação por prioridade), consultas ORM, commit/rollback e serialização. `create_task` tem 70 linhas e `summary_report` tem 90. `report_routes.py` ainda junta o CRUD de categorias com os relatórios.
- **Princípio violado:** SRP; MVC (controllers finos); testabilidade.
- **Impacto:** as regras não podem ser testadas sem HTTP e cada mudança de regra exige editar vários handlers. É a causa de F-10.
- **Justificativa da severidade:** é HIGH, "lógicas de negócio pesadas presas dentro de Controllers" (exemplo literal), e o padrão é sistemático. Não é CRITICAL porque o roteamento está separado e há ORM (regra de rebaixamento/desempate 3).
- **Direcionamento de melhoria:** extrair `services/` por domínio (tasks, users, categories, reports) com as regras e a transação, deixar os controllers finos e mover as categorias para um blueprint próprio, mantendo as URLs (RP-09, RP-10).
- **Altera contrato:** Não

---

### [HIGH] F-06: Serviços, helpers, constantes e métodos de domínio órfãos (AP-10)

- **Categoria:** Arquitetura
- **Arquivo:** `services/notification_service.py:4-48` (adicionais: `utils/helpers.py:19-23`, `:43-50`, `:52-55`, `:57-108`, `:110-116`; `models/task.py:38-60`; `models/user.py:34-38`)
- **Localização:** `NotificationService`, `process_task_data`, `validate_email`, `parse_date`, `is_valid_color`, `VALID_STATUSES`/`VALID_ROLES`/etc., `Task.validate_status`/`validate_priority`/`is_overdue`, `User.is_admin`
- **Evidência:**

  ```python
  50 |     def is_overdue(self):
  51 |         if self.due_date:
  52 |             if self.due_date < datetime.utcnow():
  ```
  reimplementado em `routes/task_routes.py:30-39`, `:71-80`, `:283-287`; `routes/user_routes.py:171-180`; `routes/report_routes.py:34-36`, `:132-135`.
  ```python
  110 | VALID_STATUSES = ['pending', 'in_progress', 'done', 'cancelled']
  ```
  com o literal repetido em `routes/task_routes.py:110` e `:177`.

- **Descrição técnica:** a busca no projeto inteiro devolve só a própria definição para `NotificationService`, `process_task_data`, `validate_email`, `parse_date` (fora de helpers), `is_valid_color`, todas as constantes, `validate_status`, `validate_priority`, `is_overdue` e `is_admin`. `format_date`/`calculate_percentage` são importados em `report_routes.py:7` e nunca chamados. A mesma lógica está reescrita nas rotas.
- **Princípio violado:** DRY; fonte única da verdade; a estrutura do projeto engana quem lê.
- **Impacto:** uma regra como "tarefa atrasada" existe em 7 lugares, e a camada que deveria ser a referência não é usada.
- **Justificativa da severidade:** é HIGH porque são camadas inteiras desconectadas com a lógica real nas rotas (Caso 12).
- **Direcionamento de melhoria:** reconectar `Task.is_overdue`, as constantes, `validate_email`/`is_valid_color` e o `NotificationService` (credenciais via config). Remover o que continuar sem uso (RP-16).
- **Altera contrato:** Não

---

### [MEDIUM] F-07: Validação insuficiente gera 500 e dados inconsistentes (AP-16)

- **Categoria:** Qualidade
- **Arquivo:** `routes/task_routes.py:113` (adicionais: `routes/task_routes.py:96-100`, `:166-171`, `:182`, `:260-264`; `routes/report_routes.py:180`, `:196-202`; `routes/user_routes.py:102-103`, `:124-125`)
- **Localização:** `create_task`, `update_task`, `search_tasks`, `create_category`, `update_category`, `update_user`
- **Evidência:**

  ```python
  113 |     if priority < 1 or priority > 5:
  ...
  260 |     if priority:
  261 |         tasks = tasks.filter(Task.priority == int(priority))
  ```
  ```python
  196 |     data = request.get_json()
  197 |     if 'name' in data:
  ```

- **Descrição técnica:** `priority: "2"` gera `TypeError` e `?priority=abc` gera `ValueError`, ambos respondidos com 500 (com o debugger ativo, ver F-01). Um `title` não-string quebra `len()`. Em `update_category`, um corpo ausente faz `'name' in None` → 500. `color` não é validado, embora `is_valid_color` exista. `update_user` aceita nome vazio e `active` de qualquer tipo.
- **Princípio violado:** validação na fronteira (fail fast).
- **Impacto:** erros 500 para erros do cliente e dados inconsistentes no banco.
- **Justificativa da severidade:** é MEDIUM ("validações ausentes nas rotas", exemplo literal). Não foi escalado porque o Flask captura a exceção e o processo não cai.
- **Direcionamento de melhoria:** criar validadores por operação na fronteira, que devolvem 400 com a mesma chave `error` (RP-14).
- **Altera contrato:** **Sim (restrito)**. Entradas malformadas que hoje dão 500 passam a dar 400, e `color` inválido passa a ser rejeitado. Entradas válidas não mudam.

---

### [MEDIUM] F-08: Tratamento de erros genérico e sem handler central (AP-17)

- **Categoria:** Qualidade
- **Arquivo:** `routes/task_routes.py:62-63` (adicionais: `routes/task_routes.py:137`, `:151`, `:204`, `:221`, `:236`; `routes/user_routes.py:87`, `:130`, `:149`; `routes/report_routes.py:186`, `:207`, `:221`)
- **Localização:** 12 blocos em 3 arquivos; nenhum `@app.errorhandler`
- **Evidência:**

  ```python
  62 |     except:
  63 |         return jsonify({'error': 'Erro interno'}), 500
  ```

- **Descrição técnica:** há 9 `except:` sem tipo (que capturam até `KeyboardInterrupt`/`SystemExit`) e 3 `except Exception` que só fazem `print`. `get_tasks` engole qualquer erro sem log. Como não há handler central, as exceções fora dos `try` caem na página HTML/debugger do Werkzeug, enquanto as demais respondem JSON.
- **Princípio violado:** tratamento centralizado; capturar exceções específicas; contrato consistente.
- **Impacto:** causas ficam escondidas, as respostas de erro vêm em formatos diferentes (HTML × JSON) e não há rastreabilidade.
- **Justificativa da severidade:** pelo catálogo, padrão genérico/inconsistente é MEDIUM.
- **Direcionamento de melhoria:** exceções de domínio, `errorhandler` central em JSON `{'error': ...}` com log do detalhe, e `except SQLAlchemyError` onde fizer sentido (RP-15).
- **Altera contrato:** Não. Os erros 500 não tratados passam a vir em JSON no mesmo formato `{'error': ...}` das demais rotas.

---

### [MEDIUM] F-09: N+1 e agregações em memória (AP-14)

- **Categoria:** Dados
- **Arquivo:** `routes/task_routes.py:14-57` (adicionais: `routes/user_routes.py:12-22`; `routes/report_routes.py:15-28`, `:30`, `:53-56`, `:159-163`; `routes/task_routes.py:275-281`)
- **Localização:** `GET /tasks`, `GET /users`, `GET /reports/summary`, `GET /categories`, `GET /tasks/stats`
- **Evidência:**

  ```python
  14 |         tasks = Task.query.all()
  ...
  42 |                 user = User.query.get(t.user_id)
  ...
  51 |                 cat = Category.query.get(t.category_id)
  ```
  ```python
  53 |     users = User.query.all()
  ...
  56 |         user_tasks = Task.query.filter_by(user_id=u.id).all()
  ```

- **Descrição técnica:** `GET /tasks` faz até 1+2N consultas, `GET /users` faz 1+N (lazy `u.tasks`) e `GET /categories` faz 1+N `count()`. `summary_report` faz 12 `count()` separados, carrega todas as tarefas em memória e mais 1+N por usuário. `task_stats` faz 5 contagens e depois carrega a tabela inteira.
- **Princípio violado:** N+1 Select; agregar no banco (GROUP BY, eager loading).
- **Impacto:** o número de consultas cresce linearmente com tarefas e usuários nas listagens e relatórios.
- **Justificativa da severidade:** N+1 é MEDIUM (exemplo literal); não há evidência de timeout.
- **Direcionamento de melhoria:** `selectinload`/`joinedload`, `GROUP BY` com `func.count` e filtro de atraso no banco (RP-13).
- **Altera contrato:** Não

---

### [MEDIUM] F-10: Duplicação de serialização, regras e validações, com divergências (AP-18)

- **Categoria:** Qualidade
- **Arquivo:** `routes/task_routes.py:17-28` (adicionais: `models/task.py:23-36`; `routes/user_routes.py:162-169`; regex em `routes/user_routes.py:61`, `:106`, `utils/helpers.py:21`; roles em `routes/user_routes.py:71`, `:120`; taxa de conclusão em `routes/task_routes.py:296`, `routes/report_routes.py:67`, `:151`; validação de task em `routes/task_routes.py:92-144` × `:166-213` × `utils/helpers.py:57-108`)
- **Localização:** handlers de tasks, users e reports
- **Evidência:**

  ```python
  17 |             task_data = {}
  18 |             task_data['id'] = t.id
  ...
  28 |             task_data['tags'] = t.tags.split(',') if t.tags else []
  ```
  (cópia campo a campo de `Task.to_dict`, `models/task.py:23-36`)

- **Descrição técnica:** as cópias já divergem. As mensagens de data são diferentes entre create e update (`:138` × `:205`). O `parse_date` de helpers aceita `dd/mm/aaaa` e as rotas não. O create rejeita título vazio com a mensagem "Título é obrigatório" e o update com "Título muito curto". As respostas de task variam por endpoint (com/sem `overdue`, `user_name`, `tags`), sem uma fonte única.
- **Princípio violado:** DRY; fonte única da verdade.
- **Impacto:** a mesma regra se comporta de forma diferente conforme o endpoint, e qualquer mudança precisa ser feita em vários lugares.
- **Justificativa da severidade:** é MEDIUM, duplicação com divergência (exemplo literal).
- **Direcionamento de melhoria:** um serializador base de Task com variações explícitas que preservem exatamente o formato de cada endpoint atual; validação única para create/update, mantendo as mensagens atuais de cada operação (RP-16).
- **Altera contrato:** Não. Cada resposta mantém os campos e as mensagens que tem hoje.

---

### [MEDIUM] F-11: APIs deprecated/legadas (AP-19)

- **Categoria:** Qualidade
- **Arquivo:** `models/task.py:15-16` (e mais 21 ocorrências de `utcnow`, 16 de `Model.query.get`; ver seção 6)
- **Localização:** models, rotas, helpers, serviço, seed
- **Evidência:**

  ```python
  15 |     created_at = db.Column(db.DateTime, default=datetime.utcnow)
  16 |     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
  ```
  ```python
  67 |     task = Task.query.get(task_id)
  ```

- **Descrição técnica:** `datetime.utcnow()` está deprecated desde o Python 3.12, com remoção anunciada. A versão do projeto não é fixada e o ambiente é 3.14. `Query.get()` é legado no SQLAlchemy 2.x (exigido pelo Flask-SQLAlchemy 3.1.1) e emite `LegacyAPIWarning`.
- **Princípio violado:** manter-se em APIs suportadas.
- **Impacto:** avisos em runtime hoje e quebra futura num upgrade.
- **Justificativa da severidade:** é MEDIUM, deprecated com remoção anunciada e uso amplo (22 ocorrências em 9 arquivos).
- **Direcionamento de melhoria:** usar `db.session.get(Model, id)`. Para o tempo, um helper `utcnow()` que devolva `datetime.now(timezone.utc).replace(tzinfo=None)`, para manter datetimes naive compatíveis com os dados e a serialização `str()` atuais (RP-17).
- **Altera contrato:** Não

---

### [MEDIUM] F-12: Efeito colateral no import e ausência de app factory (AP-12)

- **Categoria:** Arquitetura
- **Arquivo:** `app.py:30-31` (adicionais: `app.py:9-20`, `seed.py:2`)
- **Localização:** módulo `app`
- **Evidência:**

  ```python
  30 | with app.app_context():
  31 |     db.create_all()
  ```

- **Descrição técnica:** importar `app` (como faz `seed.py`) cria o schema como efeito colateral. O app é montado no nível do módulo com configuração fixa, então não dá para criar uma instância com outra config (testes, outro banco).
- **Princípio violado:** separação inicialização/acesso a dados; menor surpresa; DIP.
- **Impacto:** não é possível isolar os testes, e o import tem efeito no banco.
- **Justificativa da severidade:** pelo catálogo, efeito colateral de inicialização em local inesperado é MEDIUM. O uso de `db = SQLAlchemy()` + `init_app` é idiomático e não foi contado.
- **Direcionamento de melhoria:** `create_app(config)` como composition root, com `create_all` dentro da factory e `app = create_app()` no módulo para preservar `python app.py` e o `from app import app, db` do seed (RP-11).
- **Altera contrato:** Não

---

### [LOW] F-13: Código morto, imports e dependências sem uso (AP-21)

- **Categoria:** Qualidade
- **Arquivo:** `app.py:7` (adicionais: `routes/task_routes.py:7`; `routes/user_routes.py:6`; `routes/report_routes.py:7-8`; `models/task.py:3`; `utils/helpers.py:3-7`, `:25-41`; `requirements.txt:4-6`)
- **Localização:** imports de módulo; `sanitize_string`, `generate_id`, `log_action`; manifesto
- **Evidência:**

  ```python
  7 | import os, sys, json, datetime
  ```

  (`os`, `sys`, `json` não usados) · `task_routes.py:7` `json, os, sys, time` não usados · `user_routes.py:6` `hashlib, json` não usados · `helpers.py` `sanitize_string`, `generate_id`, `log_action` sem uso · `marshmallow`, `requests`, `python-dotenv` sem import.
- **Descrição técnica:** imports, funções e dependências declaradas sem nenhuma referência no projeto.
- **Princípio violado:** YAGNI; higiene de dependências.
- **Impacto:** ruído de leitura e superfície de dependências desnecessária.
- **Justificativa da severidade:** LOW pelo catálogo.
- **Direcionamento de melhoria:** remover. O `python-dotenv` passa a ser usado por F-01; `marshmallow` e `requests` saem do manifesto (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-14: `print` como logger (AP-23, com AP-05 LOW)

- **Categoria:** Qualidade
- **Arquivo:** `routes/task_routes.py:149` (adicionais: `:153`, `:219`, `:234`; `routes/user_routes.py:83`, `:89`, `:147`; `services/notification_service.py:21`, `:24`; `utils/helpers.py:39-41`)
- **Localização:** handlers de escrita; `NotificationService.send_email`; `log_action`
- **Evidência:**

  ```python
  149 |         print(f"Task criada: {task.id} - {task.title}")
  ```
  ```python
  21 |             print(f"Email enviado para {to}")
  ```

- **Descrição técnica:** os logs não têm nível nem destino configurável. O serviço de notificação registra o e-mail do destinatário (PII simples).
- **Princípio violado:** logger com níveis e configuração central; minimização de dados em logs.
- **Impacto:** baixa observabilidade; PII simples em stdout.
- **Justificativa da severidade:** LOW (AP-23). O e-mail em log também é LOW pelo AP-05. Os prints de `seed.py` são aceitáveis (CLI).
- **Direcionamento de melhoria:** `logging` configurado centralmente, sem e-mail nas mensagens (RP-05).
- **Altera contrato:** Não

---

### [LOW] F-15: Magic numbers e strings de domínio (AP-20)

- **Categoria:** Qualidade
- **Arquivo:** `routes/report_routes.py:24-28` (adicionais: `routes/report_routes.py:84-88`, `:129`, `:45`; `routes/task_routes.py:96-114`; `routes/report_routes.py:180`)
- **Localização:** relatórios e validações de task/categoria
- **Evidência:**

  ```python
  129 |         if t.priority <= 2:
  ```

  com o mapeamento `1→critical … 5→minimal` implícito em `:84-88`, os limites 3/200/1/5 e `'#000000'`, embora `utils/helpers.py:110-116` tenha constantes não usadas.
- **Descrição técnica:** literais de domínio espalhados, com constantes equivalentes já declaradas e ignoradas.
- **Princípio violado:** constantes nomeadas; fonte única da verdade.
- **Impacto:** legibilidade e risco de divergência.
- **Justificativa da severidade:** LOW (exemplo literal).
- **Direcionamento de melhoria:** um módulo de constantes de domínio (status, roles, faixas de prioridade e rótulos, limites) usado em todos os pontos (RP-18).
- **Altera contrato:** Não

---

### [LOW] F-16: Código verboso/não idiomático (AP-24)

- **Categoria:** Qualidade
- **Arquivo:** `models/task.py:38-60` (adicionais: `models/user.py:34-38`; `routes/task_routes.py:30-39`, `:141`, `:210`; `utils/helpers.py:103`)
- **Localização:** métodos booleanos dos models; cálculo de atraso; tratamento de tags
- **Evidência:**

  ```python
  141 |         if type(tags) == list:
  ```

  e ifs aninhados de 3 níveis para devolver um booleano em `is_overdue`.
- **Descrição técnica:** retorno de booleano por if/else, aninhamento desnecessário e `type(x) == list`.
- **Princípio violado:** Clean Code; Zen of Python.
- **Impacto:** legibilidade.
- **Justificativa da severidade:** LOW.
- **Direcionamento de melhoria:** expressões booleanas diretas e `isinstance` (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-17: Nomes pouco expressivos (AP-22)

- **Categoria:** Qualidade
- **Arquivo:** `routes/report_routes.py:24-28` (adicionais: `routes/task_routes.py:16`; `routes/user_routes.py:14`; `models/category.py:14`; `models/task.py:45`)
- **Localização:** variáveis de laço e acumuladores em lógica de negócio
- **Evidência:**

  ```python
  24 |     p1 = Task.query.filter_by(priority=1).count()
  ```

  além de `t`, `u`, `c`, `d`, `p` em lógica de negócio.
- **Descrição técnica:** nomes de uma letra/siglas que não revelam intenção.
- **Princípio violado:** Clean Code (nomes significativos).
- **Impacto:** legibilidade.
- **Justificativa da severidade:** LOW (exemplo literal).
- **Direcionamento de melhoria:** renomear internamente (RP-20).
- **Altera contrato:** Não

## 6. APIs deprecated

| Ocorrência | Arquivo:linhas | Status | Desde a versão | Equivalente moderno |
|---|---|---|---|---|
| `datetime.utcnow()` | `models/category.py:11`; `models/task.py:15,16,52`; `models/user.py:14`; `routes/task_routes.py:31,72,215,285`; `routes/user_routes.py:172`; `routes/report_routes.py:35,42,45,71,133`; `services/notification_service.py:35`; `utils/helpers.py:38`; `seed.py:66,67,69,70,74` | deprecated | Python 3.12 | `datetime.now(timezone.utc)` |
| `Model.query.get(id)` | `routes/task_routes.py:42,51,67,117,122,158,188,195,227`; `routes/user_routes.py:29,94,136,155`; `routes/report_routes.py:105,192,213` | legacy (`LegacyAPIWarning`) | SQLAlchemy 2.0 | `db.session.get(Model, id)` |

## 7. Considerações finais

O projeto parte de **camadas parciais**. A estrutura de pastas existe, mas a lógica está concentrada em rotas gordas, e os serviços, helpers, constantes e métodos de domínio estão desconectados. Os riscos mais graves são de segurança e estão encadeados: os segredos estão no código, as senhas usam MD5 e o hash volta ao cliente, e nenhuma rota tem autenticação.

Ordem natural de correção: config (F-01) e app factory (F-12) → senha (F-02) e serialização (F-03) → services/validadores reconectando os órfãos (F-05, F-06, F-07, F-10) → error handler (F-08) → consultas (F-09) → APIs deprecated e limpeza (F-11, F-13 a F-17). F-04 (auth) é o item com maior impacto no contrato e depende de decisões de negócio sobre quais rotas ficam públicas.

**Avaliados e descartados:**

- AP-02: `Task.title.like(f'%{query}%')` em `routes/task_routes.py:252` é passado como parâmetro vinculado pelo ORM, então não há injeção. Só os curingas `%`/`_` do usuário não são escapados.
- AP-13: `delete_user` apaga tarefas e usuário em um único commit com rollback.
- AP-15: ao apagar uma categoria, o SQLAlchemy anula `category_id` das tarefas carregadas pelo backref.
- AP-08: o roteamento está em blueprints separados.
- AP-11: `db = SQLAlchemy()` é o objeto da extensão; a lista em `NotificationService` é de instância e o serviço não é usado.
- AP-07: não há endpoint administrativo perigoso.

**Limitações:** as dependências não estão instaladas no ambiente e não há lockfile, então as versões resolvidas não foram verificadas. Nenhuma execução da aplicação foi feita nas Fases 1–2. Auditoria reexecutada em 2026-12-06 sobre código inalterado (arquivos de 2026-12-05, `git status` limpo, 1158 linhas), com as evidências `arquivo:linha` reconferidas.

================================
Total: 17 findings
================================
