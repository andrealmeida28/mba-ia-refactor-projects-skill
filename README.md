# Análise Manual dos Projetos

> Documento da etapa **"1. Análise Manual dos Projetos"** do desafio *Criação de Skills — Refatoração Arquitetural Automatizada* (MBA em IA — Full Cycle).
> Data da análise: 2026-12-05. Base analisada: commit `6d1ce62` (`chore: initial commit with refactor challenge boilerplate`), sem nenhuma modificação nos projetos.

---

## 1. Objetivo

O desafio pede a construção de uma Skill (`refactor-arch`) que analise, audite e refatore projetos legados para o padrão MVC, de forma agnóstica de tecnologia. Antes de construí-la, o README do curso exige que o aluno **entenda os problemas que a Skill vai resolver**, analisando manualmente os três projetos fornecidos:

| Projeto | Stack declarada no README | Domínio |
|---|---|---|
| `code-smells-project/` | Python/Flask | API de E-commerce |
| `ecommerce-api-legacy/` | Node.js/Express | LMS API com fluxo de checkout |
| `task-manager-api/` | Python/Flask | API de Task Manager (parcialmente organizada em camadas) |

Para cada projeto, o requisito é identificar e documentar **no mínimo 5 problemas**, sendo **≥ 1 CRITICAL ou HIGH**, **≥ 2 MEDIUM** e **≥ 2 LOW**, com classificação de severidade e justificativa de relevância.

Este documento é a referência de comparação para as próximas fases: o catálogo de anti-patterns da Skill deve conseguir detectar estes achados, e a Fase 2 da Skill deverá encontrar no mínimo 5 deles em cada projeto.

### Nota sobre o local da documentação

O README original (linha 141) orienta documentar os achados "na seção 'Análise Manual' do seu `README.md`". Por instrução explícita desta etapa, os achados foram registrados neste arquivo separado (`readme_manual.md`) e o `README.md` original **não foi alterado**. O conteúdo aqui pode ser incorporado à seção "Análise Manual" do README na entrega final.

---

## 2. Metodologia

### 2.1 Fontes de requisitos

1. Leitura integral do `README.md` original, em especial: *Definição de Severidades* (linhas 21–28), *Requisitos → 1. Análise Manual dos Projetos* (linhas 125–145) e *README.md deve conter → A) Seção "Análise Manual"* (linhas 356–360).
2. Leitura do `README.md` de cada projeto, para entender como cada aplicação deve ser executada.

### 2.2 Investigação do código

Para cada projeto:

1. **Leitura integral de todos os arquivos-fonte**: 4 arquivos `.py` no projeto 1, 3 arquivos `.js` no projeto 2 (mais `package.json` e `api.http`) e 16 arquivos `.py` no projeto 3.
2. **Mapeamento da aplicação**: stack, ponto de entrada, persistência, fluxos principais e responsabilidades de cada módulo.
3. **Investigação arquitetural** com os eixos SOLID, separação de responsabilidades (MVC), acoplamento/coesão, duplicação, tratamento de erros, segurança, performance (N+1) e uso de APIs depreciadas.
4. **Verificação dinâmica, sem risco aos projetos.** Os projetos foram **copiados para um diretório temporário fora do repositório** (scratchpad), com ambiente virtual e dependências próprias. Nessas cópias foram executadas requisições pelo test client do Flask e por `curl` contra o servidor Node, para confirmar os comportamentos descritos nos achados. Nenhum banco `.db`, `node_modules` ou outro artefato foi criado dentro do repositório. Ambiente: Python 3.14.5, Flask 3.1.1, Flask-SQLAlchemy 3.1.1 / SQLAlchemy 2.1.10, Node.js 24.16.0, Express 4.22.1, sqlite3 5.1.7.
5. **Conferência de linhas**: todas as referências de linha foram retiradas dos arquivos atuais (`cat -n`) e reconferidas antes da entrega.

As evidências de cada problema vêm **exclusivamente do código dos projetos**. Os testes dinâmicos servem apenas para confirmar a leitura e são citados como "Verificado em execução" quando aplicável.

### 2.3 Critérios de severidade (README original, linhas 21–28)

| Severidade | Definição do curso |
|---|---|
| **CRITICAL** | Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex.: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex.: God Class com banco, lógica complexa e roteamento no mesmo arquivo). |
| **HIGH** | Fortes violações de MVC/SOLID que dificultam muito a manutenção e os testes (ex.: lógica de negócio pesada em Controllers, forte acoplamento sem Injeção de Dependência, estado global mutável em toda a aplicação). |
| **MEDIUM** | Padronização, duplicação de código ou performance moderada (ex.: queries N+1, uso inadequado de middlewares, validações ausentes nas rotas). |
| **LOW** | Legibilidade, nomenclatura ruim, magic numbers. |

**Regras de aplicação adotadas:**

- A severidade foi atribuída pelo **impacto concreto observado** e enquadrada na definição do curso mais próxima. Quando um problema poderia caber em duas faixas, a escolha foi justificada explicitamente.
- O mesmo tipo de problema pode receber severidades diferentes em projetos diferentes, conforme a abrangência e a consequência no contexto. Exemplo: estado global no projeto 1 (conexão usada por toda a aplicação, HIGH) e no projeto 2 (cache usado em um único ponto, MEDIUM).
- Problemas de natureza distinta que ocorrem no mesmo trecho (ex.: hash fraco × exposição do hash) foram documentados separadamente, por exigirem correções diferentes. Ocorrências do mesmo problema em vários arquivos foram agrupadas em um único achado, para não haver duplicação.
- Recomendações aparecem apenas no campo "Direcionamento de melhoria" e não são apresentadas como problemas.

### 2.4 Convenção de identificadores

`P1-xx` = code-smells-project · `P2-xx` = ecommerce-api-legacy · `P3-xx` = task-manager-api. Dentro de cada projeto, os achados estão ordenados por severidade (CRITICAL → LOW).

Nos trechos de evidência, o número à esquerda de `|` é o número da linha no arquivo original.

---

## 3. Projeto 1 — code-smells-project

### 3.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | Python (sem versão fixada; executado com 3.14.5) |
| Framework | Flask 3.1.1 (`requirements.txt:1`) |
| Bibliotecas | flask-cors 5.0.1 (`requirements.txt:2`), `sqlite3` da biblioteca padrão |
| Persistência | SQLite em arquivo `loja.db`, SQL escrito à mão, sem ORM |
| Ponto de entrada | `app.py` (`app.run(...)`, linha 88) |
| Arquivos-fonte | 4 arquivos: `app.py` (88 linhas), `controllers.py` (292), `models.py` (314), `database.py` (86), cerca de 780 linhas no total |
| Tabelas | `produtos`, `usuarios`, `pedidos`, `itens_pedido` |
| Domínios | Produtos (CRUD + busca), Usuários (CRUD + login), Pedidos (criação, listagem, status), Relatório de vendas, Health check, Admin |

### 3.2 Visão geral da arquitetura encontrada

A aplicação tem uma separação **nominal** em `app.py` (rotas), `controllers.py` e `models.py`, mas as responsabilidades estão misturadas:

- **`app.py`** registra as 17 rotas via `add_url_rule` e também implementa dois endpoints administrativos com acesso direto ao banco (`/admin/reset-db`, `/admin/query`), além da configuração hardcoded.
- **`controllers.py`** faz parsing de requisição, validação, regras de negócio (categorias válidas, status válidos), "notificações" simuladas com `print` e, no `health_check`, acesso direto ao banco.
- **`models.py`** é um módulo procedural com 17 funções para 4 domínios. Cada função mistura SQL concatenado, mapeamento linha→dicionário (serialização) e regras de negócio, como o cálculo de desconto e a baixa de estoque.
- **`database.py`** guarda uma conexão SQLite global e mutável e, dentro de `get_db()`, também cria o schema e popula os dados iniciais (seed).

Fluxo típico: `request → app.py (rota) → controllers.<função> → models.<função> → database.get_db() (conexão global) → SQL concatenado`. Não há injeção de dependência, autenticação, middleware de erro nem camada de serviço.

### 3.3 Problemas identificados

---

### P1-01 — SQL Injection generalizado por concatenação de strings

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `code-smells-project/models.py`

**Localização:** linhas 28, 47–50, 57–61, 68, 92, 109–111, 126–129, 140, 148–151, 155, 157–166, 174, 188, 192, 220, 224, 279–281, 289–299

**Evidência:**

```python
105 | def login_usuario(email, senha):
...
109 |     cursor.execute(
110 |         "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
111 |     )
```

```python
289 |     query = "SELECT * FROM produtos WHERE 1=1"
290 |     if termo:
291 |         query += " AND (nome LIKE '%" + termo + "%' OR descricao LIKE '%" + termo + "%')"
292 |     if categoria:
293 |         query += " AND categoria = '" + categoria + "'"
```

```python
47 |     cursor.execute(
48 |         "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES ('" +
49 |         nome + "', '" + descricao + "', " + str(preco) + ", " + str(estoque) + ", '" + categoria + "')"
50 |     )
```

**Descrição técnica:**
Todas as queries de `models.py` são montadas concatenando valores vindos da requisição HTTP (`email`, `senha`, `termo`, `categoria`, `nome`, `descricao`, `novo_status` etc.) diretamente no texto SQL. O driver `sqlite3` aceita parâmetros (`?`), e o próprio projeto os usa no seed (`database.py:70-73`), mas o recurso foi ignorado em toda a camada de dados. Os pontos mais graves são o login (linha 110) e a busca (linhas 291–293), que recebem texto livre do cliente. Nos parâmetros de URL `<int:id>` o conversor do Flask reduz a exploração, mas o padrão inseguro é o mesmo. Em `criar_pedido`, os campos `produto_id` e `quantidade` vêm do corpo JSON sem conversão de tipo (linhas 140, 155–166).

*Verificado em execução (cópia temporária):* `POST /login` com `{"email": "admin@loja.com' --", "senha": "x"}` retornou **200** e os dados do usuário `Admin` (`tipo: admin`), ou seja, autenticação contornada sem conhecer a senha.

**Princípio ou boa prática violada:**
OWASP Top 10 A03:2021 (Injection), uso obrigatório de queries parametrizadas/prepared statements, e o princípio de nunca confiar em dados de entrada.

**Impacto:**
Bypass de autenticação, leitura de qualquer tabela (inclusive a de senhas, ver P1-04), alteração e exclusão de dados. Como a conexão é global e única (P1-06), qualquer injeção afeta o banco inteiro da aplicação.

**Justificativa da severidade:**
O README cita textualmente "SQL Injection" como exemplo de CRITICAL. A falha é explorável remotamente, sem autenticação, e foi confirmada em execução.

**Direcionamento de melhoria:**
Substituir toda concatenação por queries parametrizadas (`cursor.execute("... WHERE email = ?", (email,))`) ou adotar um ORM/query builder. Centralizar o acesso a dados em repositórios/models que só exponham métodos parametrizados.

---

### P1-02 — Endpoints administrativos sem autenticação, incluindo execução arbitrária de SQL

**Severidade:** CRITICAL

**Categoria:** Segurança / Arquitetura

**Arquivo:** `code-smells-project/app.py`

**Localização:** linhas 47–57 (`/admin/reset-db`) e 59–78 (`/admin/query`)

**Evidência:**

```python
59 | @app.route("/admin/query", methods=["POST"])
60 | def executar_query():
61 |     dados = request.get_json()
62 |     query = dados.get("sql", "")
...
66 |     db = get_db()
67 |     cursor = db.cursor()
68 |     try:
69 |         cursor.execute(query)
70 |         if query.strip().upper().startswith("SELECT"):
71 |             rows = cursor.fetchall()
...
75 |             db.commit()
```

```python
47 | @app.route("/admin/reset-db", methods=["POST"])
48 | def reset_database():
49 |     db = get_db()
50 |     cursor = db.cursor()
51 |     cursor.execute("DELETE FROM itens_pedido")
52 |     cursor.execute("DELETE FROM pedidos")
53 |     cursor.execute("DELETE FROM produtos")
54 |     cursor.execute("DELETE FROM usuarios")
```

**Descrição técnica:**
`/admin/query` recebe uma string SQL no corpo da requisição e a executa diretamente no banco, com `commit` para comandos que não sejam SELECT. `/admin/reset-db` apaga todas as tabelas. Nenhum dos dois exige autenticação ou autorização (a aplicação não tem nenhum mecanismo de autenticação; o login de P1-01 não emite sessão nem token). Além disso, esses endpoints ficam no arquivo de composição/rotas (`app.py`), acessando o banco diretamente sem passar por controller ou model.

*Verificado em execução:* `POST /admin/query` com `{"sql": "SELECT email, senha FROM usuarios"}` retornou **200** com `admin@loja.com / admin123`.

**Princípio ou boa prática violada:**
OWASP A01:2021 (Broken Access Control); princípio do menor privilégio; separação de camadas (rota acessando persistência diretamente).

**Impacto:**
Qualquer cliente com acesso à rede consegue ler, alterar ou destruir todos os dados com uma única requisição. Na prática, é um console SQL público.

