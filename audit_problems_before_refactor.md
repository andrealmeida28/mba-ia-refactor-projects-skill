# Análise Manual dos Projetos — Pós-Refatoração

> Etapa **"1. Análise Manual dos Projetos"** do desafio *Criação de Skills — Refatoração Arquitetural Automatizada* (MBA em IA — Full Cycle), refeita sobre o **estado atual do código, depois da refatoração para MVC**.
> Data da análise: 2026-12-07. Base analisada: working tree do repositório com as mudanças da refatoração **staged e ainda não commitadas**, sobre o commit `6d1ce62`. Nenhum arquivo foi modificado durante a análise.
> Documento-irmão: [`readme_manual.md`](readme_manual.md), a análise manual do código **original** (linha de base, 39 achados).

---

## 1. Objetivo

O README do curso pede que, antes de construir e validar a Skill `refactor-arch`, os três projetos sejam analisados manualmente. A meta é identificar e documentar, por projeto, **no mínimo 5 problemas**: **≥ 1 CRITICAL ou HIGH**, **≥ 2 MEDIUM** e **≥ 2 LOW**, com severidade e justificativa.

A primeira análise ([`readme_manual.md`](readme_manual.md)) foi feita sobre o código original. Desde então, os três projetos foram refatorados para MVC (resultado da Fase 3). Este documento repete a análise manual, com o mesmo método e os mesmos critérios, **sobre o código refatorado**. Ele tem dois propósitos:

1. **Verificar o resultado da refatoração**: quais achados da linha de base foram de fato eliminados, comprovado em execução.
2. **Identificar os problemas que permanecem ou surgiram** no código atual, com a mesma exigência de evidência. Isso serve de insumo para novas iterações da Skill, já que o README prevê de 2 a 4 iterações, e de referência para comparar com uma nova auditoria automatizada.

| Projeto | Stack | Domínio |
|---|---|---|
| `code-smells-project/` | Python/Flask | API de E-commerce |
| `ecommerce-api-legacy/` | Node.js/Express | LMS API com fluxo de checkout |
| `task-manager-api/` | Python/Flask | API de Task Manager |

### 1.1 Ambiguidades registradas antes da análise

1. **Nome do arquivo de saída.** A instrução desta etapa manda, na seção 7, criar `readme_manual.md`, mas no resumo final (item 5) pede o caminho de `readme_manual_pos_refactor.md`. Como `readme_manual.md` já existe (é a análise do código original) e o código agora está refatorado, a decisão foi criar **`readme_manual_pos_refactor.md`** com a análise do estado atual e **não alterar** `readme_manual.md`, preservando a linha de base para comparação.
2. **Local da documentação.** O README do curso (linha 141) pede os achados na seção "Análise Manual" do `README.md`. Por instrução desta etapa, o `README.md` original não foi alterado.
3. **"Não modificar arquivos-fonte"** foi interpretado como não alterar nada no working tree, inclusive as mudanças staged da refatoração. Isso foi comprovado ao final por comparação de hashes SHA-256 (ver §8).

---

## 2. Metodologia

### 2.1 Fontes de requisitos

- `README.md` do curso, relido integralmente e idêntico ao do commit original (`git diff --quiet HEAD -- README.md` sem diferenças). As seções relevantes são *Definição de Severidades* (linhas 21–28), *1. Análise Manual dos Projetos* (125–145) e *A) Seção "Análise Manual"* (356–360).
- READMEs atualizados de cada projeto, que agora documentam configuração, autenticação e estrutura.

### 2.2 Investigação

1. **Snapshot de integridade.** Antes de começar, foi calculado o SHA-256 de todos os 160 arquivos do repositório (excluindo `.git`, `node_modules` e `__pycache__`).
2. **Leitura integral do código-fonte atual**:
   - projeto 1: 41 arquivos `.py`, 1.296 linhas;
   - projeto 2: 27 arquivos `.js`, 549 linhas, mais `package.json`, `package-lock.json` e `api.http`;
   - projeto 3: 38 arquivos `.py`, 1.640 linhas.

   Os arquivos da Skill (`.claude/skills/`) e os relatórios (`reports/`) não são objeto desta análise.
3. **Mapeamento** de stack, ponto de entrada, camadas, fluxo de dependências e regras de negócio.
4. **Investigação arquitetural** com os mesmos eixos da linha de base: SOLID, separação MVC, acoplamento, duplicação, erros, segurança (autenticação **e autorização**), integridade de dados, performance e APIs depreciadas.
5. **Verificação dinâmica sem risco.** Os projetos foram copiados para um diretório temporário fora do repositório (excluindo `.claude/`, bancos e `node_modules`). As dependências foram instaladas nesse diretório. As requisições foram feitas pelo test client do Flask e por `curl` contra o servidor Node. Ambiente: Python 3.14.5, Flask 3.1.1, Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.1.10, SQLite 3.50.4, Node.js 24.16.0.
6. **Re-teste da linha de base.** Os exploits e comportamentos documentados em `readme_manual.md` foram repetidos contra o código atual, para classificar cada achado antigo como resolvido, parcial ou pendente.
7. **Descarte de hipóteses não comprovadas.** Uma suspeita de condição de corrida no checkout concorrente do projeto 2 (dois cadastros simultâneos com o mesmo e-mail) foi testada e **não se reproduziu**: as 4 requisições paralelas retornaram 200. Por isso ela **não foi incluída**.

As evidências vêm exclusivamente dos arquivos dos projetos. A execução serve apenas para confirmar a leitura e é indicada como "Verificado em execução".

### 2.3 Critérios de severidade (README, linhas 21–28)