**Justificativa da severidade:**
Expõe dados sensíveis e permite destruição total dos dados sem autenticação, o que corresponde à definição de CRITICAL do curso. É distinto de P1-01: aqui não há injeção, a execução de SQL arbitrário é a própria funcionalidade.

**Direcionamento de melhoria:**
Remover `/admin/query` (não existe uso legítimo para SQL arbitrário via HTTP). Restringir operações administrativas como reset a scripts/CLI de ambiente de desenvolvimento ou protegê-las por autenticação + autorização por papel. Mover o acesso a dados para models/controllers.

---

### P1-03 — Credenciais e configuração sensível hardcoded e expostas pela API

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `code-smells-project/app.py`, `code-smells-project/controllers.py`

**Localização:** `app.py` linhas 7–8 e 88; `controllers.py` linhas 285–289

**Evidência:**

```python
# app.py
7 | app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
8 | app.config["DEBUG"] = True
...
88 |     app.run(host="0.0.0.0", port=5000, debug=True)
```

```python
# controllers.py — health_check()
285 |             "versao": "1.0.0",
286 |             "ambiente": "producao",
287 |             "db_path": "loja.db",
288 |             "debug": True,
289 |             "secret_key": "minha-chave-super-secreta-123"
```

**Descrição técnica:**
A `SECRET_KEY` do Flask está fixa no código-fonte. A mesma chave é **devolvida em texto puro** pelo endpoint público `GET /health`, junto com o caminho do banco e o estado de debug. O servidor sobe com `debug=True` em `host="0.0.0.0"`, ou seja, exposto na rede com o modo de depuração do Werkzeug ativo. Não existe módulo de configuração nem leitura de variáveis de ambiente.

*Verificado em execução:* `GET /health` retornou `"secret_key": "minha-chave-super-secreta-123"`.

**Princípio ou boa prática violada:**
The Twelve-Factor App (III — Config); OWASP A05:2021 (Security Misconfiguration) e A02:2021 (Cryptographic Failures, segredo exposto).

**Impacto:**
Quem conhece a `SECRET_KEY` pode forjar cookies de sessão assinados pelo Flask. Debug exposto na rede revela stack traces e habilita o depurador interativo. Trocar a chave exige alterar e redistribuir o código. O segredo também fica no histórico do Git.

**Justificativa da severidade:**
"Credenciais hardcoded" é o exemplo literal de CRITICAL no README. Aqui o caso é agravado porque o segredo é ativamente publicado por um endpoint.

**Direcionamento de melhoria:**
Criar um módulo de configuração (ex.: `config/settings.py`) que leia `SECRET_KEY`, `DEBUG` e `DB_PATH` de variáveis de ambiente, com debug desligado por padrão. Remover do `/health` qualquer informação de configuração. Rotacionar a chave já exposta.

---

### P1-04 — Senhas armazenadas em texto puro e devolvidas pela API

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `code-smells-project/database.py`, `code-smells-project/models.py`, `code-smells-project/controllers.py`

**Localização:** `database.py` linhas 31 e 75–83; `models.py` linhas 72–87, 89–103, 109–111, 122–131; `controllers.py` linhas 128–134 e 136–144

**Evidência:**

```python
# database.py
31 |                 senha TEXT,
...
76 |                 ("Admin", "admin@loja.com", "admin123", "admin"),
```

```python
# models.py — get_todos_usuarios()
79 |         result.append({
80 |             "id": row["id"],
81 |             "nome": row["nome"],
82 |             "email": row["email"],
83 |             "senha": row["senha"],
```

```python
# models.py — criar_usuario()
126 |     cursor.execute(
127 |         "INSERT INTO usuarios (nome, email, senha, tipo) VALUES ('" +
128 |         nome + "', '" + email + "', '" + senha + "', '" + tipo + "')"
```

**Descrição técnica:**
As senhas são gravadas exatamente como recebidas (`criar_usuario`) e comparadas em texto puro no login (`login_usuario`, linha 110). As funções `get_todos_usuarios` (linha 83) e `get_usuario_por_id` (linha 99) incluem o campo `senha` no dicionário retornado, e os controllers `listar_usuarios` e `buscar_usuario` o serializam diretamente na resposta HTTP (`GET /usuarios`, `GET /usuarios/<id>`), também sem autenticação.

*Verificado em execução:* `GET /usuarios` retornou as senhas `['admin123', '123456', 'senha123']`.

**Princípio ou boa prática violada:**
OWASP A02:2021 (Cryptographic Failures) e A01 (exposição de dados); armazenamento de senhas com hash adaptativo e salt (bcrypt/argon2/PBKDF2); não expor campos sensíveis em DTOs de resposta.

**Impacto:**
Vazamento imediato de todas as credenciais por um GET público. Como usuários reutilizam senhas, o dano se estende a outros sistemas. Um vazamento do arquivo `loja.db` também expõe todas as senhas.

**Justificativa da severidade:**
Expõe dados sensíveis diretamente, o que corresponde à definição de CRITICAL. É distinto de P1-01 (o vetor aqui é armazenamento + serialização, não injeção).

**Direcionamento de melhoria:**
Armazenar apenas hash forte com salt (ex.: `werkzeug.security.generate_password_hash`, bcrypt ou argon2) e comparar via função de verificação. Criar uma serialização de saída do usuário que nunca inclua credenciais.

---

### P1-05 — Ausência de separação de responsabilidades entre camadas (regras de negócio, persistência e efeitos colaterais misturados)

**Severidade:** HIGH

**Categoria:** Arquitetura

**Arquivo:** `code-smells-project/models.py`, `code-smells-project/controllers.py`, `code-smells-project/app.py`

**Localização:** `models.py` linhas 1–314 (em especial 133–169 e 235–273); `controllers.py` linhas 24–62, 188–220, 237–255, 264–290; `app.py` linhas 47–78

**Evidência:**

```python
# models.py — regra comercial de desconto dentro da camada de dados
256 |     desconto = 0
257 |     if faturamento > 10000:
258 |         desconto = faturamento * 0.1
259 |     elif faturamento > 5000:
260 |         desconto = faturamento * 0.05
261 |     elif faturamento > 1000:
262 |         desconto = faturamento * 0.02
```

```python
# controllers.py — controller dispara "notificações" (efeitos colaterais de domínio)
208 |         print("ENVIANDO EMAIL: Pedido " + str(resultado["pedido_id"]) + " criado para usuario " + str(usuario_id))
209 |         print("ENVIANDO SMS: Seu pedido foi recebido!")
210 |         print("ENVIANDO PUSH: Novo pedido recebido pelo sistema")
```

```python
# controllers.py — controller acessando o banco diretamente
264 | def health_check():
265 |     try:
266 |         db = get_db()
267 |         cursor = db.cursor()
```

**Descrição técnica:**
`models.py` é um módulo único com 17 funções que atendem quatro domínios (produtos, usuários, pedidos, relatórios). Cada função mistura SQL, mapeamento de linha para dicionário e regras de negócio: desconto progressivo (256–262), validação de estoque e cálculo de total no fluxo de pedido (133–169). Os controllers, por sua vez, concentram validações de domínio (categorias válidas, linha 52; status válidos, linha 242), "notificações" de e-mail/SMS/push (208–210, 247–250) e acesso direto ao banco (266–274). `app.py` também acessa o banco diretamente (47–78). Não existe uma camada de serviço/domínio onde as regras possam ser testadas isoladamente.

Observação sobre a classificação: o exemplo do README (linhas 65–69) rotula este arquivo como "God Class" CRITICAL. Nesta análise ele foi classificado como **HIGH**, porque o critério CRITICAL do curso descreve um arquivo com "banco de dados, lógicas complexas **e roteamento**". Aqui o roteamento está em `app.py` e há uma camada nominal de controllers, então a separação está gravemente violada, mas não completamente ausente. O enquadramento mais preciso é "lógicas de negócio pesadas presas" em camadas erradas (definição de HIGH).

**Princípio ou boa prática violada:**
SRP (Single Responsibility Principle); separação Model/Controller do MVC; baixa coesão (um módulo para quatro domínios).

**Impacto:**
Regras de negócio não podem ser testadas sem banco e sem contexto HTTP. Mudar a política de desconto ou de notificação exige editar a camada de dados ou os controllers. Qualquer alteração em `models.py` afeta todos os domínios ao mesmo tempo.

**Justificativa da severidade:**
Corresponde à definição de HIGH do README: "lógicas de negócio pesadas presas dentro de Controllers" e forte violação de MVC/SOLID que "dificulta muito a manutenção e testes".

**Direcionamento de melhoria:**
Dividir por domínio (produto, usuário, pedido, relatório). Models/repositórios ficam apenas com persistência; controllers/services ficam com as regras (estoque, desconto, transições de status). Notificações passam para um serviço dedicado, e as rotas ficam como camada fina de HTTP.

---

### P1-06 — Conexão global mutável compartilhada entre threads e acoplamento sem injeção de dependência

**Severidade:** HIGH

**Categoria:** Arquitetura / Confiabilidade

**Arquivo:** `code-smells-project/database.py` (uso em `models.py`, `controllers.py`, `app.py`)

**Localização:** `database.py` linhas 4–11 e 7–86; `models.py` linha 1; `controllers.py` linha 3; `app.py` linha 4

**Evidência:**

```python
4 | db_connection = None
5 | db_path = "loja.db"
6 |
7 | def get_db():
8 |     global db_connection
9 |     if db_connection is None:
10 |         db_connection = sqlite3.connect(db_path, check_same_thread=False)
```

**Descrição técnica:**
Toda a aplicação compartilha **uma única conexão SQLite global**, criada sob demanda e mantida em variável de módulo. A flag `check_same_thread=False` desliga a proteção do driver contra uso concorrente da mesma conexão por várias threads, e o servidor de desenvolvimento do Flask atende requisições em threads. Commits e cursores de requisições diferentes compartilham então a mesma transação implícita. Além disso, `get_db()` tem efeitos colaterais ocultos: cria o schema (14–54) e popula o seed (56–84) na primeira chamada. Todos os módulos importam `get_db` diretamente, sem injeção, e o caminho do banco é constante (`db_path`, linha 5).

**Princípio ou boa prática violada:**
DIP (Dependency Inversion Principle); anti-pattern de estado global mutável; separação de inicialização/migração e acesso a dados; gerenciamento de conexão por requisição (padrão `flask.g` / app context).

**Impacto:**
Com requisições concorrentes, o `commit` de uma requisição pode persistir ou interferir em operações de outra, e o fluxo de `criar_pedido` (validar estoque e depois debitar) não é isolado. Testes não conseguem substituir o banco (não há ponto de injeção). Trocar o SGBD exige alterar todos os módulos.

**Justificativa da severidade:**
O README cita como HIGH "forte acoplamento sem Injeção de Dependência" e "uso de estado global mutável em toda a aplicação". Aqui a conexão global é usada por todos os módulos.

**Direcionamento de melhoria:**
Gerenciar a conexão por requisição (factory + `flask.g` + `teardown_appcontext`) ou usar um ORM com sessão por requisição. Injetar a dependência de dados em repositórios/models. Mover criação de schema e seed para um script/migração separado e ler o caminho do banco da configuração.

---

### P1-07 — Queries N+1 na listagem de pedidos e no fluxo de criação de pedido

**Severidade:** MEDIUM

**Categoria:** Performance

**Arquivo:** `code-smells-project/models.py`

**Localização:** linhas 203–233 (`get_todos_pedidos`), 171–201 (`get_pedidos_usuario`), 139–166 (`criar_pedido`)

**Evidência:**

```python
206 |     cursor.execute("SELECT * FROM pedidos")
207 |     rows = cursor.fetchall()
...
209 |     for row in rows:
...
219 |         cursor2 = db.cursor()
220 |         cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
221 |         itens = cursor2.fetchall()
222 |         for item in itens:
223 |             cursor3 = db.cursor()
224 |             cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
```

**Descrição técnica:**
Para listar pedidos, o código executa 1 query para os pedidos, mais 1 query de itens por pedido, mais 1 query de produto por item: **1 + P + I** queries, onde P é o número de pedidos e I o total de itens. O mesmo padrão se repete em `get_pedidos_usuario`. Em `criar_pedido`, cada item gera um SELECT na validação (140) e de novo outro SELECT (155) + INSERT (157) + UPDATE (163) na gravação, buscando o mesmo produto duas vezes.

**Princípio ou boa prática violada:**
Anti-pattern N+1 Select; uso de `JOIN`/consulta em lote (`WHERE id IN (...)`).

**Impacto:**
O tempo de resposta de `GET /pedidos` cresce linearmente com o volume de pedidos e itens. Com o banco em disco e a conexão única compartilhada (P1-06), isso degrada todas as requisições concorrentes.

**Justificativa da severidade:**
"Queries N+1 no banco de dados" é o exemplo literal de MEDIUM no README. O gargalo é moderado no volume atual e não compromete a corretude.

**Direcionamento de melhoria:**
Usar uma única query com `JOIN pedidos ↔ itens_pedido ↔ produtos` e agrupar em memória, ou carregar itens e produtos em lote com `IN`. Em `criar_pedido`, buscar os produtos uma única vez e reaproveitar os dados.