| Severidade | Definição do curso |
|---|---|
| **CRITICAL** | Falhas graves que impedem o funcionamento correto, expõem dados sensíveis (credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (God Class com banco + lógica + roteamento). |
| **HIGH** | Fortes violações de MVC/SOLID que dificultam muito manutenção e testes (lógica pesada em Controllers, acoplamento sem DI, estado global mutável). |
| **MEDIUM** | Padronização, duplicação, performance moderada (N+1, middlewares inadequados, validações ausentes nas rotas). |
| **LOW** | Legibilidade, nomenclatura, magic numbers. |

Regras de aplicação, iguais às da linha de base para permitir comparação:

- A severidade foi enquadrada pelo **impacto concreto observado**, com justificativa quando o problema fica entre duas faixas.
- A ausência de controle de acesso não aparece explicitamente na escala do curso. Mantendo o critério da linha de base, ela foi classificada como **HIGH** quando não expõe credenciais ou segredos (esses seriam CRITICAL).
- Problemas iguais em projetos diferentes recebem a mesma severidade, salvo diferença de contexto justificada (ex.: enumeração de contas e unicidade de e-mail nos projetos 1 e 3).
- Recomendações aparecem apenas em "Direcionamento de melhoria".

### 2.4 Convenções

- `PR1-xx` = code-smells-project · `PR2-xx` = ecommerce-api-legacy · `PR3-xx` = task-manager-api (prefixo "PR" = pós-refatoração). IDs `P1-xx`, `P2-xx` e `P3-xx` referem-se à linha de base.
- Nos trechos de evidência, o número antes de `|` é a linha no arquivo atual.

---

## 3. Projeto 1 — code-smells-project

### 3.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | Python (sem versão fixada; executado com 3.14.5) |
| Framework | Flask 3.1.1, flask-cors 5.0.1 (`requirements.txt`). Usa também `itsdangerous`, `werkzeug` e `click`, instalados com o Flask |
| Persistência | SQLite (`loja.db`) via `sqlite3`, SQL parametrizado em repositórios, conexão por requisição (`flask.g`) |
| Ponto de entrada | `app.py`, que chama `create_app()` de `loja/__init__.py` (composition root) |
| Arquivos-fonte | 41 arquivos `.py`, 1.296 linhas |
| Endpoints | 18: produtos (6), usuários (3) + login, pedidos (4), relatório, health, index. Reset do banco virou comando CLI `flask --app app reset-db` |
| Configuração | Variáveis de ambiente (`loja/config/settings.py`, `.env.example`); debug desligado por padrão; `SECRET_KEY` obrigatória com `APP_ENV=production` |

### 3.2 Visão geral da arquitetura encontrada

A aplicação agora tem camadas reais com dependência em um único sentido:

```
routes/ (Blueprints + decorators de auth) → controllers/ (HTTP fino) → schemas/ (validação/serialização)
        → services/ (regras + transação) → repositories/ (SQL parametrizado) → database/ (conexão por requisição)
models/ (dataclasses + constantes + regra de desconto) · middlewares/ (auth Bearer, error handler) · utils/security.py
```

`container.py` monta os repositórios e serviços com injeção do provedor de conexão. Os controllers obtêm os serviços por `current_services()`. Pontos fortes verificados: transações explícitas (`BEGIN IMMEDIATE`), baixa de estoque condicional (`estoque >= ?`), serialização por allowlist (sem senha), handler de erro central e exceções de domínio.

### 3.3 Situação dos achados da linha de base

| ID original | Problema | Situação | Evidência atual |
|---|---|---|---|
| P1-01 | SQL Injection | ✅ Resolvido | Repositórios usam `?`. O login `admin@loja.com' --` agora retorna **401** |
| P1-02 | `/admin/query` e `/admin/reset-db` | ✅ Resolvido | Rotas removidas (**404**); reset virou CLI com confirmação |
| P1-03 | Segredo hardcoded/vazado no `/health` | ✅ Resolvido | `settings.py`; `/health` devolve apenas `counts/database/status/versao` |
| P1-04 | Senhas em texto puro e expostas | ✅ Resolvido | `werkzeug` hash + migração no boot; `GET /usuarios` exige admin (**401** sem token) |
| P1-05 | Mistura de camadas | ✅ Resolvido | services/repositories/controllers separados |
| P1-06 | Conexão global mutável | ✅ Resolvido | `connection.get_db()` por requisição + DI |
| P1-07 | N+1 em pedidos | ✅ Resolvido | 2 consultas (`pedido_repository.list`); ver porém PR1-04 |
| P1-08 | Validação de pedido | ✅ Resolvido | Quantidade negativa e usuário inexistente agora retornam **400** |
| P1-09 | Erro genérico vazando detalhes | ✅ Resolvido | `middlewares/error_handler.py`; JSON malformado vira 400 com mensagem de domínio |
| P1-10 | Duplicação | ✅ Resolvido | `validate_produto` único; `serializers.py` |
| P1-11 | Magic numbers | ✅ Resolvido | `models/constants.py` (`FAIXAS_DESCONTO`, `StatusPedido`) |
| P1-12 | `print` com dados pessoais | ✅ Resolvido | `logging` registra apenas IDs |
| P1-13 | Nomenclatura/código morto | ✅ Resolvido nos pontos citados | `produto_id`/`usuario_id`; imports citados removidos |

### 3.4 Problemas identificados

---

### PR1-01 — Recursos por usuário sem controle de acesso (criação de pedido em nome de terceiros e leitura de dados alheios)

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `code-smells-project/loja/routes/pedidos.py`, `code-smells-project/loja/routes/usuarios.py`, `code-smells-project/loja/schemas/validators.py`, `code-smells-project/loja/services/pedido_service.py`

**Localização:** `routes/pedidos.py` linhas 8 e 10; `routes/usuarios.py` linha 9; `schemas/validators.py` linhas 112–120; `services/pedido_service.py` linhas 17–21

**Evidência:**

```python
# loja/routes/pedidos.py
8  | bp.add_url_rule("/pedidos", "criar_pedido", c.criar_pedido, methods=["POST"])
9  | bp.add_url_rule("/pedidos", "listar_todos_pedidos", require_admin(c.listar_todos_pedidos), methods=["GET"])
10 | bp.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", c.listar_pedidos_usuario, methods=["GET"])
```

```python
# loja/schemas/validators.py — o dono do pedido vem do corpo da requisição
114 |     usuario_id = dados.get("usuario_id")
...
119 |     if not _is_int(usuario_id) or usuario_id < 1:
120 |         raise ValidationError("Usuario ID inválido")
```

```python
# loja/routes/usuarios.py
9  | bp.add_url_rule("/usuarios/<int:usuario_id>", "buscar_usuario", c.buscar_usuario, methods=["GET"])
```

**Descrição técnica:**
A refatoração introduziu autenticação por token (`middlewares/auth.py`), mas aplicou `require_admin` apenas a rotas administrativas. Três rotas que operam sobre dados **de um usuário específico** continuam públicas, e nenhuma compara o usuário autenticado com o recurso:

- `POST /pedidos` não exige token e aceita `usuario_id` arbitrário no corpo. O serviço (linhas 17–21) só verifica se esse usuário **existe**. Qualquer cliente cria pedidos em nome de qualquer conta, e isso **debita estoque real**.
- `GET /pedidos/usuario/<id>` expõe o histórico de compras de qualquer usuário.
- `GET /usuarios/<id>` expõe nome, e-mail e tipo de qualquer conta, inclusive do administrador, o que permite enumerar contas por ID sequencial.

*Verificado em execução (cópia temporária):* sem token, `POST /pedidos` com `usuario_id: 3` retornou **201** e debitou 3 unidades de estoque. `GET /pedidos/usuario/3` retornou o pedido. `GET /usuarios/1` retornou `{"email": "admin@loja.com", "tipo": "admin", ...}`.

**Princípio ou boa prática violada:**
OWASP A01:2021 (Broken Access Control / IDOR); a identidade do ator deve vir da credencial autenticada, não do payload.

**Impacto:**
Pedidos fraudulentos atribuídos a terceiros, esgotamento de estoque por qualquer cliente anônimo, exposição de histórico de compras e de dados pessoais (e-mail).

**Justificativa da severidade:**
Mesmo critério da linha de base para ausência de controle de acesso (P2-05, P3-04): **HIGH**. Não é CRITICAL porque não expõe credenciais nem segredos (senhas e tokens continuam protegidos), mas é uma falha grave em fluxos de negócio centrais (pedido e estoque) que impede uso seguro em produção.

**Direcionamento de melhoria:**
Exigir `require_auth()` nessas rotas. Derivar o dono do pedido de `g.auth["uid"]` em vez do corpo e permitir acesso a `/pedidos/usuario/<id>` e `/usuarios/<id>` apenas ao próprio usuário ou a admin (verificação de posse no serviço ou num decorator).

---

### PR1-02 — Conta administrativa com senha pública provisionada automaticamente em qualquer ambiente

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `code-smells-project/loja/database/schema.py`, `code-smells-project/loja/__init__.py`, `code-smells-project/README.md`

**Localização:** `schema.py` linhas 64–69, 78–89 e 103–106; `loja/__init__.py` linhas 33–34; `README.md` linha 25

**Evidência:**

```python
# loja/database/schema.py
64 | # Senhas de exemplo documentadas; gravadas somente como hash.
65 | _USUARIOS_SEED = (
66 |     ("Admin", "admin@loja.com", "admin123", "admin"),
...
103 | def initialize(conn):
104 |     create_tables(conn)
105 |     seed_if_empty(conn)
```

```python
# loja/__init__.py — executado em todo create_app(), sem checar o ambiente
33 |     with app.app_context():
34 |         schema.initialize(connection.get_db())
```

```markdown
<!-- README.md -->
25 | Credencial de exemplo: `admin@loja.com` / `admin123`.
```

**Descrição técnica:**
Toda inicialização da aplicação chama `seed_if_empty`, que, se a tabela `produtos` estiver vazia, cria um usuário `admin` com a senha `admin123`. A senha está no código-fonte e publicada no README. Não há condição por ambiente: o seed roda igualmente com `APP_ENV=production`. A API também **não oferece nenhuma rota para trocar senha ou remover usuários** (`routes/usuarios.py` tem apenas GET, POST e login), então a credencial padrão não pode ser neutralizada pela própria aplicação. Ela concede acesso a todas as rotas `require_admin`: alterar e excluir produtos, ver todos os usuários e pedidos, mudar status e ver relatórios.

*Verificado em execução:* com `APP_ENV=production` e `SECRET_KEY` definida, um banco vazio subiu com `admin@loja.com/admin123`, e o login retornou **200** com `tipo: admin`.

**Princípio ou boa prática violada:**
OWASP A07:2021 (Identification and Authentication Failures, credenciais padrão); CWE-1392 (Use of Default Credentials); "secure by default".

**Impacto:**
Qualquer implantação nova (ou banco recriado) nasce com um administrador de senha pública. A fronteira de segurança construída na refatoração (tokens assinados, `require_admin`) fica anulada nesse cenário.

**Justificativa da severidade:**
O README do curso trata "credenciais hardcoded" como CRITICAL. Aqui o hash é gravado corretamente e o objetivo declarado é ter dados de exemplo, mas a credencial é **efetiva em produção** e só pode ser removida editando o banco manualmente. Foi classificado como **HIGH**, e não CRITICAL, porque o efeito depende de o banco estar vazio no boot (implantação nova). Não há vazamento de segredo de infraestrutura nem exposição em instâncias já populadas.

**Direcionamento de melhoria:**
Restringir o seed a desenvolvimento (ou a um comando CLI explícito, como já foi feito com `reset-db`). Em produção, criar o admin inicial por CLI com senha informada pelo operador e oferecer troca de senha.

---

### PR1-03 — Ciclo de vida do pedido sem regras: transições livres e cancelamento que não devolve estoque

**Severidade:** MEDIUM

**Categoria:** Regras de Negócio / Integridade de Dados

**Arquivo:** `code-smells-project/loja/services/pedido_service.py`, `code-smells-project/loja/schemas/validators.py`, `code-smells-project/loja/services/notificacao_service.py`

**Localização:** `pedido_service.py` linhas 48–53; `validators.py` linhas 139–143; `notificacao_service.py` linhas 16–20

**Evidência:**

```python
# loja/services/pedido_service.py
48 |     def atualizar_status(self, pedido_id, status):
49 |         with transaction(self._db()):
50 |             if not self._pedidos.exists(pedido_id):
51 |                 raise NotFoundError("Pedido não encontrado")
52 |             self._pedidos.update_status(pedido_id, status)
53 |         self._notificacoes.status_alterado(pedido_id, status)
```

```python
# loja/services/notificacao_service.py
19 |         elif status == StatusPedido.CANCELADO:
20 |             log.info("NOTIFICAÇÃO: pedido %s cancelado. Devolver estoque.", pedido_id)
```

**Descrição técnica:**
A validação (`validate_status`) aceita qualquer valor de `StatusPedido.TODOS`, e o serviço grava o novo status sem considerar o atual. Não existe máquina de estados: um pedido `cancelado` pode voltar a `entregue`, e um `entregue` pode voltar a `pendente`. O cancelamento apenas registra no log a mensagem "Devolver estoque", sem que nenhum código restaure as quantidades debitadas em `criar()` (linhas 36–40). Agora que a camada de serviço existe e concentra as regras de pedido, essa ausência fica explícita.

*Verificado em execução:* o estoque do produto 2 ficou em 47 após um pedido de 3 unidades e **continuou em 47** após o cancelamento. As transições `cancelado → entregue` e `entregue → pendente` retornaram **200**.

**Princípio ou boa prática violada:**
Invariantes de domínio / máquina de estados explícita; consistência entre estoque e pedidos.

**Impacto:**
Estoque "vazado" a cada cancelamento (produtos ficam indisponíveis sem ter sido vendidos), histórico de pedidos incoerente e relatórios de vendas (`pedidos_aprovados` e `pedidos_cancelados`) que deixam de refletir o fluxo real.

**Justificativa da severidade:**
Enquadra-se como regra/validação ausente (MEDIUM no README). Corrompe dados de estoque de forma gradual, mas exige um admin autenticado para alterar status e não compromete segurança nem a estrutura da aplicação.

**Direcionamento de melhoria:**
Definir as transições permitidas no domínio (ex.: um mapa `{pendente: {aprovado, cancelado}, ...}`) e, no cancelamento, devolver o estoque na mesma transação que altera o status.

---

### PR1-04 — Listagem de pedidos sem paginação, com cláusula `IN` de tamanho ilimitado que falha com volume real

**Severidade:** MEDIUM

**Categoria:** Performance / Confiabilidade

**Arquivo:** `code-smells-project/loja/repositories/pedido_repository.py` (uso em `loja/controllers/pedido_controller.py`)

**Localização:** `pedido_repository.py` linhas 12–35 (em especial 23–34); `pedido_controller.py` linhas 19–21; também `produto_repository.py` 15–17 e `usuario_repository.py` 15–16

**Evidência:**

```python
# loja/repositories/pedido_repository.py
16 |             rows = conn.execute(_SELECT_PEDIDOS).fetchall()
...
23 |         por_id = {p.id: p for p in pedidos}
24 |         marcadores = ", ".join("?" for _ in por_id)
25 |         itens = conn.execute(
...
31 |             WHERE i.pedido_id IN ({marcadores})
...
34 |             list(por_id),
```

**Descrição técnica:**
A correção do N+1 (linha de base P1-07) trocou o laço por uma consulta `IN` com **um parâmetro por pedido**. Como `GET /pedidos` carrega todos os pedidos sem paginação, o número de parâmetros cresce com a tabela até ultrapassar o limite de variáveis do SQLite (`SQLITE_MAX_VARIABLE_NUMBER`). A partir daí, a listagem passa a falhar sempre. As listagens de produtos e usuários também retornam a tabela inteira.

*Verificado em execução (SQLite 3.50.4):* com cerca de 33.000 pedidos, `GET /pedidos` (admin) retornou **500**, e o log registrou `sqlite3.OperationalError: too many SQL variables`.

**Princípio ou boa prática violada:**
Paginação de coleções; consultas com custo limitado (JOIN ou subconsulta em vez de listas de parâmetros proporcionais ao volume).

**Impacto:**
A rota administrativa de pedidos deixa de funcionar permanentemente quando a loja cresce. Antes disso, as respostas e o uso de memória crescem sem limite.

**Justificativa da severidade:**
Gargalo de performance com falha determinística em volume alto: MEDIUM ("gargalos de performance moderada"). Não afeta o volume atual nem outras rotas.

**Direcionamento de melhoria:**
Paginar (`LIMIT/OFFSET` ou cursor) e buscar os itens com `JOIN` ou `WHERE pedido_id IN (SELECT id ... LIMIT ...)`, eliminando a lista de parâmetros.

---

### PR1-05 — Política de senha inexistente e login sem limitação de tentativas

**Severidade:** MEDIUM

**Categoria:** Segurança

**Arquivo:** `code-smells-project/loja/schemas/validators.py`, `code-smells-project/loja/services/usuario_service.py`

**Localização:** `validators.py` linhas 90–99; `usuario_service.py` linhas 41–46

**Evidência:**

```python
# loja/schemas/validators.py
90 | def validate_usuario(dados):
...
93 |     if not nome or not email or not senha:
94 |         raise ValidationError("Nome, email e senha são obrigatórios")
95 |     if not all(isinstance(v, str) for v in (nome, email, senha)):
...
97 |     if not _EMAIL_RE.match(email):
```

**Descrição técnica:**
O cadastro exige apenas que a senha seja um texto não vazio. Não há tamanho mínimo nem qualquer outra regra. O login (`AuthService.autenticar`) não conta falhas, não aplica atraso progressivo nem bloqueio. Combinado com senhas de 1 caractere, isso torna a força bruta online trivial.

*Verificado em execução:* `POST /usuarios` com `"senha": "1"` retornou **201**.

**Princípio ou boa prática violada:**
OWASP A07:2021; OWASP ASVS V2.1 (comprimento mínimo de senha) e V2.2 (proteção contra força bruta).

**Impacto:**
Contas de clientes, que agora têm tokens e acesso aos próprios dados, ficam vulneráveis a adivinhação de senha.

**Justificativa da severidade:**
Validação ausente na rota, com efeito de segurança: MEDIUM. Não é HIGH porque o hash está correto (o vazamento do banco não revela as senhas) e o cadastro público só cria contas `cliente`.

**Direcionamento de melhoria:**
Definir comprimento mínimo (ex.: 8) em `validate_usuario` e adicionar limitação de tentativas por e-mail/IP no login (ex.: Flask-Limiter ou contador com backoff).

---

### PR1-06 — Enumeração de contas pelo tempo de resposta do login

**Severidade:** LOW

**Categoria:** Segurança

**Arquivo:** `code-smells-project/loja/services/usuario_service.py`, `code-smells-project/loja/utils/security.py`

**Localização:** `usuario_service.py` linhas 41–46; `security.py` linhas 13–16

**Evidência:**

```python
# loja/services/usuario_service.py
43 |         usuario = self._usuarios.get_by_email(email)
44 |         if usuario is None or not verify_password(senha, usuario.senha_hash):
```

**Descrição técnica:**
Quando o e-mail não existe, a avaliação em curto-circuito da linha 44 retorna sem executar `verify_password`, que é deliberadamente lenta (scrypt). Com isso, a resposta para um e-mail inexistente é cerca de 80 vezes mais rápida, e o tempo do 401 revela quais e-mails estão cadastrados, apesar de a mensagem ser a mesma.

*Verificado em execução:* média de 5 tentativas: **1,3 ms** para e-mail inexistente contra **107,9 ms** para `admin@loja.com`.

**Princípio ou boa prática violada:**
CWE-208 (Observable Timing Discrepancy); respostas de autenticação indistinguíveis.

**Impacto:**
Permite montar listas de contas válidas para PR1-05 (força bruta) e phishing.

**Justificativa da severidade:**
**LOW**, porque o cadastro (`POST /usuarios`) já revela a existência do e-mail com **409 "Email já cadastrado"** (verificado), e `GET /usuarios/<id>` expõe e-mails (PR1-01). O ganho marginal para o atacante é pequeno.

**Direcionamento de melhoria:**
Executar uma verificação de hash "dummy" quando o usuário não existe, para igualar o custo, e tratar a enumeração no cadastro (resposta neutra ou confirmação por e-mail).

---

### PR1-07 — Unicidade de e-mail garantida só pela aplicação e sensível a maiúsculas/minúsculas

**Severidade:** LOW

**Categoria:** Integridade de Dados

**Arquivo:** `code-smells-project/loja/database/schema.py`, `code-smells-project/loja/repositories/usuario_repository.py`, `code-smells-project/loja/services/usuario_service.py`

**Localização:** `schema.py` linhas 22–29; `usuario_repository.py` linhas 21–23; `usuario_service.py` linhas 28–30

**Evidência:**

```python
# loja/database/schema.py
22 |     CREATE TABLE IF NOT EXISTS usuarios (
...
25 |         email TEXT,
```

```python
# loja/repositories/usuario_repository.py
22 |         row = self._db().execute(f"{_SELECT} WHERE email = ? ORDER BY id LIMIT 1", (email,)).fetchone()
```

**Descrição técnica:**
A coluna `email` não tem restrição `UNIQUE`. A unicidade depende apenas da checagem em `UsuarioService.criar`, e o `ORDER BY id LIMIT 1` no repositório admite que duplicatas podem existir (bancos legados). Além disso, o e-mail não é normalizado: `ADMIN@loja.com` e `admin@loja.com` são aceitos como contas distintas.

*Verificado em execução:* `POST /usuarios` com `ADMIN@loja.com` retornou **201** enquanto `admin@loja.com` já existia.

**Princípio ou boa prática violada:**
Integridade garantida no banco (constraints); normalização de identificadores.

**Impacto:**
Contas duplicadas para a mesma pessoa e confusão de identidade (um e-mail "parecido" com o do admin). Escritas fora do serviço, como scripts ou migrações, não são impedidas de duplicar.

**Justificativa da severidade:**
**LOW**: o login usa comparação exata, então não há sequestro de conta, e a transação `BEGIN IMMEDIATE` evita duplicatas exatas por concorrência. O efeito é de qualidade e consistência de dados.

**Direcionamento de melhoria:**
Normalizar (`strip().lower()`) na validação e criar um índice `UNIQUE` em `lower(email)` por migração, com tratamento das duplicatas legadas.

---

### PR1-08 — Valores monetários em ponto flutuante binário

**Severidade:** LOW

**Categoria:** Qualidade de Código / Integridade de Dados

**Arquivo:** `code-smells-project/loja/database/schema.py`, `code-smells-project/loja/services/pedido_service.py`, `code-smells-project/loja/models/entities.py`

**Localização:** `schema.py` linhas 14, 36 e 46; `pedido_service.py` linha 33; `entities.py` linhas 13 e 54

**Evidência:**

```python
# loja/services/pedido_service.py
33 |                 total = total + (produto.preco * item["quantidade"])
```

```python
# loja/database/schema.py
14 |         preco REAL,
...
36 |         total REAL,
```

**Descrição técnica:**
Preços e totais são `float` no Python e `REAL` no SQLite, e o total do pedido é gravado sem arredondamento. Valores decimais como 89,90 não têm representação exata em binário.

*Verificado em execução:* um pedido de 3 × 89,90 gravou e devolveu `"total": 269.70000000000005`.

**Princípio ou boa prática violada:**
Representação de dinheiro em tipo decimal ou em inteiros de centavos.

**Impacto:**
Valores com resíduo exibidos ao cliente e acumulados no faturamento. O relatório arredonda só na saída (`relatorio_service.py` linhas 16–18).

**Justificativa da severidade:**
**LOW**: a diferença é sub-centavo e não altera o comportamento. É problema de padronização e precisão, sem impacto funcional no volume atual.

**Direcionamento de melhoria:**
Armazenar centavos em `INTEGER` ou usar `decimal.Decimal` com arredondamento explícito (`ROUND_HALF_EVEN`) ao calcular totais.

---

### PR1-09 — Controller acoplado ao driver de banco (`sqlite3.Error`)

**Severidade:** LOW

**Categoria:** Arquitetura

**Arquivo:** `code-smells-project/loja/controllers/sistema_controller.py`

**Localização:** linhas 2 e 27–33

**Evidência:**

```python
2  | import sqlite3
...
27 | def health_check():
28 |     try:
29 |         counts = current_services().sistema.contagens()
30 |     except sqlite3.Error:
```

**Descrição técnica:**
Pela arquitetura documentada (`README.md` linhas 52–54), os controllers deveriam conhecer apenas serviços. Aqui o controller importa e captura uma exceção específica do driver SQLite, um detalhe de infraestrutura que deveria ficar contido em `database/` ou `repositories/`.

**Princípio ou boa prática violada:**
DIP / separação de camadas (a camada de apresentação depende de detalhe de persistência).

**Impacto:**
Trocar o banco exige alterar um controller. O ponto é isolado (único controller com esse acoplamento), mas quebra a regra da própria arquitetura.

**Justificativa da severidade:**
**LOW**: um único ponto, de baixo impacto e fácil correção.

**Direcionamento de melhoria:**
Fazer `SistemaService` traduzir falhas de banco para uma exceção de domínio (ex.: `ServicoIndisponivelError`) e deixar o controller depender apenas dela.

---

### PR1-10 — Papel do usuário embutido no token, sem revalidação nem revogação

**Severidade:** LOW

**Categoria:** Segurança

**Arquivo:** `code-smells-project/loja/services/usuario_service.py`, `code-smells-project/loja/middlewares/auth.py`

**Localização:** `usuario_service.py` linha 48; `auth.py` linhas 20–25

**Evidência:**

```python
# loja/services/usuario_service.py
48 |         token = issue_token(self._secret_key, {"uid": usuario.id, "tipo": usuario.tipo})
```

```python
# loja/middlewares/auth.py
20 |             payload = current_services().auth.identificar(_bearer_token())
...
23 |             if tipo and payload.get("tipo") != tipo:
```

**Descrição técnica:**
A autorização decide pelo `tipo` gravado no token no momento do login. O usuário não é recarregado do banco a cada requisição. Se um admin for rebaixado ou removido diretamente no banco, o token antigo continua valendo como admin até expirar (padrão de 8 horas, `settings.py` linha 26). Não há logout nem lista de revogação.

**Princípio ou boa prática violada:**
Revalidação de autorização a cada requisição; revogabilidade de sessão.

**Impacto:**
Janela de privilégio residual após mudança de papel.

**Justificativa da severidade:**
**LOW**: hoje a API não tem rota para alterar papel ou excluir usuário, então o cenário exige intervenção manual no banco. O projeto 3, por comparação, recarrega o usuário a cada requisição (`middlewares/auth.py` linha 32 daquele projeto).

**Direcionamento de melhoria:**
Guardar apenas `uid` no token e carregar o usuário (tipo e estado) a cada requisição, ou manter uma versão de credencial no usuário para invalidar tokens.

---

### 3.5 Resumo quantitativo — code-smells-project

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 0 | — |
| HIGH | 2 | PR1-01, PR1-02 |
| MEDIUM | 3 | PR1-03, PR1-04, PR1-05 |
| LOW | 5 | PR1-06, PR1-07, PR1-08, PR1-09, PR1-10 |
| **Total** | **10** | Mínimo (≥1 CRITICAL/HIGH, ≥2 MEDIUM, ≥2 LOW) **atendido** |

**APIs depreciadas:** nenhuma. A execução com `warnings.simplefilter("default")` não emitiu `DeprecationWarning` originado no código do projeto.

---

## 4. Projeto 2 — ecommerce-api-legacy

### 4.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | JavaScript (Node.js, CommonJS; usa `process.loadEnvFile`, nativo do Node ≥ 20.12) |
| Framework | Express `^4.18.2` (lock 4.22.1); `sqlite3` `^5.1.6` (lock 5.1.7) |
| Persistência | SQLite com wrapper de promises (`database/connection.js`). Padrão `:memory:` e opcional em arquivo via `DATABASE_PATH`. FKs com `ON DELETE RESTRICT`; e-mail `UNIQUE` |
| Ponto de entrada | `src/app.js` chama `createApp()` (composition root em `src/createApp.js`) |
| Arquivos-fonte | 27 arquivos `.js`, 549 linhas |
| Endpoints | `POST /api/checkout` (público), `GET /api/admin/financial-report` e `DELETE /api/users/:id` (Bearer `ADMIN_API_TOKEN`) |

### 4.2 Visão geral da arquitetura encontrada

```
routes/index.js (+ requireAdmin, asyncHandler) → controllers/ → validators/ → services/ (Checkout, Report, User, FakePaymentGateway)
        → models/ (SQL parametrizado por entidade) → database/ (conexão promisificada, schema/seed, withTransaction)
config/ (env) · middlewares/errorHandler · utils/ (scrypt, logger com máscara de cartão, erros)
```

A God Class `AppManager` foi decomposta. Todas as dependências são injetadas em `createApp`, inclusive o `db` (que pode ser substituído em testes). O checkout decide o pagamento **antes** de qualquer escrita e grava usuário, matrícula, pagamento e auditoria em uma transação serializada.

### 4.3 Situação dos achados da linha de base

| ID original | Problema | Situação | Evidência atual |
|---|---|---|---|
| P2-01 | God Class `AppManager` | ✅ Resolvido | Arquivo removido; camadas em `src/` |
| P2-02 | Credenciais hardcoded | ✅ Resolvido | `config/index.js` lê do ambiente; obrigatórias em produção |
| P2-03 | Cartão e chave no log | ✅ Resolvido | Log mostra `{"card":"****4444"}` e não a chave |
| P2-04 | `badCrypto` e senha padrão | ✅ Resolvido | scrypt com salt (`utils/password.js`); senha ≥ 8 obrigatória para usuário novo |
| P2-05 | Admin sem autenticação | ✅ Resolvido | `requireAdmin` deny-by-default; relatório sem token retorna **401** |
| P2-06 | Checkout sem transação | ✅ Resolvido | `withTransaction` + pagamento decidido antes das escritas |
| P2-07 | Queda do processo por `card` numérico | ✅ Resolvido | Retorna **400** e o servidor continua respondendo |
| P2-08 | N+1 no relatório | ✅ Resolvido | Uma consulta (`enrollmentModel.findRevenueRows`) |
| P2-09 | Erros ignorados e respostas inconsistentes | ⚠️ Parcial | Erros tratados de forma central; formato texto × JSON permanece (PR2-03) |
| P2-10 | Órfãos na exclusão | ✅ Resolvido | Anonimização + FK `RESTRICT` |
| P2-11 | Cache global mutável | ✅ Resolvido | Removido |
| P2-12 | Nomes crípticos | ⚠️ Parcial (intencional) | Nomes internos corrigidos; contrato público `usr/eml/pwd/c_id` mantido por compatibilidade (`checkoutValidator.js` linha 8) |
| P2-13 | Código morto | ⚠️ Parcial | O original foi removido, mas surgiram exportações sem uso (`verifyPassword`, ver PR2-01; `apiKey`, ver PR2-05) |
| P2-14 | Magic values | ✅ Resolvido | `models/constants.js` |

### 4.4 Problemas identificados

---

### PR2-01 — Checkout vincula compras a contas existentes apenas pelo e-mail, sem autenticação

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `ecommerce-api-legacy/src/services/checkoutService.js`, `ecommerce-api-legacy/src/validators/checkoutValidator.js`, `ecommerce-api-legacy/src/utils/password.js`

**Localização:** `checkoutService.js` linhas 15–18 e 24–27; `checkoutValidator.js` linhas 15 e 21; `password.js` linhas 11–19

**Evidência:**

```javascript
// src/services/checkoutService.js
15 |         const existingUser = await this.users.findActiveByEmail(email);
16 |         if (!existingUser && (!password || password.length < MIN_PASSWORD_LENGTH)) {
...
25 |             const userId = existingUser
26 |                 ? existingUser.id
27 |                 : await this.users.create({ name, email, passwordHash: hashPassword(password) });
```

```javascript
// src/utils/password.js — existe, mas nenhum arquivo do projeto a chama
11 | function verifyPassword(plain, stored) {
...
19 | module.exports = { hashPassword, verifyPassword };
```

**Descrição técnica:**
Quando o e-mail informado já pertence a um usuário, o checkout usa o ID dessa conta e **ignora a senha** (a senha só é exigida para usuário novo, linha 16; no validador ela é opcional, linha 15). O nome enviado em `usr` também é descartado. Não há outro mecanismo de autenticação de usuário na API. A função `verifyPassword` foi implementada mas não é usada em nenhum ponto (`grep` no projeto retorna apenas a definição e o export), o que sugere que a verificação foi planejada e não conectada.

*Verificado em execução:* `POST /api/checkout` com `"usr": "Atacante"`, e-mail `leonan@fullcycle.com.br` (usuário do seed), **sem `pwd`** e com cartão do próprio atacante retornou **200**. O relatório financeiro passou a listar a matrícula no curso *Docker* em nome de **Leonan**.

**Princípio ou boa prática violada:**
OWASP A07:2021 (Identification and Authentication Failures); OWASP A01 (agir em nome de outro usuário).

**Impacto:**
Qualquer pessoa que conheça um e-mail cadastrado cria matrículas e pagamentos atribuídos a essa conta. Isso polui o histórico financeiro do titular e permite fraude (ex.: usar um cartão roubado em nome de terceiros). A trilha de auditoria (`Checkout curso X por <userId>`) registra a vítima como autora.

**Justificativa da severidade:**
Falha de autenticação no único fluxo de negócio da API: **HIGH**, pelo mesmo critério de controle de acesso da linha de base. Não é CRITICAL porque não expõe credenciais, dados de cartão nem dados pessoais da vítima.

**Direcionamento de melhoria:**
Para e-mail existente, exigir `pwd` e validá-lo com `verifyPassword` (ou autenticação prévia com token). Responder de forma neutra para não revelar se o e-mail existe.

---

### PR2-02 — Seed incondicional impede reiniciar com banco persistente, e produção cai em banco em memória

**Severidade:** HIGH

**Categoria:** Confiabilidade / Arquitetura

**Arquivo:** `ecommerce-api-legacy/src/createApp.js`, `ecommerce-api-legacy/src/database/schema.js`, `ecommerce-api-legacy/src/config/index.js`

**Localização:** `createApp.js` linhas 21–25; `schema.js` linhas 6–7 e 22–27; `config/index.js` linhas 13 e 19–23

**Evidência:**

```javascript
// src/createApp.js
21 |     const db = injectedDb || await createDatabase(config.databasePath);
22 |     if (!injectedDb) {
23 |         await createSchema(db);
24 |         await seed(db);
25 |     }
```

```javascript
// src/database/schema.js
6  |     await run(db, `CREATE TABLE IF NOT EXISTS users (
7  |         id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT, deleted_at DATETIME)`);
...
23 |     await run(db, 'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', ['Leonan', 'leonan@fullcycle.com.br', hashPassword('123')]);
```

```javascript
// src/config/index.js
13 |     databasePath: process.env.DATABASE_PATH || ':memory:',
...
19 | if (config.nodeEnv === 'production') {
20 |     for (const [key, name] of [['paymentGatewayKey', 'PAYMENT_GATEWAY_KEY'], ['adminApiToken', 'ADMIN_API_TOKEN']]) {
```

**Descrição técnica:**
A refatoração tornou o banco configurável (`DATABASE_PATH`, documentado no README do projeto, linha 23) e passou a usar `CREATE TABLE IF NOT EXISTS`, mas `seed()` continua sendo executado **em todo boot** e sem verificar se os dados já existem. Com um arquivo de banco, o primeiro boot funciona. No segundo, o `INSERT` do usuário do seed viola o `UNIQUE` de `users.email`, `createApp` rejeita a promise e `app.js` encerra o processo. Na outra ponta, a validação de produção (linhas 19–23) exige a chave do gateway e o token admin, mas **não** exige `DATABASE_PATH`. Uma implantação com `NODE_ENV=production` sobe silenciosamente com banco em memória, e todo dado financeiro (matrículas, pagamentos, auditoria) se perde no reinício.

*Verificado em execução:* com `DATABASE_PATH` em arquivo, o 1º boot subiu, e o 2º terminou com `exit=1` e `SQLITE_CONSTRAINT: UNIQUE constraint failed: users.email`. Com `NODE_ENV=production` e sem `DATABASE_PATH`, a aplicação subiu normalmente ("rodando na porta 3102") usando `:memory:`.

**Princípio ou boa prática violada:**
Idempotência de inicialização/migrações; separação entre seed de desenvolvimento e bootstrap de produção; "fail fast" para configuração essencial.

**Impacto:**
Não existe configuração em que a aplicação funcione de forma durável. Com persistência ela não reinicia, e sem persistência perde os dados a cada reinício.

**Justificativa da severidade:**
Impede o funcionamento correto na configuração persistente documentada, o que se aproxima da definição de CRITICAL ("impedem o funcionamento correto"). Foi classificado como **HIGH** porque a configuração padrão (memória, desenvolvimento) funciona e não há exposição de dados. A falha atinge a operação em produção.

**Direcionamento de melhoria:**
Tornar o seed idempotente (inserir apenas se a tabela estiver vazia, ou usar `INSERT OR IGNORE`) e restringi-lo a desenvolvimento. Exigir `DATABASE_PATH` (diferente de `:memory:`) quando `NODE_ENV=production`.

---

### PR2-03 — Contrato de resposta inconsistente: sucesso em JSON, erros em texto com `Content-Type: text/html`

**Severidade:** MEDIUM

**Categoria:** Padronização / Qualidade de API

**Arquivo:** `ecommerce-api-legacy/src/middlewares/errorHandler.js`, `ecommerce-api-legacy/src/controllers/userController.js`, `ecommerce-api-legacy/src/controllers/checkoutController.js`

**Localização:** `errorHandler.js` linhas 6–9; `userController.js` linha 9; `checkoutController.js` linha 8

**Evidência:**

```javascript
// src/middlewares/errorHandler.js
6 |         if (err instanceof AppError) return res.status(err.status).send(err.message);
7 |         if (err.type === 'entity.parse.failed') return res.status(400).send('Bad Request');
...
9 |         res.status(500).send('Erro interno');
```

```javascript
// src/controllers/checkoutController.js
8 |             res.status(200).json({ msg: 'Sucesso', enrollment_id: enrollmentId });
```

**Descrição técnica:**
O handler central de erros, que foi a correção de P2-09, responde com `res.send(string)`. O Express envia isso como `text/html; charset=utf-8`. Respostas de sucesso do checkout e do relatório são JSON, e a exclusão de usuário responde texto (linha 9 de `userController.js`). O cliente precisa inspecionar status **e** tipo de conteúdo para interpretar cada resposta, e mensagens de validação (ex.: `Bad Request: c_id deve ser inteiro positivo`) não têm estrutura (campo, código).

*Verificado em execução:* `POST /api/checkout` com `{}` retornou `HTTP/1.1 400` com `Content-Type: text/html; charset=utf-8` e corpo `Bad Request`.

**Princípio ou boa prática violada:**
Contrato de API uniforme (ex.: RFC 9457 *Problem Details*); tipo de conteúdo coerente com o corpo.

**Impacto:**
Clientes mais complexos e frágeis. Servir mensagens como `text/html` também é uma prática insegura caso alguma mensagem passe a ecoar entrada do usuário no futuro (hoje todas são fixas).

**Justificativa da severidade:**
"Problemas de padronização" é exemplo de MEDIUM no README. O formato textual foi mantido para compatibilidade com o contrato original, o que explica, mas não elimina, a inconsistência.

**Direcionamento de melhoria:**
Padronizar o corpo de erro em JSON (ex.: `{ "error": { "code", "message" } }`) com `res.status(...).json(...)`. Se a compatibilidade exigir, versionar a API ou negociar pelo cabeçalho `Accept`.

---

### PR2-04 — Dependência de runtime arrasta pacotes depreciados, incluindo `tar` com vulnerabilidades conhecidas

**Severidade:** MEDIUM

**Categoria:** Dependências / APIs depreciadas

**Arquivo:** `ecommerce-api-legacy/package-lock.json`, `ecommerce-api-legacy/package.json`

**Localização:** `package-lock.json` linhas 2021–2032 (`sqlite3@5.1.7` e suas dependências), 1569–1573 (`prebuild-install@7.1.3`) e 2113–2117 (`tar@6.2.1`); `package.json` linha 11

**Evidência:**

```json
// package-lock.json
2021 |     "node_modules/sqlite3": {
2022 |       "version": "5.1.7",
...
2027 |       "dependencies": {
...
2030 |         "prebuild-install": "^7.1.1",
2031 |         "tar": "^6.1.11"
```

```json
2113 |     "node_modules/tar": {
2114 |       "version": "6.2.1",
...
2117 |       "deprecated": "Old versions of tar are not supported, and contain widely publicized security vulnerabilities, which have been fixed in the current version. Please update. ..."
```

```json
1569 |     "node_modules/prebuild-install": {
1570 |       "version": "7.1.3",
...
1573 |       "deprecated": "No longer maintained. Please contact the author of the relevant native addon; alternatives are available.",
```

**Descrição técnica:**
O lockfile registra 9 pacotes marcados como `deprecated`. Sete são opcionais (cadeia do `node-gyp`). Os dois restantes, **`prebuild-install@7.1.3`** e **`tar@6.2.1`**, são dependências **diretas e não opcionais** do `sqlite3@5.1.7`, o driver de banco da aplicação. O próprio aviso registrado no lockfile informa que versões antigas do `tar` "contêm vulnerabilidades amplamente divulgadas". Esses pacotes são usados na instalação, para baixar e extrair o binário nativo do SQLite.

**Princípio ou boa prática violada:**
Manutenção de dependências suportadas; segurança da cadeia de suprimentos (supply chain).

**Impacto:**
Cada `npm install`/`npm ci` (máquinas de desenvolvimento e CI) executa código depreciado com falhas conhecidas na extração de arquivos. A falta de manutenção do `prebuild-install` também ameaça a instalação do driver em versões futuras do Node.

**Justificativa da severidade:**
O README não classifica dependências depreciadas, e o critério da linha de base (P3-09, APIs depreciadas) as tratou como **MEDIUM**, que foi mantido aqui. Não é HIGH porque o risco se concentra na instalação e não no runtime da API. Não é LOW porque não se trata de legibilidade e há aviso explícito de vulnerabilidade.

**Direcionamento de melhoria:**
Atualizar o driver para uma linha mantida que não dependa desses pacotes, ou migrar para outro driver (ex.: `better-sqlite3`, ou o módulo `node:sqlite` em versões recentes do Node), e incluir `npm audit`/verificação de dependências no CI.

---

### PR2-05 — Gateway simulado ligado em todos os ambientes, com chave obrigatória que nunca é usada

**Severidade:** LOW

**Categoria:** Arquitetura / Configuração

**Arquivo:** `ecommerce-api-legacy/src/services/paymentGateway.js`, `ecommerce-api-legacy/src/createApp.js`, `ecommerce-api-legacy/src/config/index.js`

**Localização:** `paymentGateway.js` linhas 6–14; `createApp.js` linha 32; `config/index.js` linhas 19–23

**Evidência:**

```javascript
// src/services/paymentGateway.js
6  |     constructor({ apiKey, logger }) {
7  |         this.apiKey = apiKey;
...
11 |     charge(cardNumber, amount) {
12 |         this.logger.info('Processando pagamento', { card: maskCard(cardNumber), amount });
13 |         return cardNumber.startsWith(APPROVED_CARD_PREFIX) ? PaymentStatus.PAID : PaymentStatus.DENIED;
```

```javascript
// src/createApp.js
32 |     const paymentGateway = new FakePaymentGateway({ apiKey: config.paymentGatewayKey, logger });
```

**Descrição técnica:**
O composition root instancia sempre o `FakePaymentGateway`, que aprova qualquer cartão iniciado por "4". `apiKey` é guardada mas nunca lida. Ao mesmo tempo, a configuração de produção **exige** `PAYMENT_GATEWAY_KEY`, o que dá a falsa impressão de que existe uma integração real. A simulação é herança declarada do projeto original, e o problema está na falta de um ponto de troca explícito por ambiente e na exigência de uma configuração sem efeito.

**Princípio ou boa prática violada:**
Configuração coerente com o comportamento; seleção de implementação por ambiente no composition root; YAGNI (atributo sem uso).

**Impacto:**
Uma implantação "de produção" bem configurada continua aprovando pagamentos fictícios, e o código passa uma sensação de segurança enganosa.

**Justificativa da severidade:**
**LOW**: o comportamento simulado é intencional e documentado (comentário na linha 4 e no README). O ponto é de coerência de configuração e de código morto (`apiKey`), sem regressão em relação ao original.

**Direcionamento de melhoria:**
Definir uma interface de gateway e escolher a implementação em `createApp` conforme o ambiente (fake só em dev/test, com falha explícita em produção enquanto não houver integração real). Remover a exigência da chave ou usá-la de fato.

---

### PR2-06 — Ação administrativa destrutiva sem trilha de auditoria e sem identidade do operador

**Severidade:** LOW

**Categoria:** Segurança / Rastreabilidade

**Arquivo:** `ecommerce-api-legacy/src/services/userService.js`, `ecommerce-api-legacy/src/middlewares/adminAuth.js`

**Localização:** `userService.js` linhas 11–16; `adminAuth.js` linhas 11–19; contraste com `checkoutService.js` linha 30

**Evidência:**

```javascript
// src/services/userService.js
11 |     async deleteUser(id) {
12 |         await withTransaction(this.db, async () => {
13 |             const changes = await this.users.anonymize(id);
14 |             if (changes === 0) throw new NotFoundError('Usuário não encontrado');
15 |         });
16 |     }
```

```javascript
// src/services/checkoutService.js — único ponto que grava auditoria
30 |             await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`);
```

**Descrição técnica:**
A anonimização de usuário, uma operação irreversível sobre dados pessoais, não grava nenhum registro em `audit_logs`, embora a tabela e o `AuditLogModel` existam e sejam usados no checkout. Além disso, a autenticação admin é um único token compartilhado (`ADMIN_API_TOKEN`), então não há como saber **qual** operador executou a ação.

**Princípio ou boa prática violada:**
OWASP A09:2021 (Security Logging and Monitoring Failures); não repúdio.

**Impacto:**
Exclusões indevidas ou maliciosas não podem ser investigadas nem atribuídas.

**Justificativa da severidade:**
**LOW**: a rota está protegida e a operação preserva os dados financeiros. A lacuna é de rastreabilidade, não de acesso.

**Direcionamento de melhoria:**
Registrar a anonimização em `audit_logs` na mesma transação e, se possível, trocar o token compartilhado por credenciais por operador (ou ao menos um identificador no cabeçalho registrado na auditoria).

---

### 4.5 Resumo quantitativo — ecommerce-api-legacy

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 0 | — |
| HIGH | 2 | PR2-01, PR2-02 |
| MEDIUM | 2 | PR2-03, PR2-04 |
| LOW | 2 | PR2-05, PR2-06 |
| **Total** | **6** | Mínimo **atendido** |

**APIs/dependências depreciadas:** sim. Ver PR2-04 (`tar@6.2.1` e `prebuild-install@7.1.3`, marcados como `deprecated` no `package-lock.json`). Nenhuma API depreciada é chamada pelo código da aplicação.

---

## 5. Projeto 3 — task-manager-api

### 5.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | Python (sem versão fixada; executado com 3.14.5) |
| Framework | Flask 3.0.0, Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x), flask-cors 4.0.0, python-dotenv 1.0.0 (`requirements.txt`; `marshmallow` e `requests` foram removidos) |
| Persistência | SQLite via ORM (`DATABASE_URL`, padrão `sqlite:///tasks.db`); `init_db` chama `create_all` |
| Ponto de entrada | `app.py` chama `create_app()` de `app_factory.py` (composition root); `seed.py` popula o banco |
| Arquivos-fonte | 38 arquivos `.py`, 1.640 linhas |
| Endpoints | 21: tasks (7), users (6) + login, reports (2), categories (4), health, index |
| Autenticação | Token assinado com `itsdangerous` (`uid`), usuário recarregado a cada requisição; `auth_required`, `admin_required`, `optional_auth` |