---

### P1-08 — Validação ausente nas regras de pedido permite quantidade negativa, usuário inexistente e tipos inválidos

**Severidade:** MEDIUM

**Categoria:** Qualidade de Código / Integridade de Dados

**Arquivo:** `code-smells-project/controllers.py`, `code-smells-project/models.py`

**Localização:** `controllers.py` linhas 195–203, 43–46, 169–171 e 239–245; `models.py` linhas 139–146 e 163–166

**Evidência:**

```python
# controllers.py — criar_pedido: só verifica presença
195 |         usuario_id = dados.get("usuario_id")
196 |         itens = dados.get("itens", [])
197 |
198 |         if not usuario_id:
199 |             return jsonify({"erro": "Usuario ID é obrigatório"}), 400
200 |         if not itens or len(itens) == 0:
```

```python
# models.py — criar_pedido: nenhuma checagem de quantidade > 0
144 |         if produto["estoque"] < item["quantidade"]:
145 |             return {"erro": "Estoque insuficiente para " + produto["nome"]}
146 |         total = total + (produto["preco"] * item["quantidade"])
...
163 |         cursor.execute(
164 |             "UPDATE produtos SET estoque = estoque - " + str(item["quantidade"]) +
```

**Descrição técnica:**
O fluxo de pedido não valida que `quantidade` seja um inteiro positivo nem que `usuario_id` exista. Uma quantidade negativa passa pela checagem de estoque (`estoque < -5` é falso), gera **total negativo** e, no `UPDATE`, **aumenta** o estoque. Outras rotas também não validam tipo nem existência: `preco < 0` (linha 43) lança `TypeError` se `preco` for string; `login` (169–170) e `atualizar_status_pedido` (239–240) chamam `dados.get` sem checar se o corpo é JSON; `atualizar_status_pedido` não verifica se o pedido existe e responde sucesso mesmo para IDs inexistentes.

*Verificado em execução:* `POST /pedidos` com `{"usuario_id": 999, "itens": [{"produto_id": 2, "quantidade": -5}]}` retornou **201** com `"total": -449.5`, e o estoque do produto 2 passou de **50 para 55**, para um usuário que não existe.

**Princípio ou boa prática violada:**
Validação de entrada na fronteira (fail fast); invariantes de domínio (quantidade > 0, referência a usuário existente).

**Impacto:**
Corrompe dados financeiros e de estoque e permite manipular faturamento (o relatório de vendas soma o `total`). Corpos malformados viram erros 500 em vez de 400.

**Justificativa da severidade:**
"Validações ausentes nas rotas" é o exemplo de MEDIUM no README. Não foi classificado acima porque não expõe dados nem compromete a arquitetura como um todo, mas a corrupção de dados de negócio é real e foi demonstrada.

**Direcionamento de melhoria:**
Validar o payload com schemas (ex.: marshmallow/pydantic): tipos, `quantidade ≥ 1`, existência de usuário e produto. Responder 400/404 apropriados e mover as invariantes de pedido para a camada de domínio.

---

### P1-09 — Tratamento de erros genérico que vaza detalhes internos ao cliente

**Severidade:** MEDIUM

**Categoria:** Qualidade de Código / Segurança

**Arquivo:** `code-smells-project/controllers.py`, `code-smells-project/app.py`

**Localização:** `controllers.py` linhas 10–12, 21–22, 60–62, 95–96, 108–109, 125–126, 133–134, 143–144, 164–165, 185–186, 218–220, 226–227, 234–235, 254–255, 261–262, 291–292; `app.py` linhas 77–78

**Evidência:**

```python
10 |     except Exception as e:
11 |         print("ERRO: " + str(e))
12 |         return jsonify({"erro": str(e)}), 500
```

**Descrição técnica:**
Todas as funções de controller repetem o mesmo bloco `try/except Exception` que devolve `str(e)` na resposta com status 500. Não há middleware/handler centralizado (`@app.errorhandler`). Assim, erros de cliente (JSON ausente, tipo errado) viram 500, e mensagens internas (SQL, sqlite, Werkzeug) chegam ao usuário.

*Verificado em execução:* `POST /login` com `Content-Type: text/plain` retornou **500** com a mensagem interna `"415 Unsupported Media Type: Did not attempt to load JSON data..."`.

**Princípio ou boa prática violada:**
Tratamento centralizado de erros; DRY; OWASP A05 (mensagens de erro verbosas expõem detalhes internos).

**Impacto:**
Mensagens de erro do banco ajudam a explorar P1-01. Clientes não distinguem erro deles de falha do servidor. São 16 cópias do mesmo bloco para manter.

**Justificativa da severidade:**
Padronização/duplicação e uso inadequado da camada de erro, o que se enquadra em MEDIUM no README. O vazamento é de mensagens técnicas, não de dados de negócio (esses estão em P1-03 e P1-04).

**Direcionamento de melhoria:**
Criar um error handler centralizado com exceções de domínio mapeadas para 400/404/409, registrar o detalhe técnico em log e devolver mensagem genérica no 500.

---

### P1-10 — Duplicação de código (mapeamento de linhas, consultas de pedidos e validações de produto)

**Severidade:** MEDIUM

**Categoria:** Manutenibilidade

**Arquivo:** `code-smells-project/models.py`, `code-smells-project/controllers.py`

**Localização:** `models.py` linhas 12–21, 31–40, 304–313 (produto); 79–86, 95–102 (usuário); 171–201 × 203–233 (pedidos); `controllers.py` linhas 26–50 × 66–90

**Evidência:**

```python
# models.py — idêntico em 12-21, 31-40 e 304-313
12 |         result.append({
13 |             "id": row["id"],
14 |             "nome": row["nome"],
15 |             "descricao": row["descricao"],
16 |             "preco": row["preco"],
...
```

```python
# controllers.py — atualizar_produto repete criar_produto, mas omite parte das regras
87 |         if preco < 0:
88 |             return jsonify({"erro": "Preço não pode ser negativo"}), 400
89 |         if estoque < 0:
90 |             return jsonify({"erro": "Estoque não pode ser negativo"}), 400
91 |
92 |         models.atualizar_produto(id, nome, descricao, preco, estoque, categoria)
```

**Descrição técnica:**
O dicionário de produto é montado de forma idêntica em três funções, e o de usuário em duas. `get_pedidos_usuario` e `get_todos_pedidos` têm cerca de 30 linhas praticamente iguais, diferindo só no `WHERE`. A validação de produto foi copiada de `criar_produto` para `atualizar_produto`, e **as cópias já divergiram**: a atualização não verifica tamanho de nome (47–50) nem categoria válida (52–54). Com isso, um `PUT` aceita categoria inexistente e nome vazio, que o `POST` rejeitaria.