### 5.2 Visão geral da arquitetura encontrada

```
routes/ (Blueprints + decorators) → controllers/ (finos) → services/ (regras, transação, notificação)
        → models/ (ORM + regras de domínio: is_overdue, overdue_condition, check_password com migração MD5)
schemas/ (validação + serialização) · middlewares/ (auth, error handler) · utils/ (constants, errors, helpers) · config.py
```

O projeto saiu de "camadas só no nome" para camadas usadas de fato. A regra de atraso tem uma única definição (`Task.is_overdue`, mais o equivalente SQL `overdue_condition`). As consultas usam `selectinload` e agregação no banco. A troca de MD5 por `werkzeug` migra hashes legados no login.

### 5.3 Situação dos achados da linha de base

| ID original | Problema | Situação | Evidência atual |
|---|---|---|---|
| P3-01 | Credenciais hardcoded e debug | ✅ Resolvido | `config.py` + `.env`; `SECRET_KEY` obrigatória em produção; debug desligado |
| P3-02 | MD5 sem salt | ✅ Resolvido | `generate_password_hash`; migração no login. Política de 4 caracteres permanece (PR3-03) |
| P3-03 | Hash exposto | ✅ Resolvido | `to_dict` sem senha; `password` ausente na resposta do login |
| P3-04 | Sem autenticação; auto-admin | ⚠️ Parcial | Autenticação real; auto-admin retorna **403**; `DELETE /users` sem token retorna **401**. Falta autorização por objeto (PR3-01) |
| P3-05 | Lógica nas rotas | ✅ Resolvido | services/controllers/schemas |
| P3-06 | N+1 | ✅ Resolvido | `GET /tasks`: 17 → **4** queries; `/reports/summary`: 19 → **9** |
| P3-07 | Duplicação da regra de atraso | ✅ Resolvido | `Task.is_overdue` / `overdue_condition` |
| P3-08 | Erros e validação | ⚠️ Parcial | Handler central; `priority=abc` retorna **400**. Restam lacunas que geram 500 (PR3-02) |
| P3-09 | APIs depreciadas | ✅ Resolvido | `db.session.get`; helper `utcnow()` com timezone; nenhum aviso emitido em execução |
| P3-10 | Imports e dependências sem uso | ✅ Resolvido nos pontos citados | `requirements.txt` enxuto |
| P3-11 | Magic numbers | ✅ Resolvido | `utils/constants.py` usado pelas camadas |
| P3-12 | Condicionais verbosas e `print` | ✅ Resolvido | `logging`; métodos simplificados (`seed.py` mantém `print` como script CLI) |

### 5.4 Problemas identificados

---

### PR3-01 — Autorização limitada a "estar autenticado": qualquer usuário altera e exclui tarefas e categorias de todos

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/category_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/routes/report_routes.py`, `task-manager-api/services/task_service.py`

**Localização:** `task_routes.py` linhas 27–36; `category_routes.py` linhas 15–30; `user_routes.py` linhas 9–24 e 39–42; `report_routes.py` linhas 15–18; `task_service.py` linhas 117–159

**Evidência:**

```python
# routes/task_routes.py
27 | @task_bp.put('/tasks/<int:task_id>')
28 | @auth_required
29 | def update_task(task_id):
...
33 | @task_bp.delete('/tasks/<int:task_id>')
34 | @auth_required
35 | def delete_task(task_id):
```

```python
# services/task_service.py — nenhuma informação sobre quem executa a ação
117 |     def update(self, task_id, data):
...
155 |     def delete(self, task_id):
156 |         task = self.get(task_id)
157 |         db.session.delete(task)
```

```python
# routes/user_routes.py — cadastro público
21 | @user_bp.post('/users')
22 | @optional_auth  # cadastro público; apenas admin autenticado atribui role diferente de "user"
```

**Descrição técnica:**
A refatoração corrigiu a autenticação, mas quase todas as rotas usam apenas `@auth_required`, sem verificar **posse** nem **papel**. Os serviços de tarefa e categoria nem recebem o usuário atual. Como o cadastro é público, qualquer pessoa pode criar uma conta `user` e então:

- alterar ou excluir **qualquer tarefa** (`PUT/DELETE /tasks/<id>`), inclusive reatribuí-la;
- criar, alterar e excluir **categorias globais** (`/categories`);
- listar todos os usuários com e-mail (`GET /users`), ver qualquer usuário com suas tarefas (`GET /users/<id>`) e o relatório individual de qualquer um (`GET /reports/user/<id>`).

O contraste está no próprio código: `UserService.update` (linhas 77–81 de `user_service.py`) **já implementa** a checagem "o próprio usuário ou admin", o que mostra que o padrão é conhecido mas não foi aplicado às demais entidades.

*Verificado em execução:* um usuário recém-cadastrado (`role: user`) obteve **200** em `PUT /tasks/1` e `DELETE /tasks/2` (tarefas de outros usuários) e em `DELETE /categories/1`. `GET /users` devolveu os e-mails de todos, e `GET /reports/user/1` devolveu o e-mail do admin.

**Princípio ou boa prática violada:**
OWASP A01:2021 (Broken Access Control, BOLA/IDOR e Broken Function Level Authorization); menor privilégio.

**Impacto:**
Qualquer pessoa da internet consegue apagar ou adulterar todo o conteúdo do sistema (tarefas e categorias) e coletar dados pessoais de todos os usuários.

**Justificativa da severidade:**
Mesmo critério da linha de base: controle de acesso ausente sem exposição de credenciais = **HIGH**. A abrangência é total (todas as entidades) e o cadastro é público, mas senhas e tokens continuam protegidos, então não é CRITICAL.

**Direcionamento de melhoria:**
Propagar o ator (`current_user()`) para os serviços e aplicar política por entidade: tarefa só pelo responsável, criador ou admin; categorias e listagens de usuários só por admin ou manager; relatório individual só pelo próprio usuário ou admin. Centralizar essas regras em um módulo de políticas reutilizável.

---

### PR3-02 — Validação incompleta em tarefas e categorias gera erros 500 e aceita dados inválidos

**Severidade:** MEDIUM

**Categoria:** Qualidade de Código / Integridade de Dados

**Arquivo:** `task-manager-api/services/task_service.py`, `task-manager-api/models/task.py`, `task-manager-api/services/category_service.py`, `task-manager-api/schemas/category_schema.py`

**Localização:** `task_service.py` linhas 95–108 e 125–126; `models/task.py` linhas 46–48; `category_service.py` linhas 36–45; `category_schema.py` linhas 15–24

**Evidência:**

```python
# services/task_service.py — description e tags passam sem validação
97  |             description=data.get('description', ''),
...
106 |         tags = data.get('tags')
107 |         if tags:
108 |             task.set_tags(tags)
```

```python
# models/task.py
46 |     def set_tags(self, tags):
47 |         """Aceita lista (gravada separada por vírgula) ou texto já formatado."""
48 |         self.tags = ','.join(tags) if isinstance(tags, list) else tags
```

```python
# services/category_service.py — update não valida name
41 |         for field in ('name', 'description', 'color'):
42 |             if field in data:
43 |                 setattr(category, field, data[field])
```

**Descrição técnica:**
A camada `schemas/` valida título, status, prioridade e data, mas outros campos chegam crus ao ORM:

- `tags` com itens não textuais quebra o `','.join` (`TypeError`);
- `description` não tem checagem de tipo, e um objeto JSON quebra o bind do SQLite;
- na atualização de categoria, `name` não é validado (`null` viola `NOT NULL`, e `commit_or_raise` converte a falha em 500);
- na criação de categoria, `name` só precisa ser "truthy", então aceita número ou texto acima do limite da coluna (`String(100)`, não imposto pelo SQLite).

*Verificado em execução:*
- `POST /tasks` com `"tags": [1, 2]` retornou **500** (`TypeError: sequence item 0: expected str instance, int found`).
- `"description": {"a": 1}` retornou **500** (`ProgrammingError: type 'dict' is not supported`).
- `PUT /categories/2` com `"name": null` retornou **500** `{"error": "Erro ao atualizar"}` (`IntegrityError: NOT NULL constraint failed`).
- `POST /categories` com `"name": 123` retornou **201**.

**Princípio ou boa prática violada:**
Validação completa na fronteira (todos os campos, tipo e tamanho); erros do cliente respondidos com 4xx.

**Impacto:**
Erros do cliente aparecem como falhas do servidor (alertas falsos, depuração difícil), e dados malformados são persistidos, como uma categoria com nome numérico.

**Justificativa da severidade:**
"Validações ausentes nas rotas" é o exemplo de MEDIUM no README. As falhas são contidas pelo handler central (não derrubam a aplicação nem vazam detalhes).

**Direcionamento de melhoria:**
Completar os schemas: `description` (texto ou nulo, com limite), `tags` (lista de strings ou texto), `name` de categoria (texto não vazio ≤ 100) tanto na criação quanto na atualização, aplicando as mesmas funções `check_*` nos dois caminhos.

---

### PR3-03 — Política de senha fraca (4 caracteres) e credenciais de exemplo triviais, incluindo a do administrador

**Severidade:** MEDIUM

**Categoria:** Segurança

**Arquivo:** `task-manager-api/utils/constants.py`, `task-manager-api/schemas/user_schema.py`, `task-manager-api/seed.py`, `task-manager-api/README.md`

**Localização:** `constants.py` linha 26; `user_schema.py` linhas 32–35 e 51; `seed.py` linhas 21–40; `README.md` linha 35

**Evidência:**

```python
# utils/constants.py
26 | MIN_PASSWORD_LENGTH = 4
```

```python
# seed.py
24 |         u1.set_password('1234')
25 |         u1.role = 'admin'
```

```markdown
<!-- README.md -->
35 | Usuários do seed: `joao@email.com` / `1234` (admin), `maria@email.com` / `abcd` (user), `pedro@email.com` / `pass` (manager).
```

**Descrição técnica:**
O mínimo de 4 caracteres, herdado do original, foi mantido como constante, e não há outra regra nem limitação de tentativas no login (`UserService.authenticate`). O seed cria um admin com a senha `1234`, documentada no README. Diferente do projeto 1, o seed **não** roda automaticamente no boot (é executado manualmente por `python seed.py`), mas é o passo de instalação indicado no README (linhas 8–11), e o script apaga e recria todos os usuários.

**Princípio ou boa prática violada:**
OWASP ASVS V2.1 (mínimo de 8 caracteres) e V2.2 (anti-automação); CWE-1392 (credenciais padrão).

**Impacto:**
Força bruta online viável contra contas comuns. Qualquer ambiente instalado seguindo o README tem um admin com senha pública até que alguém a troque, o que é possível pelo `PUT /users/<id>`.

**Justificativa da severidade:**
**MEDIUM**, mesmo enquadramento de PR1-05 (validação ausente com efeito de segurança). Ficou abaixo de PR1-02 (HIGH) porque aqui o seed é manual e a senha do admin pode ser alterada pela própria API.

**Direcionamento de melhoria:**
Elevar `MIN_PASSWORD_LENGTH` (≥ 8), adicionar limitação de tentativas no login e fazer o seed gerar ou solicitar a senha do admin em vez de usar um valor fixo documentado.

---

### PR3-04 — Enumeração de contas pelo tempo de resposta do login

**Severidade:** LOW

**Categoria:** Segurança

**Arquivo:** `task-manager-api/services/user_service.py`

**Localização:** linhas 120–128 (e 61–62, cadastro)

**Evidência:**

```python
120 |     def authenticate(self, data):
121 |         email, password = validate_login(data)
122 |         user = User.query.filter_by(email=email).first()
123 |         if user is None:
124 |             raise UnauthorizedError(INVALID_CREDENTIALS)
...
127 |         if not user.check_password(password):
```

**Descrição técnica:**
Para e-mail inexistente, o método retorna 401 antes de qualquer cálculo de hash. Para e-mail existente, executa `check_password_hash` (scrypt, deliberadamente lento). A mensagem é a mesma, mas o tempo revela se a conta existe.

*Verificado em execução:* média de 5 tentativas: **1,1 ms** (inexistente) contra **109,9 ms** (`joao@email.com`).

**Princípio ou boa prática violada:**
CWE-208 (Observable Timing Discrepancy).

**Impacto:**
Facilita montar listas de contas válidas para força bruta (PR3-03).

**Justificativa da severidade:**
**LOW**, mesmo critério de PR1-06: o cadastro já revela a existência do e-mail com **409 "Email já cadastrado"** (linhas 61–62), e usuários autenticados listam todos os e-mails (PR3-01).

**Direcionamento de melhoria:**
Executar uma verificação "dummy" de hash quando o usuário não existe.

---

### PR3-05 — Busca textual não escapa curingas do `LIKE`

**Severidade:** LOW

**Categoria:** Qualidade de Código

**Arquivo:** `task-manager-api/services/task_service.py`

**Localização:** linhas 54–55

**Evidência:**

```python
54 |         if text:
55 |             query = query.filter(db.or_(Task.title.like(f'%{text}%'), Task.description.like(f'%{text}%')))
```

**Descrição técnica:**
O termo de busca é interpolado no padrão `LIKE` sem escapar `%` e `_`. A consulta é parametrizada, então não há injeção, mas os caracteres especiais do usuário viram curingas. Curiosamente, o próprio seed contém a tarefa *"Corrigir bug no filtro de busca — Filtro não funciona com caracteres especiais"* (`seed.py` linha 74).

*Verificado em execução:* `GET /tasks/search?q=%` retornou **9 de 9** tarefas, embora apenas uma contenha o caractere "%" (*"Cobertura mínima de 80%"*).

**Princípio ou boa prática violada:**
Escapar metacaracteres em padrões de busca (ex.: `contains(..., autoescape=True)` do SQLAlchemy).

**Impacto:**
Resultados incorretos para buscas com `%` ou `_`, e buscas curtas como `%` ou `_` forçam a varredura completa da tabela.

**Justificativa da severidade:**
**LOW**: defeito funcional localizado, sem impacto de segurança.

**Direcionamento de melhoria:**
Usar `Task.title.contains(text, autoescape=True)` (idem para `description`) ou escapar manualmente com `ESCAPE`.

---

### PR3-06 — Unicidade de e-mail sensível a maiúsculas/minúsculas

**Severidade:** LOW

**Categoria:** Integridade de Dados

**Arquivo:** `task-manager-api/services/user_service.py`, `task-manager-api/utils/helpers.py`, `task-manager-api/models/user.py`

**Localização:** `user_service.py` linhas 61–62 e 87–90; `helpers.py` linhas 7 e 15–16; `models/user.py` linha 19

**Evidência:**

```python
# services/user_service.py
61 |         if User.query.filter_by(email=payload['email']).first():
62 |             raise ConflictError(EMAIL_TAKEN)
```

```python
# models/user.py
19 |     email = db.Column(db.String(150), unique=True, nullable=False)
```

**Descrição técnica:**
O e-mail é validado por regex mas não normalizado. Tanto a checagem no serviço quanto o `UNIQUE` do banco comparam o texto exato, então `JOAO@email.com` e `joao@email.com` podem coexistir.

*Verificado em execução:* `POST /users` com `JOAO@email.com` retornou **201** com `joao@email.com` já cadastrado.

**Princípio ou boa prática violada:**
Normalização de identificadores.

**Impacto:**
Contas duplicadas para a mesma pessoa e possibilidade de criar contas visualmente parecidas com a de outro usuário.

**Justificativa da severidade:**
**LOW**, mesmo critério de PR1-07: o login exige o texto exato, então não há sequestro de conta. O efeito é de consistência de dados.

**Direcionamento de melhoria:**
Normalizar (`strip().lower()`) em `check_email`, aplicar o mesmo no login e migrar os dados existentes.

---

### PR3-07 — Papel `manager` aceito e atribuído, mas sem nenhum efeito no sistema

**Severidade:** LOW

**Categoria:** Manutenibilidade / Modelo de domínio

**Arquivo:** `task-manager-api/utils/constants.py`, `task-manager-api/seed.py`, `task-manager-api/middlewares/auth.py`

**Localização:** `constants.py` linhas 13–14; `seed.py` linha 39; `middlewares/auth.py` linhas 53–60

**Evidência:**

```python
# utils/constants.py
13 | ROLE_MANAGER = 'manager'
14 | VALID_ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)
```

```python
# middlewares/auth.py — a única distinção de papel existente é admin
53 | def admin_required(view):
...
57 |         if not current_user().is_admin():
```

**Descrição técnica:**
`manager` é um valor válido (pode ser atribuído por admin e é usado no seed), mas nenhuma regra o referencia: um `grep` por `ROLE_MANAGER`/`'manager'` retorna apenas a definição e o seed. Na prática, um manager tem exatamente as permissões de um `user`. Isso fica relevante diante de PR3-01, porque o papel que naturalmente carregaria permissões intermediárias (ex.: gerir categorias) não está conectado a nada.

**Princípio ou boa prática violada:**
Modelo de domínio coerente (valores sem semântica induzem a erro); YAGNI.

**Impacto:**
Operadores podem atribuir `manager` esperando privilégios que não existem, e quem lê o código não sabe se a ausência é intencional.

**Justificativa da severidade:**
**LOW**: não há falha funcional nem de segurança direta. É um problema de clareza do modelo.

**Direcionamento de melhoria:**
Definir as permissões de `manager` na política de autorização (ver PR3-01) ou removê-lo dos papéis válidos.

---

### 5.5 Resumo quantitativo — task-manager-api

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 0 | — |
| HIGH | 1 | PR3-01 |
| MEDIUM | 2 | PR3-02, PR3-03 |
| LOW | 4 | PR3-04, PR3-05, PR3-06, PR3-07 |
| **Total** | **7** | Mínimo **atendido** |

**APIs depreciadas:** nenhuma no estado atual (a linha de base P3-09 foi resolvida). A execução com avisos habilitados não emitiu `DeprecationWarning` nem `LegacyAPIWarning`.

---

## 6. Consolidado da análise

### 6.1 Problemas atuais (pós-refatoração)

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Mínimo atendido? |
|---|---:|---:|---:|---:|---:|:---:|
| code-smells-project | 0 | 2 | 3 | 5 | **10** | ✅ |
| ecommerce-api-legacy | 0 | 2 | 2 | 2 | **6** | ✅ |
| task-manager-api | 0 | 1 | 2 | 4 | **7** | ✅ |
| **Total** | **0** | **5** | **7** | **11** | **23** | |

### 6.2 Comparação com a linha de base

| Projeto | Linha de base (C/H/M/L) | Achados originais resolvidos | Parciais | Atual (C/H/M/L) |
|---|---|---:|---:|---|
| code-smells-project | 4 / 2 / 4 / 3 = 13 | 13 | 0 | 0 / 2 / 3 / 5 = 10 |
| ecommerce-api-legacy | 4 / 3 / 4 / 3 = 14 | 11 | 3 | 0 / 2 / 2 / 2 = 6 |
| task-manager-api | 2 / 3 / 4 / 3 = 12 | 10 | 2 | 0 / 1 / 2 / 4 = 7 |
| **Total** | **10 / 8 / 12 / 9 = 39** | **34** | **5** | **0 / 5 / 7 / 11 = 23** |

Os 23 achados atuais **não são os 39 originais reduzidos**: a maioria é de natureza diferente e só ficou visível (ou passou a existir) depois que as camadas foram separadas. São eles: autorização por objeto, regras de ciclo de vida, efeitos colaterais da correção do N+1, idempotência do bootstrap e dependências. Os 5 "parciais" da linha de base correspondem, em parte, a achados atuais (P3-04 → PR3-01, P3-08 → PR3-02, P2-09 → PR2-03, P2-13 → PR2-01/PR2-05) ou a escolhas de compatibilidade documentadas (P2-12).

### 6.3 Padrões recorrentes no código refatorado (insumo para a Skill)

| Padrão | PR1 | PR2 | PR3 | Sinal de detecção |
|---|:---:|:---:|:---:|---|
| Autenticação sem autorização por objeto/papel (IDOR/BOLA) | PR1-01 | PR2-01 | PR3-01 | Rotas que recebem `<id>` ou `usuario_id` no corpo sem comparar com o usuário autenticado; serviços que não recebem o ator |
| Credencial padrão em seed/bootstrap | PR1-02 | — | PR3-03 | Senha literal em seed + execução incondicional ou instrução de instalação |
| Política de senha fraca / sem anti-força bruta | PR1-05 | — | PR3-03 | Ausência de comprimento mínimo ou mínimo < 8; login sem contador de falhas |
| Enumeração por tempo de resposta | PR1-06 | — | PR3-04 | `if user is None: raise` antes da verificação de hash |
| E-mail sem normalização/unicidade | PR1-07 | — | PR3-06 | Comparação exata de e-mail; ausência de `lower()` |
| Bootstrap não idempotente / config essencial sem fail-fast | — | PR2-02 | — | `seed()` incondicional no startup; padrão `:memory:` sem checagem em produção |
| Validação parcial (campos crus no ORM) | — | — | PR3-02 | Campos do payload repassados sem `check_*`; `setattr` em laço sobre o payload |
| Regras de ciclo de vida ausentes | PR1-03 | — | — | Atualização de status sem consultar o status atual; log descrevendo ação não executada |
| Coleções sem paginação / `IN` proporcional ao volume | PR1-04 | — | — | `", ".join("?" for _ in ...)` sobre resultado não paginado |
| Contrato de erro inconsistente | — | PR2-03 | — | `res.send(string)` no handler de erro com sucesso em `res.json` |
| Dependências depreciadas | — | PR2-04 | — | Campo `deprecated` em lockfile em dependência não opcional |
| Vazamento de camada (driver no controller) | PR1-09 | — | — | `import sqlite3` / exceções de driver em `controllers/` |

---

## 7. Considerações finais

A refatoração foi **efetiva no que a linha de base apontava**. Dos 39 achados originais, 34 foram resolvidos, e todos os CRITICAL (10) foram eliminados, o que foi comprovado repetindo os exploits:

- o SQL Injection do login devolve 401;
- os endpoints `/admin/*` não existem mais;
- segredos saem do código e do `/health`;
- senhas usam hash com salt;
- o cartão aparece mascarado no log;
- o payload que derrubava o Node é rejeitado com 400;
- o N+1 do projeto 3 caiu de 17 para 4 queries.

Os três projetos agora têm camadas reais (routes → controllers → services → models/repositories), composition root com injeção de dependências, transações explícitas, configuração por ambiente e tratamento de erros centralizado. Não restou nenhum problema CRITICAL nem violação estrutural do padrão MVC no nível da linha de base.

Os problemas que permanecem são de **segunda ordem** e se concentram em três frentes:

1. **Autorização.** A refatoração implementou *autenticação* corretamente nos três projetos, mas não *autorização por objeto*. É o achado HIGH comum aos três (PR1-01, PR2-01, PR3-01) e o mais importante a tratar.
2. **Ciclo de vida e operação.** Bootstrap não idempotente e banco volátil em produção (PR2-02), credencial administrativa provisionada automaticamente (PR1-02), regras de estado de pedido ausentes (PR1-03) e uma correção de N+1 que introduziu um limite de escala (PR1-04).
3. **Endurecimento e consistência.** Política de senha, enumeração de contas, normalização de e-mail, validação de campos secundários, contrato de erro e dependências depreciadas.

Para a Skill, a principal lição é que o catálogo de anti-patterns deve tratar **"existe verificação de autorização além da autenticação?"** como um sinal de detecção próprio. Uma auditoria que só verifica a presença de decorators/middlewares de autenticação teria considerado os três projetos refatorados como seguros. Também vale incluir verificações de **idempotência de seed/bootstrap** e de **efeitos colaterais de otimizações** (como o `IN` ilimitado), que aparecem justamente depois de uma refatoração bem-sucedida.

---

## 8. Checklist de conformidade

### Requisitos do README do curso — "1. Análise Manual dos Projetos"

- [x] `code-smells-project/` analisado: 10 problemas (0 C / 2 H / 3 M / 5 L)
- [x] `ecommerce-api-legacy/` analisado: 6 problemas (0 C / 2 H / 2 M / 2 L)
- [x] `task-manager-api/` analisado: 7 problemas (0 C / 1 H / 2 M / 4 L)
- [x] Mínimo de 5 problemas por projeto
- [x] ≥ 1 CRITICAL ou HIGH por projeto (2 / 2 / 1)
- [x] ≥ 2 MEDIUM por projeto (3 / 2 / 2)
- [x] ≥ 2 LOW por projeto (5 / 2 / 4)
- [x] Classificação conforme a escala do curso (§2.3), com justificativa individual
- [x] Justificativa de relevância (campos "Impacto" e "Justificativa da severidade")
- [x] APIs/dependências depreciadas investigadas nos três projetos (encontradas apenas no projeto 2, PR2-04)
- [~] Local da documentação: o curso pede a seção no `README.md`. Por instrução desta etapa, a análise foi registrada em arquivo próprio e o `README.md` não foi alterado (§1.1)

### Requisitos desta etapa

- [x] README do curso relido integralmente antes da análise e requisitos apresentados; ambiguidades registradas (§1.1)
- [x] Nomes e diretórios dos projetos confirmados
- [x] Caracterização técnica e visão da arquitetura de cada projeto
- [x] Cada problema com arquivo, linhas, trecho, descrição técnica, princípio violado, impacto, justificativa de severidade e direcionamento de melhoria, no formato obrigatório
- [x] Números de linha retirados dos arquivos atuais (`cat -n`)
- [x] Evidências retiradas dos próprios projetos. Execução usada apenas como confirmação, em cópias fora do repositório
- [x] Hipótese não comprovada descartada (corrida no checkout concorrente, §2.2)
- [x] Sem problemas duplicados. Padrões semelhantes em projetos diferentes estão documentados por projeto, com severidade consistente
- [x] Recomendações restritas a "Direcionamento de melhoria"
- [x] Nenhum arquivo-fonte modificado, nenhuma refatoração executada, Skill não criada nem alterada
- [x] `README.md` original intacto, e `readme_manual.md` (linha de base) não alterado
- [x] Nenhum arquivo existente removido, renomeado ou reorganizado. Integridade comprovada comparando os hashes SHA-256 dos 160 arquivos antes e depois da análise: os únicos arquivos novos são este documento e nenhum outro foi alterado