**Princípio ou boa prática violada:**
DRY (Don't Repeat Yourself); validação única por entidade.

**Impacto:**
Uma correção feita em uma cópia não chega às outras, e a divergência de regras entre criar e atualizar já existe hoje. Cada novo campo exige editar vários lugares.

**Justificativa da severidade:**
"Duplicação de código" é o exemplo de MEDIUM no README. O impacto é de manutenção e consistência, sem falha de segurança direta.

**Direcionamento de melhoria:**
Extrair funções de serialização por entidade (`produto_to_dict`, `usuario_to_dict`) e uma consulta única de pedidos parametrizada por filtro opcional. Centralizar a validação de produto em um schema/validador reutilizado por criação e atualização.

---

### P1-11 — Magic numbers e listas de domínio literais espalhadas pelo código

**Severidade:** LOW

**Categoria:** Legibilidade / Manutenibilidade

**Arquivo:** `code-smells-project/models.py`, `code-smells-project/controllers.py`

**Localização:** `models.py` linhas 257–262 e 247–254; `controllers.py` linhas 47–52, 242 e 285–286

**Evidência:**

```python
# controllers.py
52 |         categorias_validas = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
...
242 |         if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
```

```python
# models.py
257 |     if faturamento > 10000:
258 |         desconto = faturamento * 0.1
```

**Descrição técnica:**
Os limites de faturamento (10000/5000/1000) e as taxas (0.1/0.05/0.02), o tamanho mínimo e máximo do nome (2/200), a lista de categorias válidas e a lista de status são literais embutidos em funções. Os status também aparecem como strings soltas nas queries do relatório (247–254), e `"versao": "1.0.0"` e `"ambiente": "producao"` estão fixos no health check, sendo que "producao" é falso, já que o servidor roda em debug.

**Princípio ou boa prática violada:**
Evitar magic numbers/strings; constantes nomeadas/enums.

**Impacto:**
Leitura mais difícil (o que significa `0.05`?) e risco de inconsistência quando um status ou categoria muda em um lugar e não em outro.

**Justificativa da severidade:**
"Magic numbers soltos pelo código" é o exemplo literal de LOW no README.

**Direcionamento de melhoria:**
Declarar constantes/enums (`StatusPedido`, `CATEGORIAS_VALIDAS`, faixas de desconto em uma tabela de configuração) em um único módulo de domínio.

---

### P1-12 — `print` usado como logging, incluindo dados pessoais, e notificações simuladas

**Severidade:** LOW

**Categoria:** Qualidade de Código / Observabilidade

**Arquivo:** `code-smells-project/controllers.py`, `code-smells-project/app.py`

**Localização:** `controllers.py` linhas 8, 11, 57, 61, 106, 161, 179, 182, 208–210, 219, 248, 250; `app.py` linhas 56 e 83–86

**Evidência:**

```python
161 |         print("Usuário criado: " + email)
...
179 |             print("Login bem-sucedido: " + email)
...
182 |             print("Login falhou: " + email)
```

**Descrição técnica:**
O registro de eventos é feito com `print` e concatenação de strings, sem níveis, timestamps nem destino configurável. E-mails de usuários (dado pessoal) são escritos no stdout em cadastro e em cada tentativa de login. As "notificações" de pedido (208–210, 248–250) também são apenas `print`.

**Princípio ou boa prática violada:**
Uso do módulo `logging` com níveis; minimização de dados pessoais em logs (LGPD).

**Impacto:**
Logs sem estrutura são difíceis de filtrar e monitorar, e dados pessoais vão parar em saídas não controladas.

**Justificativa da severidade:**
É um problema de qualidade/legibilidade sem impacto funcional direto, enquadrado como LOW. O dado registrado é o e-mail, e não credenciais, que estão tratadas em P1-04.

**Direcionamento de melhoria:**
Usar `logging` configurado centralmente, com níveis e sem dados pessoais, e mover notificações para um serviço próprio (ver P1-05).

---

### P1-13 — Nomenclatura inadequada e código morto

**Severidade:** LOW

**Categoria:** Legibilidade

**Arquivo:** `code-smells-project/controllers.py`, `code-smells-project/models.py`, `code-smells-project/database.py`

**Localização:** `controllers.py` linhas 14, 56, 64, 98, 136, 160 e 268; `models.py` linhas 2, 24, 54, 65, 89; `database.py` linha 2

**Evidência:**

```python
# controllers.py
56 |         id = models.criar_produto(nome, descricao, preco, estoque, categoria)
...
268 |         cursor.execute("SELECT 1")
269 |         cursor.execute("SELECT COUNT(*) FROM produtos")
```

```python
# models.py
2 | import sqlite3
# database.py
2 | import os
```

**Descrição técnica:**
A variável/parâmetro `id` sobrescreve a função embutida `id()` em várias funções. `import sqlite3` em `models.py` e `import os` em `database.py` não são usados. Em `health_check`, o resultado de `SELECT 1` nunca é lido, porque a query seguinte é executada imediatamente no mesmo cursor.

**Princípio ou boa prática violada:**
Clean Code (nomes significativos, ausência de código morto); PEP 8.

**Impacto:**
Ruído na leitura e possibilidade de bugs sutis ao sombrear built-ins.

**Justificativa da severidade:**
"Nomenclatura de variáveis ruins" é o exemplo de LOW no README.

**Direcionamento de melhoria:**
Renomear para `produto_id`/`usuario_id`, remover imports e queries sem uso e aplicar um linter (ruff/flake8) no pipeline.

---

### 3.4 Resumo quantitativo — code-smells-project

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 4 | P1-01, P1-02, P1-03, P1-04 |
| HIGH | 2 | P1-05, P1-06 |
| MEDIUM | 4 | P1-07, P1-08, P1-09, P1-10 |
| LOW | 3 | P1-11, P1-12, P1-13 |
| **Total** | **13** | Mínimo exigido (≥1 CRITICAL/HIGH, ≥2 MEDIUM, ≥2 LOW) **atendido** |

**APIs depreciadas:** nenhuma identificada neste projeto. Flask 3.1 e o módulo `sqlite3` são usados por APIs atuais, e a execução na cópia não emitiu `DeprecationWarning` originado no código do projeto.

---

## 4. Projeto 2 — ecommerce-api-legacy

### 4.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | JavaScript (Node.js, CommonJS; versão de Node não fixada, executado com 24.16.0) |
| Framework | Express `^4.18.2` (resolvido 4.22.1 no `package-lock.json`) |
| Bibliotecas | `sqlite3` `^5.1.6` (resolvido 5.1.7) |
| Persistência | SQLite **em memória** (`:memory:`), com schema e seed criados no boot |
| Ponto de entrada | `src/app.js` (`npm start` → `node src/app.js`), porta 3000 |
| Arquivos-fonte | 3 arquivos: `src/app.js` (14 linhas), `src/AppManager.js` (141), `src/utils.js` (25), mais `api.http` e `package.json` |
| Tabelas | `users`, `courses`, `enrollments`, `payments`, `audit_logs` |
| Domínio | LMS (cursos online) com checkout: cria usuário se não existir, "processa" cartão, matricula, registra pagamento e auditoria; relatório financeiro; exclusão de usuário |
| Endpoints | `POST /api/checkout`, `GET /api/admin/financial-report`, `DELETE /api/users/:id` |

### 4.2 Visão geral da arquitetura encontrada

Não há camadas. `app.js` instancia `AppManager`, chama `initDb()` e `setupRoutes(app)`. A classe **`AppManager` concentra tudo**: conexão com o banco, DDL, seed, definição de rotas, validação, regra de pagamento, orquestração da matrícula, auditoria, relatório e exclusão. `utils.js` mistura configuração com segredos, cache global mutável e uma função de "hash" de senha. A lógica é escrita em callbacks aninhados da API do `sqlite3`, sem promises/async-await, sem transações e sem tratamento de erro central.

### 4.3 Problemas identificados

---

### P2-01 — God Class `AppManager` (banco, schema, seed, rotas e regras de negócio na mesma classe)

**Severidade:** CRITICAL

**Categoria:** Arquitetura

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 4–139 (classe inteira); responsabilidades em 7, 10–23, 25–137

**Evidência:**

```javascript
4  | class AppManager {
5  |     constructor() {
7  |         this.db = new sqlite3.Database(':memory:');
8  |     }
10 |     initDb() {
11 |         this.db.serialize(() => {
12 |             this.db.run("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)");
...
18 |             this.db.run("INSERT INTO users (name, email, pass) VALUES ('Leonan', 'leonan@fullcycle.com.br', '123')");
...
25 |     setupRoutes(app) {
...
28 |         app.post('/api/checkout', (req, res) => {
...
46 |                         let status = cc.startsWith("4") ? "PAID" : "DENIED";
```

**Descrição técnica:**
Uma única classe é ao mesmo tempo: (1) gerenciadora de conexão (linha 7); (2) migração de schema (12–16); (3) seed de dados (18–21); (4) roteador HTTP (28, 80, 131); (5) controller (parsing/validação de `req.body`, respostas `res.status`); (6) serviço de domínio (criação de usuário, "gateway" de pagamento na linha 46, matrícula, auditoria); (7) geração de relatório (80–129). O handler de checkout sozinho tem 50 linhas (28–78) com 5 níveis de callbacks.

**Princípio ou boa prática violada:**
SRP; separação MVC (Model/Controller/View-Routes); OCP (adicionar um meio de pagamento exige editar o handler de rota).

**Impacto:**
Nenhuma regra (pagamento, matrícula, relatório) pode ser testada sem subir Express e banco. Qualquer mudança toca a mesma classe, o que gera alto risco de regressão. O banco em memória preso ao construtor impede persistência real e qualquer substituição em testes.

**Justificativa da severidade:**
Corresponde exatamente ao exemplo de CRITICAL do README: "God Class contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo". A separação de responsabilidades é inexistente.

**Direcionamento de melhoria:**
Separar em `config/`, `database/` (conexão + migrations/seed), `models/` (User, Course, Enrollment, Payment, AuditLog), `services/` (CheckoutService, PaymentGateway, ReportService), `controllers/` e `routes/`, com `app.js` como composition root que injeta as dependências.

---

### P2-02 — Credenciais de produção hardcoded no código-fonte

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `ecommerce-api-legacy/src/utils.js`

**Localização:** linhas 1–7

**Evidência:**

```javascript
1 | const config = {
2 |     dbUser: "admin_master",
3 |     dbPass: "senha_super_secreta_prod_123",
4 |     paymentGatewayKey: "pk_live_1234567890abcdef",
5 |     smtpUser: "no-reply@fullcycle.com.br",
6 |     port: 3000
7 | };
```

**Descrição técnica:**
Usuário e senha de banco ("prod"), chave **live** de gateway de pagamento e usuário SMTP estão literais no código, exportados por um módulo de utilidades. Não há leitura de variáveis de ambiente (`process.env`) nem arquivo de configuração externo.

**Princípio ou boa prática violada:**
The Twelve-Factor App (III — Config); OWASP A05/A07; gestão de segredos (cofre ou variáveis de ambiente).

**Impacto:**
Qualquer pessoa com acesso ao repositório (que, pela entrega, será **público**) obtém os segredos, que permanecem no histórico do Git. Trocar uma chave exige novo deploy de código.

**Justificativa da severidade:**
"Credenciais hardcoded" é o exemplo literal de CRITICAL no README.

**Direcionamento de melhoria:**
Criar um módulo `config` que leia `process.env` (com `.env` apenas local, já ignorado no `.gitignore`), validando a presença das variáveis no boot. Revogar e rotacionar as chaves expostas.

---

### P2-03 — Número completo do cartão e chave do gateway gravados em log

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linha 45

**Evidência:**

```javascript
45 |                         console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
```

**Descrição técnica:**
A cada checkout, o número do cartão recebido no corpo (`req.body.card`) e a chave do gateway são escritos em texto puro no stdout, que costuma ser coletado por agregadores de log com retenção longa e acesso amplo.

*Verificado em execução:* o log do servidor exibiu `Processando cartão 4111 na chave pk_live_1234567890abcdef`.

**Princípio ou boa prática violada:**
PCI DSS (proibição de armazenar/registrar o PAN sem mascaramento); OWASP A09:2021 (Security Logging Failures, registro de dados sensíveis); minimização de dados.

**Impacto:**
Vazamento de dados de cartão de todos os clientes e da credencial de pagamento para qualquer pessoa com acesso a logs. Também gera responsabilidade regulatória.

**Justificativa da severidade:**
Expõe dados sensíveis (cartão e segredo) em produção, o que corresponde à definição de CRITICAL do curso. É distinto de P2-02: lá o segredo está no código; aqui o segredo **e dados de clientes** são emitidos em tempo de execução para outro meio.

**Direcionamento de melhoria:**
Nunca registrar PAN nem chaves. Quando necessário, registrar apenas os 4 últimos dígitos e um identificador de transação, usando logger estruturado com redação de campos sensíveis.

---

### P2-04 — "Hash" de senha inseguro (colisão trivial) e senha padrão silenciosa

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `ecommerce-api-legacy/src/utils.js`, `ecommerce-api-legacy/src/AppManager.js`

**Localização:** `utils.js` linhas 17–23; `AppManager.js` linha 68 (e seed com senha em texto puro na linha 18)

**Evidência:**

```javascript
// utils.js
17 | function badCrypto(pwd) {
18 |     let hash = "";
19 |     for(let i = 0; i < 10000; i++) {
20 |         hash += Buffer.from(pwd).toString('base64').substring(0, 2);
21 |     }
22 |     return hash.substring(0, 10);
23 | }
```

```javascript
// AppManager.js
68 |                         let hash = badCrypto(p || "123456");
```

**Descrição técnica:**
`badCrypto` não é um hash: pega os **dois primeiros caracteres do Base64** da senha (reversível e dependente apenas dos primeiros ~1,5 bytes) e os repete até formar 10 caracteres. Na prática, **todas as senhas que começam com as mesmas duas letras geram o mesmo valor**. O loop de 10.000 iterações não acrescenta nenhuma segurança. Além disso, se `pwd` não for enviado, o usuário é criado silenciosamente com a senha `"123456"` (a validação da linha 35 não exige `p`). O usuário do seed tem a senha `'123'` gravada sem nenhum hash (linha 18).

*Verificado em execução:* `badCrypto("senhaforte")`, `badCrypto("senha123")` e `badCrypto("se")` retornam todos `c2c2c2c2c2`. `badCrypto("123")` e `badCrypto("123456")` retornam ambos `MTMTMTMTMT`.

**Princípio ou boa prática violada:**
OWASP A02:2021 (Cryptographic Failures); armazenamento de senhas com KDF adaptativo e salt (bcrypt/scrypt/argon2); "secure by default" (sem credenciais padrão).

**Impacto:**
Um vazamento da tabela `users` equivale a vazar as senhas: o valor é reversível para o prefixo e há colisões massivas. Contas criadas sem senha ficam acessíveis com uma senha amplamente conhecida.

**Justificativa da severidade:**
Falha criptográfica que expõe credenciais, o que corresponde à definição de CRITICAL (dados sensíveis expostos). Foi demonstrada de forma determinística.

**Direcionamento de melhoria:**
Usar `bcrypt`/`argon2` (ou `crypto.scrypt` com salt aleatório), exigir senha no cadastro com política mínima e remover o valor padrão. Aplicar hash também ao seed.

---

### P2-05 — Endpoints administrativos e destrutivos sem autenticação/autorização

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 80–129 (`GET /api/admin/financial-report`) e 131–137 (`DELETE /api/users/:id`)

**Evidência:**

```javascript
80  |         app.get('/api/admin/financial-report', (req, res) => {
...
131 |         app.delete('/api/users/:id', (req, res) => {
132 |             let id = req.params.id;
133 |             this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => {
```

**Descrição técnica:**
O relatório "admin" (faturamento por curso, nomes de alunos e valores pagos) e a exclusão de usuários são acessíveis a qualquer cliente. Não existe middleware de autenticação nem verificação de papel em nenhuma rota. O próprio `api.http` (linhas 27–31) documenta as chamadas sem nenhum cabeçalho de autenticação.

*Verificado em execução:* `GET /api/admin/financial-report` retornou receita e nomes dos alunos sem credenciais.

**Princípio ou boa prática violada:**
OWASP A01:2021 (Broken Access Control); uso de middleware de autenticação/autorização no Express.

**Impacto:**
Exposição de dados financeiros e pessoais de alunos, e qualquer pessoa pode excluir contas.

**Justificativa da severidade:**
Classificado como **HIGH** e não CRITICAL porque os dados expostos são agregados financeiros e nomes, sem credenciais, cartões ou execução arbitrária, que estão cobertos em P2-02/03/04. Ainda assim é uma violação grave que impede uso seguro em produção. Ausência de controle de acesso não aparece explicitamente na escala do curso, e o enquadramento foi feito pelo impacto.

**Direcionamento de melhoria:**
Adicionar middleware de autenticação (ex.: JWT/sessão) e de autorização por papel (`admin`) nas rotas administrativas e destrutivas.

---

### P2-06 — Checkout sem transação e em "callback hell": falhas parciais deixam dados inconsistentes

**Severidade:** HIGH

**Categoria:** Arquitetura / Confiabilidade

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 37–77 (em especial 50–63 e 66–72)

**Evidência:**

```javascript
50 |                         this.db.run("INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)", [userId, cid], function(err) {
51 |                             if (err) return res.status(500).send("Erro Matrícula");
52 |                             let enrId = this.lastID;
53 |
54 |                             self.db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)", [enrId, course.price, status], function(err) {
55 |                                 if (err) return res.status(500).send("Erro Pagamento");
56 |
57 |                                 self.db.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [`Checkout curso ${cid} por ${userId}`], (err) => {
```

**Descrição técnica:**
O checkout executa até quatro escritas dependentes (usuário → matrícula → pagamento → auditoria) em callbacks aninhados (5 níveis a partir da linha 37), **sem `BEGIN/COMMIT/ROLLBACK`**. Se o INSERT de pagamento falhar, a matrícula já foi gravada e o aluno fica matriculado sem pagamento. Se o pagamento for recusado (linha 48) ou o processo cair (ver P2-07), o usuário criado na linha 69 permanece. O erro do INSERT de auditoria (57) é ignorado e a resposta é sucesso mesmo assim. O aninhamento torna o fluxo difícil de seguir e de testar, e há mistura de `function` com `self = this` (26, 50, 54) e arrow functions para contornar o `this`.

**Princípio ou boa prática violada:**
Atomicidade (ACID) / Unit of Work; anti-pattern "Pyramid of Doom"; uso de async/await com promises.

**Impacto:**
Inconsistência de dados financeiros (matrícula sem pagamento, usuários órfãos, auditoria faltando). O fluxo crítico de receita é o mais difícil de manter no código.

**Justificativa da severidade:**
Forte violação estrutural no fluxo principal do negócio que "dificulta muito a manutenção e testes" (HIGH) e ainda tem impacto direto na integridade dos dados financeiros. Não é CRITICAL porque a aplicação funciona no caminho feliz e não expõe dados.

**Direcionamento de melhoria:**
Encapsular o checkout em um serviço com transação única (`BEGIN … COMMIT/ROLLBACK`) usando uma camada de acesso a dados baseada em promises/async-await, e decidir pagamento antes de criar registros (ou compensar em caso de falha).

---

### P2-07 — Validação de entrada ausente no checkout permite derrubar o processo com uma requisição

**Severidade:** HIGH

**Categoria:** Confiabilidade / Segurança

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 29–35 e 46

**Evidência:**

```javascript
29 |             let u = req.body.usr;
30 |             let e = req.body.eml;
31 |             let p = req.body.pwd;
32 |             let cid = req.body.c_id;
33 |             let cc = req.body.card;
34 |
35 |             if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");
...
46 |                         let status = cc.startsWith("4") ? "PAID" : "DENIED";
```

**Descrição técnica:**
A única validação é de presença (linha 35). Não há checagem de tipo nem de formato (e-mail, cartão, `c_id`). Quando `card` chega como número, `cc.startsWith` lança `TypeError` **dentro de um callback do sqlite3**, fora da pilha do Express. A exceção não é capturada por nenhum handler e **encerra o processo Node inteiro**. Antes disso, se o e-mail era novo, o usuário já foi inserido (linha 69).

*Verificado em execução:* `POST /api/checkout` com `"card": 4111` (número) gerou `TypeError: cc.startsWith is not a function` no log e o servidor parou de responder. A requisição seguinte falhou com conexão recusada.

**Princípio ou boa prática violada:**
Validação de entrada na fronteira (schema validation); tratamento de erros assíncronos; robustez/disponibilidade.

**Impacto:**
Negação de serviço trivial: qualquer cliente derruba a API inteira com um payload de 1 linha. Como o banco é em memória (linha 7), **todos os dados gravados são perdidos** quando o processo cai.

**Justificativa da severidade:**
O README coloca "validações ausentes nas rotas" em MEDIUM, mas aqui a consequência demonstrada é **indisponibilidade total e perda de todos os dados**, o que vai além de "padronização". Por isso foi elevado a **HIGH**. Não é CRITICAL por não expor dados sensíveis.

**Direcionamento de melhoria:**
Validar o corpo com schema (ex.: `zod`/`joi`/`express-validator`) antes de qualquer acesso ao banco, normalizar tipos e adotar async/await com middleware de erro do Express para que exceções nunca escapem do ciclo da requisição.

---

### P2-08 — Queries N+1 no relatório financeiro

**Severidade:** MEDIUM

**Categoria:** Performance

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 83–127

**Evidência:**

```javascript
83  |             this.db.all("SELECT * FROM courses", [], (err, courses) => {
...
89  |                 courses.forEach(c => {
92  |                     this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
...
102 |                         enrollments.forEach(enr => {
104 |                             this.db.get("SELECT name, email FROM users WHERE id = ?", [enr.user_id], (err, user) => {
106 |                                 this.db.get("SELECT amount, status FROM payments WHERE enrollment_id = ?", [enr.id], (err, payment) => {
```

**Descrição técnica:**
O relatório executa 1 query de cursos, mais 1 de matrículas por curso, mais 2 por matrícula (usuário e pagamento): **1 + C + 2E** queries. A agregação é feita manualmente com contadores `coursesPending`/`enrPending` para saber quando responder, uma lógica frágil que poderia ser feita por uma consulta com `JOIN` e `GROUP BY`.

**Princípio ou boa prática violada:**
Anti-pattern N+1 Select; delegar agregação ao banco.

**Impacto:**
O tempo de resposta cresce linearmente com o número de matrículas, e a coordenação manual de callbacks é propensa a erro (ver P2-09).

**Justificativa da severidade:**
"Queries N+1" é o exemplo literal de MEDIUM no README.

**Direcionamento de melhoria:**
Uma única query `courses LEFT JOIN enrollments LEFT JOIN users LEFT JOIN payments`, agrupada em memória ou com `SUM(CASE WHEN status='PAID' ...)`, encapsulada em um ReportService/Model.

---

### P2-09 — Erros de banco ignorados e respostas de erro inconsistentes

**Severidade:** MEDIUM

**Categoria:** Qualidade de Código / Confiabilidade

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 57–61, 92–93, 104, 106, 133–136; formatos de resposta em 35, 38, 41, 48, 60, 135

**Evidência:**

```javascript
92  |                     this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
93  |                         let enrPending = enrollments.length;
```

```javascript
133 |             this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => {
134 |
135 |                 res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
```

**Descrição técnica:**
Vários callbacks recebem `err` e não o verificam. Na linha 93, se a query falhar, `enrollments` é `undefined` e `.length` lança exceção dentro do callback, derrubando o processo pelo mesmo mecanismo de P2-07. Em 104/106 os erros são ignorados e o aluno vira "Unknown"/`paid: 0` silenciosamente. Em 133–135 a exclusão responde sucesso mesmo com erro **e mesmo quando o ID não existe** (`this.changes` não é verificado). As respostas alternam entre texto puro (`send("Bad Request")`, `send("Erro DB")`) e JSON (`json({ msg: "Sucesso" })`), sem formato de erro padronizado nem middleware de erro.

*Verificado em execução:* `DELETE /api/users/999` (inexistente) retornou a mensagem de sucesso.

**Princípio ou boa prática violada:**
Tratamento de erros explícito; middleware de erro centralizado do Express; contrato de API consistente.

**Impacto:**
Falhas silenciosas, relatórios com dados incorretos sem aviso e clientes da API obrigados a tratar formatos diferentes.

**Justificativa da severidade:**
Problema de padronização e tratamento de erros, classificado como MEDIUM. A consequência mais grave (queda do processo) já está tratada em P2-07, que tem severidade própria.

**Direcionamento de melhoria:**
Verificar sempre `err` (ou usar async/await com `try/catch`), retornar 404 quando nada foi afetado, padronizar o corpo de erro em JSON e criar um middleware `(err, req, res, next)` central.

---

### P2-10 — Exclusão de usuário deixa matrículas e pagamentos órfãos

**Severidade:** MEDIUM

**Categoria:** Integridade de Dados

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 14–15 (schema sem FK) e 131–137

**Evidência:**

```javascript
14  |             this.db.run("CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)");
15  |             this.db.run("CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)");
...
135 |                 res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
```

**Descrição técnica:**
O schema não declara chaves estrangeiras nem `ON DELETE`, e o endpoint apaga apenas a linha de `users`. Matrículas e pagamentos do usuário permanecem apontando para um ID inexistente, como a própria mensagem de resposta admite. O relatório financeiro passa então a exibir esses alunos como `"Unknown"` (linha 113) e continua somando a receita.

**Princípio ou boa prática violada:**
Integridade referencial; regras de negócio de exclusão explícitas (cascade, soft delete ou bloqueio).

**Impacto:**
Dados financeiros ligados a entidades inexistentes, relatórios com registros fantasmas e dificuldade de auditoria.

**Justificativa da severidade:**
Afeta a consistência dos dados, mas de forma localizada em uma operação, por isso MEDIUM. Não interrompe o funcionamento.

**Direcionamento de melhoria:**
Definir FKs com a política adequada (para dados financeiros, normalmente soft delete/anonimização do usuário em vez de cascade) e implementar a exclusão em um serviço transacional.

---

### P2-11 — Estado global mutável em módulo (cache sem limite)

**Severidade:** MEDIUM

**Categoria:** Arquitetura

**Arquivo:** `ecommerce-api-legacy/src/utils.js` (uso em `AppManager.js`)

**Localização:** `utils.js` linhas 9–15 e 25; `AppManager.js` linha 59

**Evidência:**

```javascript
9  | let globalCache = {};
...
12 | function logAndCache(key, data) {
13 |     console.log(`[LOG] Salvando no cache: ${key}`);
14 |     globalCache[key] = data;
15 | }
...
25 | module.exports = { config, logAndCache, badCrypto, globalCache, totalRevenue };
```

**Descrição técnica:**
`globalCache` é um objeto mutável no escopo do módulo, exportado diretamente (qualquer módulo pode alterá-lo) e preenchido a cada checkout com uma chave por usuário (`last_checkout_${userId}`), **sem expiração nem limite de tamanho**. A função também mistura duas responsabilidades (log e cache), como o nome indica. O cache nunca é lido em lugar nenhum.

**Princípio ou boa prática violada:**
Evitar estado global mutável; SRP (`logAndCache`); injeção de dependências para serviços de cache.

**Impacto:**
Crescimento de memória sem limite proporcional ao número de usuários, estado que não é compartilhado entre instâncias e acoplamento oculto entre módulos.

**Justificativa da severidade:**
O README coloca "estado global mutável **em toda a aplicação**" em HIGH. Aqui o estado global existe, mas é usado em **um único ponto** e nunca lido, então a abrangência é limitada. Por isso foi classificado como **MEDIUM**.

**Direcionamento de melhoria:**
Remover o cache, que não tem consumidor, ou substituí-lo por um serviço de cache injetado com TTL/limite (ex.: LRU) e separar logging de cache.

---

### P2-12 — Nomes crípticos em variáveis e no contrato da API

**Severidade:** LOW

**Categoria:** Legibilidade

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`, `ecommerce-api-legacy/api.http`

**Localização:** `AppManager.js` linhas 29–33, 26 e 89–90; `api.http` linhas 8–12

**Evidência:**

```javascript
29 |             let u = req.body.usr;
30 |             let e = req.body.eml;
31 |             let p = req.body.pwd;
32 |             let cid = req.body.c_id;
33 |             let cc = req.body.card;
```

**Descrição técnica:**
As variáveis usam abreviações de uma letra (`u`, `e`, `p`, `c`) ou siglas (`cid`, `cc`, `enr`), e o contrato público da API expõe campos abreviados (`usr`, `eml`, `pwd`, `c_id`). `e` é ainda o nome convencional de exceção/evento em JavaScript, o que confunde a leitura. A linha 26 usa `const self = this` convivendo com arrow functions que já preservam o `this`.

**Princípio ou boa prática violada:**
Clean Code (nomes que revelam a intenção).

**Impacto:**
Leitura e manutenção mais lentas e contrato de API pouco autoexplicativo.

**Justificativa da severidade:**
"Nomenclatura de variáveis ruins" é o exemplo literal de LOW no README.

**Direcionamento de melhoria:**
Usar nomes descritivos (`userName`, `email`, `password`, `courseId`, `cardNumber`). Se o contrato puder mudar, alinhar os campos do JSON e manter compatibilidade/versão.

---

### P2-13 — Código morto e exportações sem uso

**Severidade:** LOW

**Categoria:** Qualidade de Código

**Arquivo:** `ecommerce-api-legacy/src/utils.js`, `ecommerce-api-legacy/src/AppManager.js`

**Localização:** `utils.js` linhas 2–3, 5, 10 e 25; `AppManager.js` linha 2

**Evidência:**

```javascript
// utils.js
10 | let totalRevenue = 0;
...
25 | module.exports = { config, logAndCache, badCrypto, globalCache, totalRevenue };
```

```javascript
// AppManager.js
2 | const { config, logAndCache, badCrypto, totalRevenue } = require('./utils');
```

**Descrição técnica:**
`totalRevenue` é declarado, exportado e importado, mas nunca usado. Como é um primitivo, exportá-lo cria uma cópia que nunca refletiria atualizações, o que indica intenção quebrada de estado global. `config.dbUser`, `config.dbPass` e `config.smtpUser` não são usados (o banco é em memória e não há envio de e-mail), e `globalCache` é exportado mas nunca importado.

**Princípio ou boa prática violada:**
YAGNI; Clean Code (remover código morto).

**Impacto:**
Ruído e falsa impressão de funcionalidades (receita total, SMTP) que não existem.

**Justificativa da severidade:**
Melhoria de legibilidade sem efeito funcional, por isso LOW.

**Direcionamento de melhoria:**
Remover variáveis e chaves sem uso e aplicar ESLint (`no-unused-vars`).

---

### P2-14 — Magic values e regra de "pagamento" embutida na rota

**Severidade:** LOW

**Categoria:** Legibilidade / Manutenibilidade

**Arquivo:** `ecommerce-api-legacy/src/AppManager.js`

**Localização:** linhas 46, 48, 21, 108 e 68

**Evidência:**

```javascript
46 |                         let status = cc.startsWith("4") ? "PAID" : "DENIED";
...
108 |                                     if (payment && payment.status === 'PAID') {
```

**Descrição técnica:**
A regra de aprovação do pagamento é o literal `"4"` (cartões que começam com 4 são aprovados) embutido no handler. Os status `"PAID"` e `"DENIED"` são strings soltas repetidas em pontos distintos (21, 46, 48, 108), e `"123456"` aparece como literal na linha 68.

**Princípio ou boa prática violada:**
Evitar magic numbers/strings; constantes/enums de domínio.

**Impacto:**
Difícil identificar o significado de `"4"`, e risco de grafias divergentes de status entre escrita e leitura.

**Justificativa da severidade:**
"Magic numbers soltos pelo código" é o exemplo de LOW no README. A ausência de um gateway real, que é estrutural, está coberta por P2-01.

**Direcionamento de melhoria:**
Definir `PaymentStatus = { PAID, DENIED }` e isolar a regra de aprovação em um `PaymentGateway` (mesmo que fake) com nome e contrato explícitos.

---

### 4.4 Resumo quantitativo — ecommerce-api-legacy

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 4 | P2-01, P2-02, P2-03, P2-04 |
| HIGH | 3 | P2-05, P2-06, P2-07 |
| MEDIUM | 4 | P2-08, P2-09, P2-10, P2-11 |
| LOW | 3 | P2-12, P2-13, P2-14 |
| **Total** | **14** | Mínimo exigido **atendido** |

**APIs depreciadas:** nenhuma identificada. Express 4 e a API de callbacks do `sqlite3` 5 são suportadas, e a execução não emitiu avisos de depreciação. O estilo de callbacks é legado (ver P2-06), mas não é uma API depreciada.

---

## 5. Projeto 3 — task-manager-api

### 5.1 Caracterização técnica

| Item | Valor |
|---|---|
| Linguagem | Python (sem versão fixada; executado com 3.14.5) |
| Framework | Flask 3.0.0 (`requirements.txt:1`) |
| Bibliotecas | Flask-SQLAlchemy 3.1.1 (exige SQLAlchemy 2.x), flask-cors 4.0.0, marshmallow 3.20.1, requests 2.31.0, python-dotenv 1.0.0. **marshmallow, requests e python-dotenv não são importados em nenhum arquivo** |
| Persistência | SQLite `tasks.db` via ORM SQLAlchemy (`db.create_all()` no import de `app.py`) |
| Ponto de entrada | `app.py` (porta 5000); `seed.py` popula o banco |
| Arquivos-fonte | 16 arquivos `.py`: `app.py`, `database.py`, `seed.py`, `models/` (task, user, category), `routes/` (task, user, report), `services/notification_service.py`, `utils/helpers.py` e `__init__.py` |
| Tabelas | `users`, `tasks`, `categories` |
| Domínio | Task Manager: CRUD de tarefas, usuários e categorias, busca, estatísticas, relatórios e login |

### 5.2 Visão geral da arquitetura encontrada

O projeto tem **separação de pastas** (`models/`, `routes/`, `services/`, `utils/`) e usa Blueprints e ORM, então é mais organizado que os anteriores. A separação, porém, é em grande parte **apenas estrutural**:

- **Models** (`models/*.py`) definem as entidades e alguns métodos de domínio (`is_overdue`, `validate_status`, `validate_priority`, `check_password`), que **as rotas não usam**.
- **Routes** (`routes/*.py`) acumulam o papel de controller e de serviço: validação, regras (atraso, estatísticas), serialização manual, consultas ORM diretas e controle de transação. `report_routes.py` também contém o **CRUD de categorias** (linhas 157–223).
- **Services** (`notification_service.py`) **nunca é importado**.
- **Utils** (`helpers.py`) tem um validador completo de tarefa (`process_task_data`) e constantes de domínio (`VALID_STATUSES` etc.) que **não são usados**. Apenas `format_date` e `calculate_percentage` são importados, e mesmo assim não são chamados.

Fluxo típico: `request → Blueprint route → Model.query (ORM direto) → montagem manual do dict → jsonify`. Não há autenticação real, error handler central nem injeção de dependência.

### 5.3 Problemas identificados

---

### P3-01 — Credenciais hardcoded (SECRET_KEY e senha SMTP) e debug habilitado

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `task-manager-api/app.py`, `task-manager-api/services/notification_service.py`

**Localização:** `app.py` linhas 11, 13 e 34; `notification_service.py` linhas 7–10

**Evidência:**

```python
# app.py
11 | app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
...
13 | app.config['SECRET_KEY'] = 'super-secret-key-123'
...
34 |     app.run(debug=True, host='0.0.0.0', port=5000)
```

```python
# services/notification_service.py
7  |         self.email_host = 'smtp.gmail.com'
8  |         self.email_port = 587
9  |         self.email_user = 'taskmanager@gmail.com'
10 |         self.email_password = 'senha123'
```

**Descrição técnica:**
A `SECRET_KEY` do Flask e a senha da conta SMTP estão literais no código, e o servidor sobe com `debug=True` em todas as interfaces. O projeto declara `python-dotenv` em `requirements.txt:6`, mas **nunca o utiliza**: não há `load_dotenv()` nem `os.environ` em nenhum arquivo. A intenção de externalizar configuração existe, mas não foi implementada.

**Princípio ou boa prática violada:**
The Twelve-Factor App (III — Config); OWASP A05:2021 / A07.

**Impacto:**
Segredos expostos no repositório e no histórico, possibilidade de forjar sessões assinadas, uso indevido da conta de e-mail, e depurador do Werkzeug acessível na rede.

**Justificativa da severidade:**
"Credenciais hardcoded" é o exemplo literal de CRITICAL no README.

**Direcionamento de melhoria:**
Criar `config.py` com classes por ambiente que leiam de variáveis de ambiente (aproveitando o `python-dotenv` já declarado), com debug desligado por padrão, e injetar as configurações SMTP no serviço.

---

### P3-02 — Senhas com MD5 sem salt e política de senha mínima de 4 caracteres

**Severidade:** CRITICAL

**Categoria:** Segurança

**Arquivo:** `task-manager-api/models/user.py`, `task-manager-api/routes/user_routes.py`

**Localização:** `models/user.py` linhas 27–32; `routes/user_routes.py` linhas 64–65 e 115–116

**Evidência:**

```python
# models/user.py
27 |     def set_password(self, pwd):
28 |
29 |         self.password = hashlib.md5(pwd.encode()).hexdigest()
30 |
31 |     def check_password(self, pwd):
32 |         return self.password == hashlib.md5(pwd.encode()).hexdigest()
```

```python
# routes/user_routes.py
64 |     if len(password) < 4:
65 |         return jsonify({'error': 'Senha deve ter no mínimo 4 caracteres'}), 400
```

**Descrição técnica:**
As senhas são armazenadas como MD5 puro, sem salt e sem fator de custo. O MD5 é extremamente rápido de calcular e há tabelas pré-computadas (rainbow tables) disponíveis. Sem salt, senhas iguais geram hashes iguais. A política aceita senhas de 4 caracteres, o que torna o ataque de força bruta trivial. A comparação com `==` também não é de tempo constante.

*Verificado em execução:* a senha `1234` do seed é armazenada como `81dc9bdb52d04dc20036dbd8313ed055`, o MD5 público de "1234".

**Princípio ou boa prática violada:**
OWASP A02:2021 (Cryptographic Failures); OWASP Password Storage Cheat Sheet (argon2id/bcrypt/scrypt/PBKDF2 com salt).

**Impacto:**
Qualquer vazamento da tabela de usuários (inclusive pela própria API, ver P3-03) permite recuperar as senhas quase instantaneamente.

**Justificativa da severidade:**
Falha criptográfica que, na prática, expõe credenciais, o que corresponde à definição de CRITICAL.

**Direcionamento de melhoria:**
Usar `werkzeug.security.generate_password_hash`/`check_password_hash` (já disponível via Flask) ou bcrypt/argon2, aumentar a política mínima de senha e migrar os hashes existentes no próximo login.

---

### P3-03 — Hash de senha exposto em todas as respostas de usuário

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `task-manager-api/models/user.py`, `task-manager-api/routes/user_routes.py`

**Localização:** `models/user.py` linhas 16–25 (linha 21); `routes/user_routes.py` linhas 33, 85–86, 129 e 209

**Evidência:**

```python
# models/user.py
16 |     def to_dict(self):
17 |         return {
18 |             'id': self.id,
19 |             'name': self.name,
20 |             'email': self.email,
21 |             'password': self.password,
```

```python
# routes/user_routes.py — login devolve o hash
207 |     return jsonify({
208 |         'message': 'Login realizado com sucesso',
209 |         'user': user.to_dict(),
```

**Descrição técnica:**
O `to_dict()` do modelo, que funciona como serializador de saída, inclui o campo `password`. Ele é usado em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`, que portanto devolvem o hash MD5 ao cliente. Curiosamente, `GET /users` (linhas 15–23) monta o dicionário manualmente e **não** inclui a senha, o que mostra que a exposição nas demais rotas é inconsistente e não intencional.

*Verificado em execução:* `POST /login` e `POST /users` retornaram `"password": "81dc9bdb52d04dc20036dbd8313ed055"`.

**Princípio ou boa prática violada:**
OWASP A01/A02 (Excessive Data Exposure); separação entre entidade de persistência e DTO/schema de resposta.

**Impacto:**
Combinado com P3-02 (MD5) e P3-04 (sem autenticação), qualquer cliente obtém hashes facilmente reversíveis de qualquer usuário via `GET /users/<id>`.

**Justificativa da severidade:**
Isolado, expõe um dado sensível derivado (hash) e não a senha em claro. Por isso foi classificado como **HIGH**, e não CRITICAL. É documentado separadamente de P3-02 porque a correção é outra (serialização de saída, e não algoritmo de hash).

**Direcionamento de melhoria:**
Remover `password` de `to_dict()` ou criar schemas de saída explícitos (o projeto já declara `marshmallow`) que listem apenas campos públicos.

---

### P3-04 — Ausência de autenticação/autorização, token falso e escalonamento de privilégio no cadastro

**Severidade:** HIGH

**Categoria:** Segurança

**Arquivo:** `task-manager-api/routes/user_routes.py` (e todas as rotas em `routes/`)

**Localização:** `user_routes.py` linhas 52, 71–78, 119–122, 134–151 e 207–211

**Evidência:**

```python
# user_routes.py — o próprio cliente escolhe o papel no cadastro
52 |     role = data.get('role', 'user')
...
71 |     if role not in ['user', 'admin', 'manager']:
72 |         return jsonify({'error': 'Role inválido'}), 400
...
78 |     user.role = role
```

```python
210 |         'token': 'fake-jwt-token-' + str(user.id)
```

**Descrição técnica:**
O login devolve um "token" previsível (`fake-jwt-token-<id>`) que nenhuma rota verifica. Nenhum endpoint exige autenticação. O método `User.is_admin()` (`models/user.py:34`) existe mas nunca é chamado. O cadastro público aceita `role` vindo do cliente, então qualquer pessoa cria uma conta `admin`, e `PUT /users/<id>` permite alterar o papel e o status `active` de qualquer usuário. `DELETE /users/<id>` apaga usuário e tarefas sem nenhuma verificação.

*Verificado em execução:* `POST /users` com `"role": "admin"` retornou **201** com `role: admin`, e `DELETE /users/2` retornou **200** sem credenciais.

**Princípio ou boa prática violada:**
OWASP A01:2021 (Broken Access Control) e A07 (Identification and Authentication Failures); princípio do menor privilégio.

**Impacto:**
Qualquer cliente lê, altera e exclui dados de todos os usuários e se promove a administrador.

**Justificativa da severidade:**
Violação grave de segurança que impede uso em produção. Foi classificada como **HIGH**, e não CRITICAL, porque a escala do curso reserva CRITICAL para exposição direta de credenciais ou segredos, já coberta em P3-01/P3-02. A ausência de controle de acesso é enquadrada pelo impacto.

**Direcionamento de melhoria:**
Implementar autenticação real (ex.: JWT assinado com a `SECRET_KEY` vinda da configuração, ou Flask-Login), um decorator/middleware de autorização por papel e definição do papel apenas por administradores.

---

### P3-05 — Lógica de negócio nas rotas e camadas existentes não utilizadas (services, utils e métodos de model ignorados)

**Severidade:** HIGH

**Categoria:** Arquitetura

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/report_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/services/notification_service.py`, `task-manager-api/utils/helpers.py`, `task-manager-api/models/task.py`

**Localização:** `task_routes.py` linhas 85–154 e 156–223; `report_routes.py` linhas 12–101 e 157–223; `user_routes.py` linhas 42–90; `notification_service.py` linhas 1–48 (sem uso); `helpers.py` linhas 57–108 e 110–116 (sem uso); `models/task.py` linhas 38–60 (sem uso)

**Evidência:**

```python
# routes/task_routes.py — create_task: validação, regras, montagem e persistência na rota
110 |     if status not in ['pending', 'in_progress', 'done', 'cancelled']:
111 |         return jsonify({'error': 'Status inválido'}), 400
112 |
113 |     if priority < 1 or priority > 5:
114 |         return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400
...
146 |     try:
147 |         db.session.add(task)
148 |         db.session.commit()
```

```python
# utils/helpers.py — validador equivalente que nenhuma rota usa
57 | def process_task_data(data, existing_task=None):
```

```python
# models/task.py — regra de domínio que nenhuma rota usa
50 |     def is_overdue(self):
```

**Descrição técnica:**
Cada handler de rota acumula as funções de controller, serviço e repositório: parsing, validação de domínio, verificação de existência de entidades relacionadas, conversão de datas e tags, controle de transação (`commit/rollback`) e serialização manual. `create_task` e `update_task` somam cerca de 140 linhas assim. `summary_report` (90 linhas) calcula as estatísticas inteiramente na rota.

Ao mesmo tempo, as abstrações que deveriam conter essa lógica **existem e estão desconectadas**:
- `NotificationService` nunca é importado.
- `helpers.process_task_data` e as constantes `VALID_STATUSES`, `VALID_ROLES` etc. não são usados.
- `Task.validate_status`, `Task.validate_priority` e `Task.is_overdue` não são chamados por nenhuma rota.

A verificação foi feita por busca no projeto inteiro (`grep`): as únicas referências são as próprias definições. Há ainda problema de coesão no roteamento: o CRUD de categorias está em `report_routes.py` (157–223), e não em um blueprint de categorias.

**Princípio ou boa prática violada:**
SRP; MVC (controllers finos, regras no model/serviço); DRY; coesão de módulos.

**Impacto:**
A camada de serviço/model não pode ser reutilizada nem testada isoladamente, porque as regras reais estão nas rotas. Os módulos não usados induzem o leitor ao erro (parece haver validação centralizada, mas não há). Qualquer mudança de regra exige editar várias rotas (ver P3-07).

**Justificativa da severidade:**
Corresponde à definição de HIGH do README: "lógicas de negócio pesadas presas dentro de Controllers". Não é CRITICAL porque há separação real de models, rotas por domínio (Blueprints) e ORM. A separação de responsabilidades está fortemente violada, mas não "completamente".

**Direcionamento de melhoria:**
Criar controllers/services por domínio (`TaskService`, `UserService`, `ReportService`, `CategoryService`) que concentrem validação e regras, usando os métodos do model (`is_overdue`) e um único validador/schema. Manter as rotas apenas com tradução HTTP, mover categorias para blueprint próprio e integrar ou remover o `NotificationService`.

---

### P3-06 — Queries N+1 em listagens e relatórios

**Severidade:** MEDIUM

**Categoria:** Performance

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/routes/report_routes.py`

**Localização:** `task_routes.py` linhas 14 e 41–57; `user_routes.py` linhas 12 e 22; `report_routes.py` linhas 53–68 e 159–164; `task_routes.py` linhas 275–281 e `report_routes.py` 15–30 (contagens repetidas)

**Evidência:**

```python
# routes/task_routes.py — get_tasks
14 |         tasks = Task.query.all()
...
41 |             if t.user_id:
42 |                 user = User.query.get(t.user_id)
...
50 |             if t.category_id:
51 |                 cat = Category.query.get(t.category_id)
```

```python
# routes/report_routes.py — summary_report
53 |     users = User.query.all()
...
55 |     for u in users:
56 |         user_tasks = Task.query.filter_by(user_id=u.id).all()
```

**Descrição técnica:**
`GET /tasks` busca todas as tarefas e, para cada uma, faz consultas separadas de usuário e categoria. Os relacionamentos `Task.user`/`Task.category` já existem no model (`models/task.py:20-21`) e permitiriam `joinedload`. O mesmo padrão aparece em `GET /users` (`len(u.tasks)` dispara lazy load por usuário), em `/reports/summary` (uma query de tarefas por usuário) e em `GET /categories` (um `count()` por categoria). Além disso, `/reports/summary` faz 9 `count()` separados (15–28) e depois carrega **todas** as tarefas em memória (30) para contar as atrasadas.

*Verificado em execução (seed com 10 tarefas, 3 usuários, 4 categorias):* `GET /tasks` executou **17 queries SQL** e `GET /reports/summary` executou **19**.

**Princípio ou boa prática violada:**
Anti-pattern N+1 Select; eager loading (`joinedload`/`selectinload`) e agregação no banco (`GROUP BY`).

**Impacto:**
O número de queries cresce linearmente com o volume de dados, e os relatórios carregam a tabela inteira em memória.

**Justificativa da severidade:**
"Queries N+1" é o exemplo literal de MEDIUM no README.

**Direcionamento de melhoria:**
Usar `options(joinedload(Task.user), joinedload(Task.category))`, contagens com `func.count` + `group_by(Task.status)` / `group_by(Task.user_id)` e um filtro SQL para tarefas atrasadas.

---

### P3-07 — Duplicação da regra de atraso, da serialização e das validações

**Severidade:** MEDIUM

**Categoria:** Manutenibilidade

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/routes/report_routes.py`, `task-manager-api/models/task.py`, `task-manager-api/utils/helpers.py`

**Localização:** regra de atraso em `task_routes.py` 30–39, 71–80, 283–287; `user_routes.py` 171–180; `report_routes.py` 33–37 e 132–135; versão oficial em `models/task.py` 50–60. Serialização em `task_routes.py` 17–28 × `models/task.py` 23–36 e `user_routes.py` 162–169. Listas de status em `task_routes.py` 110 e 177, `models/task.py` 39, `helpers.py` 75 e 110. Regex de e-mail em `user_routes.py` 61 e 106, `helpers.py` 21. Validação de título em `task_routes.py` 96–100 e 167–170, `helpers.py` 64.

**Evidência:**

```python
# routes/task_routes.py — repetido com variações em 5 rotas
30 |             if t.due_date:
31 |                 if t.due_date < datetime.utcnow():
32 |                     if t.status != 'done' and t.status != 'cancelled':
33 |                         task_data['overdue'] = True
```

```python
# models/task.py — a mesma regra, já encapsulada e não utilizada
50 |     def is_overdue(self):
51 |         if self.due_date:
52 |             if self.due_date < datetime.utcnow():
53 |                 if self.status != 'done' and self.status != 'cancelled':
```

**Descrição técnica:**
A regra "tarefa atrasada" está reimplementada em **6 pontos** das rotas, além do método oficial `Task.is_overdue()`, que ninguém chama. `get_tasks` remonta campo a campo o mesmo dicionário de `Task.to_dict()`. A lista de status válidos aparece literal em 5 lugares, a regex de e-mail em 3 e a validação de título em 3.

**Princípio ou boa prática violada:**
DRY; fonte única da verdade para regras de domínio.

**Impacto:**
Mudar a definição de atraso (ex.: incluir um novo status final) exige alterar 7 lugares, com alta chance de as respostas de endpoints diferentes divergirem.

**Justificativa da severidade:**
"Duplicação de código" é o exemplo literal de MEDIUM no README. A causa estrutural (lógica nas rotas) está em P3-05, e aqui o foco é o custo concreto da repetição.

**Direcionamento de melhoria:**
Usar `Task.is_overdue()` e `Task.to_dict()` (incluindo `overdue`) em todas as rotas, e centralizar constantes e validações em um único módulo/schema.

---

### P3-08 — Tratamento de erros inadequado (`except:` genérico, entradas não validadas geram 500, sem handler central)

**Severidade:** MEDIUM

**Categoria:** Qualidade de Código / Confiabilidade

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/routes/report_routes.py`, `task-manager-api/utils/helpers.py`

**Localização:** `except:` sem tipo em `task_routes.py` 62, 137, 204, 236; `user_routes.py` 130, 149; `report_routes.py` 186, 207, 221; `helpers.py` 46, 49, 88. Entradas sem validação de tipo em `task_routes.py` 104/113, 182, 261, 264; `report_routes.py` 196–197; `user_routes.py` 125.

**Evidência:**

```python
# routes/task_routes.py
60 |         return jsonify(result), 200
61 |
62 |     except:
63 |         return jsonify({'error': 'Erro interno'}), 500
```

```python
# routes/task_routes.py — search_tasks
260 |     if priority:
261 |         tasks = tasks.filter(Task.priority == int(priority))
```

```python
# routes/report_routes.py — update_category: data pode ser None
196 |     data = request.get_json()
197 |     if 'name' in data:
```

**Descrição técnica:**
Há 12 blocos `except:` sem tipo, que capturam inclusive `KeyboardInterrupt`/`SystemExit` e escondem a causa (nada é registrado em log). Por outro lado, conversões e comparações sobre dados do cliente não são protegidas nem validadas: `int(priority)` com valor não numérico, `priority < 1` com string e `'name' in data` com `data = None` geram exceções não tratadas que viram **500**, quando deveriam ser **400**. `user.active = data['active']` aceita qualquer tipo. Não existe `@app.errorhandler` nem padronização do corpo de erro.

*Verificado em execução:* `GET /tasks/search?priority=abc` retornou **500** (`ValueError`), e `POST /tasks` com `"priority": "2"` retornou **500** (`TypeError: '<' not supported between instances of 'str' and 'int'`).

**Princípio ou boa prática violada:**
Capturar exceções específicas (PEP 8); validação de entrada na fronteira; tratamento de erros centralizado.

**Impacto:**
Erros do cliente aparecem como falhas do servidor, a depuração fica mais difícil (exceções engolidas sem log) e o contrato de erro é inconsistente.

**Justificativa da severidade:**
Corresponde aos exemplos de MEDIUM do README ("validações ausentes nas rotas" e problemas de padronização). Não compromete dados nem segurança diretamente.

**Direcionamento de melhoria:**
Validar a entrada com schemas (marshmallow, já declarado), capturar exceções específicas (`ValueError`, `SQLAlchemyError`), registrar com `logging` e criar error handlers globais que mapeiem exceções de domínio para 400/404/409.

---

### P3-09 — Uso de APIs depreciadas/legadas (`Query.get()` do SQLAlchemy e `datetime.utcnow()`)

**Severidade:** MEDIUM

**Categoria:** Manutenibilidade / Compatibilidade

**Arquivo:** `task-manager-api/routes/*.py`, `task-manager-api/models/*.py`, `task-manager-api/seed.py`, `task-manager-api/services/notification_service.py`, `task-manager-api/utils/helpers.py`

**Localização:** `Query.get()` em 16 ocorrências: `task_routes.py` 42, 51, 67, 117, 122, 158, 188, 195, 227; `user_routes.py` 29, 94, 136, 155; `report_routes.py` 105, 192, 213. `datetime.utcnow` em 22 ocorrências, entre elas `models/task.py` 15, 16, 52; `models/user.py` 14; `models/category.py` 11; `task_routes.py` 31, 72, 215, 285; `report_routes.py` 35, 42, 45, 71, 133; `user_routes.py` 172; `seed.py` 66–74; `notification_service.py` 35; `helpers.py` 38.

**Evidência:**

```python
# routes/task_routes.py
65 | @task_bp.route('/tasks/<int:task_id>', methods=['GET'])
66 | def get_task(task_id):
67 |     task = Task.query.get(task_id)
```

```python
# models/task.py
15 |     created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

**Descrição técnica:**
O `requirements.txt` fixa `flask-sqlalchemy==3.1.1`, que depende do SQLAlchemy 2.x. Nessa versão, `Query.get()` é uma API **legada** (substituída por `db.session.get(Model, id)`) e emite `LegacyAPIWarning`. Já `datetime.utcnow()` está **depreciado desde o Python 3.12** em favor de `datetime.now(datetime.UTC)`, porque retorna datetimes "naive" que facilitam erros de fuso.

*Verificado em execução (Python 3.14.5, SQLAlchemy 2.1.10):* foram emitidos `LegacyAPIWarning: The Query.get() method is considered legacy...` (ex.: `task_routes.py:42`) e `DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal...` (ex.: `report_routes.py:35`).

**Princípio ou boa prática violada:**
Manter dependências em APIs suportadas; uso de datetimes com timezone.

**Impacto:**
A remoção futura dessas APIs quebraria praticamente todos os endpoints (16 pontos de leitura por ID) e os defaults de timestamp dos três models. Comparações entre datetimes naive e aware geram `TypeError` em uma migração parcial.

**Justificativa da severidade:**
O README não classifica APIs depreciadas explicitamente. Foi enquadrado como **MEDIUM** (padronização/manutenção) porque hoje a aplicação funciona normalmente (só emite avisos), mas a abrangência é alta (38 ocorrências em 9 arquivos) e a remoção é anunciada. Este item atende ao requisito de detecção de APIs depreciadas que a Skill precisará cobrir.

**Direcionamento de melhoria:**
Substituir `Model.query.get(id)` por `db.session.get(Model, id)` (ou `db.get_or_404`) e `datetime.utcnow` por `lambda: datetime.now(timezone.utc)` com colunas `DateTime(timezone=True)`.

---

### P3-10 — Imports não utilizados e dependências declaradas sem uso

**Severidade:** LOW

**Categoria:** Qualidade de Código

**Arquivo:** `task-manager-api/app.py`, `task-manager-api/routes/*.py`, `task-manager-api/utils/helpers.py`, `task-manager-api/models/task.py`, `task-manager-api/requirements.txt`

**Localização:** `app.py` linha 7; `task_routes.py` linha 7; `user_routes.py` linha 6; `report_routes.py` linhas 7–8; `helpers.py` linhas 3–7; `models/task.py` linha 3; `requirements.txt` linhas 4–6

**Evidência:**

```python
# app.py
7 | import os, sys, json, datetime        # apenas datetime é usado
# routes/task_routes.py
7 | import json, os, sys, time            # nenhum é usado
# routes/user_routes.py
6 | import hashlib, json, re              # apenas re é usado
# routes/report_routes.py
7 | from utils.helpers import format_date, calculate_percentage   # importados e nunca chamados
8 | import json
```

**Descrição técnica:**
Vários módulos importam bibliotecas que não usam (`os`, `sys`, `json`, `time`, `hashlib`, `math`). `report_routes.py` importa `format_date` e `calculate_percentage` mas recalcula percentuais inline (linhas 67 e 151). `requirements.txt` declara `marshmallow`, `requests` e `python-dotenv`, que nenhum arquivo importa.

**Princípio ou boa prática violada:**
Clean Code; PEP 8 (imports); higiene de dependências.

**Impacto:**
Ruído na leitura, falsa sinalização de uso (ex.: `hashlib` nas rotas sugere hashing ali) e dependências extras para instalar e auditar.

**Justificativa da severidade:**
Problema de legibilidade/higiene sem efeito funcional, por isso LOW.

**Direcionamento de melhoria:**
Remover imports e dependências sem uso (ou passar a usá-las, como marshmallow para P3-08) e aplicar ruff/flake8 no CI.

---

### P3-11 — Magic numbers e strings apesar de constantes já definidas

**Severidade:** LOW

**Categoria:** Legibilidade / Manutenibilidade

**Arquivo:** `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/report_routes.py`, `task-manager-api/routes/user_routes.py`, `task-manager-api/utils/helpers.py`

**Localização:** constantes definidas em `helpers.py` 110–116; literais em `task_routes.py` 96–100, 104, 110, 113–114, 177, 182; `report_routes.py` 24–28, 84–88, 129; `user_routes.py` 64, 71, 115, 120

**Evidência:**

```python
# utils/helpers.py — constantes definidas...
110 | VALID_STATUSES = ['pending', 'in_progress', 'done', 'cancelled']
111 | VALID_ROLES = ['user', 'admin', 'manager']
112 | MAX_TITLE_LENGTH = 200
```

```python
# routes/report_routes.py — ...mas o código usa literais e um mapeamento implícito
24 |     p1 = Task.query.filter_by(priority=1).count()
...
129 |         if t.priority <= 2:
```

**Descrição técnica:**
O projeto já define constantes de domínio em `helpers.py`, mas as rotas usam literais: limites de título (3/200), prioridade (1–5, padrão 3), "alta prioridade" como `<= 2`, senha mínima (4) e listas de status e papéis. Em `report_routes.py` 84–88, o significado das prioridades (1 = critical … 5 = minimal) só existe implicitamente naquele dicionário.

**Princípio ou boa prática violada:**
Evitar magic numbers; enums de domínio (`TaskStatus`, `Priority`).

**Impacto:**
O significado dos números fica obscuro, e as mesmas regras divergem quando uma cópia é alterada.

**Justificativa da severidade:**
"Magic numbers soltos pelo código" é o exemplo literal de LOW no README.

**Direcionamento de melhoria:**
Criar enums (`TaskStatus`, `Priority`, `Role`) e usar as constantes centralizadas em validações e relatórios.

---

### P3-12 — Condicionais verbosas, checagem de tipo não idiomática e `print` como log

**Severidade:** LOW

**Categoria:** Legibilidade

**Arquivo:** `task-manager-api/models/task.py`, `task-manager-api/models/user.py`, `task-manager-api/routes/task_routes.py`, `task-manager-api/routes/user_routes.py`

**Localização:** `models/task.py` 38–60; `models/user.py` 34–38; `task_routes.py` 141 e 210; `print` em `task_routes.py` 149, 153, 219, 234 e `user_routes.py` 83, 89, 147

**Evidência:**

```python
# models/user.py
34 |     def is_admin(self):
35 |         if self.role == 'admin':
36 |             return True
37 |         else:
38 |             return False
```

```python
# routes/task_routes.py
141 |         if type(tags) == list:
```

**Descrição técnica:**
Métodos booleanos usam `if/else` para devolver `True`/`False` em vez de retornar a expressão (`return self.role == 'admin'`). `is_overdue` tem 3 níveis de `if` aninhados. A checagem `type(x) == list` em vez de `isinstance` rejeita subclasses e não é idiomática. O registro de eventos usa `print` em vez de `logging`.

**Princípio ou boa prática violada:**
Clean Code / Zen of Python ("Flat is better than nested"); PEP 8 (`isinstance`); uso de `logging`.

**Impacto:**
Código mais longo e difícil de ler, e logs sem nível nem controle.

**Justificativa da severidade:**
Melhoria de legibilidade sem impacto funcional, por isso LOW.

**Direcionamento de melhoria:**
Simplificar para expressões booleanas diretas e guard clauses, usar `isinstance` e adotar `logging` configurado.

---

### 5.4 Resumo quantitativo — task-manager-api

| Severidade | Qtd. | IDs |
|---|---:|---|
| CRITICAL | 2 | P3-01, P3-02 |
| HIGH | 3 | P3-03, P3-04, P3-05 |
| MEDIUM | 4 | P3-06, P3-07, P3-08, P3-09 |
| LOW | 3 | P3-10, P3-11, P3-12 |
| **Total** | **12** | Mínimo exigido **atendido** |

**APIs depreciadas:** **sim**, ver P3-09 (`Query.get()` legado no SQLAlchemy 2.x e `datetime.utcnow()` depreciado desde Python 3.12).

---

## 6. Consolidado da análise

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total | Mínimo atendido? |
|---|---|---:|---:|---:|---:|---:|:---:|
| code-smells-project | Python / Flask 3.1.1 / sqlite3 | 4 | 2 | 4 | 3 | **13** | ✅ |
| ecommerce-api-legacy | Node.js / Express 4 / sqlite3 | 4 | 3 | 4 | 3 | **14** | ✅ |
| task-manager-api | Python / Flask 3.0 / SQLAlchemy | 2 | 3 | 4 | 3 | **12** | ✅ |
| **Total** | | **10** | **8** | **12** | **9** | **39** | |

### Mapa de padrões recorrentes (insumo para o catálogo da Skill)

| Padrão | P1 | P2 | P3 | Sinal de detecção observado |
|---|:---:|:---:|:---:|---|
| Credenciais/segredos hardcoded | P1-03 | P2-02 | P3-01 | Literais em `SECRET_KEY`, `*Pass`, `*_password`, `*Key`; ausência de `os.environ`/`process.env` |
| Armazenamento inseguro de senha | P1-04 | P2-04 | P3-02 | Coluna de senha gravada sem hash; `md5`/`base64` em função de "hash" |
| Exposição de dados sensíveis na resposta/log | P1-03, P1-04 | P2-03 | P3-03 | Campo `senha`/`password`/`secret_key` em dict de resposta; `console.log`/`print` com cartão ou chave |
| SQL Injection | P1-01 | — | — | Concatenação `"... '" + var + "'"` em `execute()` |
| Ausência de autenticação/autorização | P1-02 | P2-05 | P3-04 | Rotas `/admin/*` e `DELETE` sem middleware/decorator; token fake |
| God Class / mistura de camadas | P1-05 | P2-01 | P3-05 | Arquivo ou classe com SQL + regras + roteamento; services/utils sem referência |
| Estado global mutável / sem DI | P1-06 | P2-11 | — | `global x`; objeto mutável exportado em módulo |
| Falta de transação em fluxo multi-escrita | (P1-06) | P2-06 | — | Vários INSERT/UPDATE dependentes sem `BEGIN/COMMIT` |
| N+1 queries | P1-07 | P2-08 | P3-06 | Query dentro de `for`/`forEach` sobre resultado de outra query |
| Validação de entrada ausente | P1-08 | P2-07 | P3-08 | Apenas checagem de presença; comparações/conversões sobre dados crus |
| Tratamento de erro inadequado | P1-09 | P2-09 | P3-08 | `except Exception` devolvendo `str(e)`; `except:`; `err` ignorado em callback |
| Duplicação de código | P1-10 | — | P3-07 | Blocos de serialização/validação idênticos em várias funções |
| Integridade referencial | — | P2-10 | — | `DELETE` de entidade pai sem cascade/FK |
| APIs depreciadas | — | — | P3-09 | `Model.query.get(`, `datetime.utcnow` |
| Magic numbers/strings | P1-11 | P2-14 | P3-11 | Literais numéricos de regra; listas de domínio inline |
| Nomenclatura / código morto / imports | P1-13 | P2-12, P2-13 | P3-10 | Nomes de 1 letra; `id` sombreado; imports/exports sem uso |
| `print`/`console.log` como logging | P1-12 | (P2-03) | P3-12 | `print(`/`console.log(` em fluxo de negócio |

---

## 7. Considerações finais

**code-smells-project** é o caso mais grave de segurança. A combinação de SQL Injection generalizado (P1-01), um console SQL público (P1-02), senhas em texto puro devolvidas por GET (P1-04) e a `SECRET_KEY` publicada no `/health` (P1-03) torna os dados da aplicação acessíveis a qualquer cliente sem esforço. Arquiteturalmente, a divisão em `app/controllers/models` é nominal: regras de negócio, persistência e efeitos colaterais estão misturados (P1-05) e apoiados em uma conexão global mutável (P1-06). É o cenário de "monolito desestruturado" previsto pelo curso.

**ecommerce-api-legacy** concentra o problema arquitetural mais claro do conjunto: uma God Class (`AppManager`) que é ao mesmo tempo banco, schema, seed, rotas e regras de negócio (P2-01). Em segurança, chama atenção o registro do número de cartão e da chave live em log (P2-03) e um "hash" de senha que colide para qualquer par de senhas com o mesmo prefixo (P2-04). O estilo em callbacks aninhados, sem transação nem tratamento de erro, causa problemas concretos de confiabilidade: inconsistência no checkout (P2-06) e queda do processo inteiro com um único payload malformado, levando junto todos os dados em memória (P2-07).

**task-manager-api** mostra que ter pastas por camada não garante arquitetura adequada. Models, services e utils existem, mas a lógica real está nas rotas, enquanto validadores, regras de domínio e o serviço de notificação ficam sem uso (P3-05). Isso leva a duplicação sistemática (P3-07) e a N+1 em quase todas as listagens (P3-06). Os problemas de segurança são de outra natureza que os dos demais projetos (MD5, hash exposto, ausência de autorização com auto-promoção a admin), e é o único projeto com uso comprovado de APIs depreciadas (P3-09).

**Padrões transversais.** Os três projetos compartilham: segredos hardcoded, armazenamento inseguro de senhas, ausência de autenticação/autorização, validação de entrada apenas de presença, tratamento de erros inconsistente, N+1 e magic values. Como os padrões se repetem em stacks diferentes (Python com SQL manual, Python com ORM e Node com callbacks), a Skill pode ser agnóstica de tecnologia desde que o catálogo descreva **sinais de detecção conceituais** com exemplos por linguagem (ver tabela do §6). A diferença entre os projetos está no **ponto de partida da refatoração**: no projeto 1 é preciso separar camadas a partir de módulos misturados; no projeto 2, decompor uma única classe; no projeto 3, conectar e consolidar camadas que já existem, mas estão subutilizadas.

---

## 8. Checklist de conformidade

### Requisitos do README original — "1. Análise Manual dos Projetos"

- [x] `code-smells-project/` analisado (Python/Flask — E-commerce): 13 problemas
- [x] `ecommerce-api-legacy/` analisado (Node.js/Express — LMS com checkout): 14 problemas
- [x] `task-manager-api/` analisado (Python/Flask — Task Manager): 12 problemas
- [x] Mínimo de 5 problemas por projeto
- [x] ≥ 1 CRITICAL ou HIGH por projeto (P1: 6 · P2: 7 · P3: 5)
- [x] ≥ 2 MEDIUM por projeto (P1: 4 · P2: 4 · P3: 4)
- [x] ≥ 2 LOW por projeto (P1: 3 · P2: 3 · P3: 3)
- [x] Lista de problemas por projeto (§3.3, §4.3, §5.3)
- [x] Classificação por severidade conforme a escala do curso (§2.3)
- [x] Justificativa de relevância de cada problema (campos "Impacto" e "Justificativa da severidade")
- [x] Foco nos problemas de maior impacto arquitetural (dica do README, linha 143)
- [x] APIs depreciadas investigadas nos três projetos (encontradas apenas no P3; ausência registrada nos P1 e P2)

### Requisitos desta etapa

- [x] README original lido integralmente antes da análise, e requisitos resumidos
- [x] Projetos localizados e nomes/diretórios confirmados
- [x] Cada projeto caracterizado (linguagem, framework, persistência, entrada, fluxos)
- [x] Cada problema com arquivo, linhas, trecho de código, descrição técnica, princípio violado, impacto, justificativa de severidade e direcionamento de melhoria
- [x] Números de linha conferidos com os arquivos atuais
- [x] Evidências retiradas exclusivamente do código dos projetos (testes dinâmicos apenas como confirmação, em cópias fora do repositório)
- [x] Sem problemas duplicados com nomes diferentes. Itens relacionados mas distintos estão separados com justificativa (ex.: P3-02 × P3-03, P2-02 × P2-03, P2-07 × P2-09)
- [x] Recomendações restritas ao campo "Direcionamento de melhoria"
- [x] Nenhum arquivo-fonte modificado, nenhuma refatoração executada, Skill não criada
- [x] Nenhum arquivo existente removido, renomeado ou reorganizado
