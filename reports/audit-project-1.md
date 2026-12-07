================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python (versão não fixada; ambiente local 3.14.5) + Flask 3.1.1 + SQLite em arquivo (`loja.db`) / SQL manual (sqlite3)
Files:   4 analyzed | ~780 lines of code
Date:    2026-12-06
Skill:   refactor-arch

## 1. Caracterização do projeto

| Item | Valor |
|---|---|
| Linguagem | Python — versão não declarada (sem `pyproject`, `.python-version` ou `runtime.txt`); ambiente local: 3.14.5 |
| Framework | Flask 3.1.1 (pinado em `requirements.txt`, sem lockfile) |
| Dependências relevantes | `flask==3.1.1`, `flask-cors==5.0.1` (usado em `app.py:9`, origem liberada para qualquer domínio). Nenhuma lib de validação, autenticação, logging ou `.env`. Nenhuma dependência declarada sem uso. |
| Banco de dados | SQLite em arquivo (`loja.db`) via `sqlite3` com SQL manual montado por concatenação; schema e seed criados dentro de `get_db()` (`database.py:7-86`) na primeira chamada |
| Ponto de entrada / comando | `app.py` — `pip install -r requirements.txt && python app.py` (host `0.0.0.0`, porta 5000, `debug=True`) |
| Domínio | API de e-commerce (loja) — produtos, usuários, pedidos/itens de pedido e relatório de vendas |
| Endpoints | 19 — produtos (6), usuários (3), login (1), pedidos (4), relatório (1), health (1), índice `/` (1), admin (2: `/admin/reset-db`, `/admin/query`) |
| Tabelas / entidades | `produtos`, `usuarios` (campo `senha` em texto puro), `pedidos`, `itens_pedido` — nenhuma FK declarada |

### Inventário de endpoints

| Método | Caminho | Handler | Arquivo:linha | Observações |
|---|---|---|---|---|
| GET | /produtos | `listar_produtos` | `app.py:11` → `controllers.py:5` | público |
| GET | /produtos/busca | `buscar_produtos` | `app.py:12` → `controllers.py:111` | `q`, `categoria`, `preco_min`, `preco_max` → SQL concatenado |
| GET | /produtos/<int:id> | `buscar_produto` | `app.py:13` → `controllers.py:14` | |
| POST | /produtos | `criar_produto` | `app.py:14` → `controllers.py:24` | sem autenticação |
| PUT | /produtos/<int:id> | `atualizar_produto` | `app.py:15` → `controllers.py:64` | sem autenticação |
| DELETE | /produtos/<int:id> | `deletar_produto` | `app.py:16` → `controllers.py:98` | sem autenticação, destrutivo |
| GET | /usuarios | `listar_usuarios` | `app.py:18` → `controllers.py:128` | devolve senhas |
| GET | /usuarios/<int:id> | `buscar_usuario` | `app.py:19` → `controllers.py:136` | devolve senha |
| POST | /usuarios | `criar_usuario` | `app.py:20` → `controllers.py:146` | |
| POST | /login | `login` | `app.py:21` → `controllers.py:167` | SQL concatenado; não emite credencial |
| POST | /pedidos | `criar_pedido` | `app.py:23` → `controllers.py:188` | fluxo de receita |
| GET | /pedidos | `listar_todos_pedidos` | `app.py:24` → `controllers.py:229` | todos os pedidos de todos os usuários |
| GET | /pedidos/usuario/<int:usuario_id> | `listar_pedidos_usuario` | `app.py:25` → `controllers.py:222` | |
| PUT | /pedidos/<int:pedido_id>/status | `atualizar_status_pedido` | `app.py:26` → `controllers.py:237` | sem autenticação |
| GET | /relatorios/vendas | `relatorio_vendas` | `app.py:28` → `controllers.py:257` | dados financeiros públicos |
| GET | /health | `health_check` | `app.py:30` → `controllers.py:264` | devolve `secret_key` |
| GET | / | `index` | `app.py:32` | |
| POST | /admin/reset-db | `reset_database` | `app.py:47` | apaga todas as tabelas, sem autenticação |
| POST | /admin/query | `executar_query` | `app.py:59` | executa SQL arbitrário, sem autenticação |

### Responsabilidades por arquivo

| Arquivo | Linhas | Responsabilidades encontradas | Domínios |
|---|---|---|---|
| `app.py` | 88 | Configuração (segredo, debug), registro de rotas, handlers administrativos com SQL direto, boot | todos |
| `controllers.py` | 292 | HTTP, validação, "notificações" via `print`, serialização, SQL direto (`health_check`) | produtos, usuários, pedidos, relatórios, sistema |
| `models.py` | 314 | Persistência (SQL concatenado), mapeamento linha→dict, regras de negócio (total/estoque do pedido, faixas de desconto) | produtos, usuários, pedidos, relatórios |
| `database.py` | 86 | Conexão global, DDL do schema, seed com senhas em texto puro | infraestrutura |

## 2. Visão geral da arquitetura

**Monolito plano com separação nominal**: existem arquivos chamados `controllers.py` e `models.py`, mas não há camada de serviço, de configuração, de validação nem de serialização. `controllers.py` mistura HTTP, validação, efeitos colaterais (notificações simuladas) e, em `health_check`, SQL direto; `models.py` concentra o SQL de todos os domínios **e** as regras de negócio (cálculo do total do pedido, baixa de estoque, faixas de desconto do relatório). `app.py` registra as rotas, mas também contém handlers administrativos que executam SQL diretamente. Todos os módulos dependem de uma conexão SQLite global (`database.py:4`) cuja obtenção cria o schema e popula o seed. Não existem autenticação, error handler central, transações com rollback, injeção de dependência nem logging configurado.

Fluxo típico: `POST /pedidos → app.add_url_rule → controllers.criar_pedido (validação de presença) → models.criar_pedido (SELECT por item → INSERT pedido → INSERT item + UPDATE estoque por item, SQL concatenado) → conexão global get_db() → commit → print("ENVIANDO EMAIL...") → jsonify`

## 3. Summary

CRITICAL: 5 | HIGH: 5 | MEDIUM: 4 | LOW: 5 | Total: 19

| ID | Severidade | Anti-pattern | Arquivo principal | Altera contrato |
|---|---|---|---|---|
| F-01 | CRITICAL | Unsafe Administrative / Debug Endpoints (AP-07) | `app.py` | Sim |
| F-02 | CRITICAL | SQL Injection (AP-02) | `models.py` | Não |
| F-03 | CRITICAL | Sensitive Data Exposure in Responses (AP-04) | `models.py`, `controllers.py` | Sim |
| F-04 | CRITICAL | Insecure Password Storage (AP-03) | `models.py`, `database.py` | Não |
| F-05 | CRITICAL | Hardcoded Secrets & Insecure Configuration (AP-01) | `app.py` | Não |
| F-06 | HIGH | Missing Transaction Management (AP-13) | `models.py` | Não |
| F-07 | HIGH | Insufficient Input Validation — corrompe dados financeiros (AP-16) | `controllers.py` | Não |
| F-08 | HIGH | Broken Access Control (AP-06) | `app.py` | Sim |
| F-09 | HIGH | Mixed Responsibilities (AP-09) | `models.py`, `controllers.py` | Não |
| F-10 | HIGH | Global Mutable State + Hidden Initialization Side Effects (AP-11, AP-12) | `database.py` | Não |
| F-11 | MEDIUM | Improper Error Handling (AP-17) | `controllers.py` | Sim |
| F-12 | MEDIUM | Code Duplication (AP-18) | `models.py`, `controllers.py` | Não |
| F-13 | MEDIUM | N+1 Queries (AP-14) | `models.py` | Não |
| F-14 | MEDIUM | Missing Referential Integrity / Unsafe Delete (AP-15) | `database.py`, `models.py` | Sim |
| F-15 | LOW | Improper Logging + e-mail em log (AP-23, AP-05) | `controllers.py` | Não |
| F-16 | LOW | Magic Numbers & Strings (AP-20) | `controllers.py`, `models.py` | Não |
| F-17 | LOW | Dead Code (AP-21) | `database.py`, `models.py` | Não |
| F-18 | LOW | Poor Naming (AP-22) | `controllers.py`, `models.py` | Não |
| F-19 | LOW | Convoluted / Non-idiomatic Code (AP-24) | `controllers.py`, `models.py` | Não |

## 4. Problemas prioritários

1. **F-01** — `POST /admin/query` executa qualquer SQL e `POST /admin/reset-db` apaga o banco, ambos públicos: comprometimento e perda total de dados com uma requisição.
2. **F-02** — SQL injection em `/login` permite autenticar sem senha (`' OR '1'='1`) e em `/produtos/busca` permite ler a tabela `usuarios`.
3. **F-03 / F-04** — senhas armazenadas em texto puro e devolvidas por `GET /usuarios`; `GET /health` devolve a `SECRET_KEY`.
4. **F-06 / F-07** — o fluxo de pedido não é atômico e aceita quantidade negativa, gerando total negativo e estoque inflado no faturamento.
5. **F-10 / F-09** — a conexão global com schema/seed embutidos e a mistura de regras em `models.py` bloqueiam a introdução de transações, testes e camadas de serviço.

## 5. Findings

### [CRITICAL] F-01 — Endpoints administrativos de execução de SQL e reset do banco (AP-07)

- **Categoria:** Segurança
- **Arquivo:** `app.py:59-78` (adicionais: `app.py:47-57`)
- **Localização:** `executar_query()` — `POST /admin/query`; `reset_database()` — `POST /admin/reset-db`
- **Evidência:**

  ```python
  47 | @app.route("/admin/reset-db", methods=["POST"])
  48 | def reset_database():
  49 |     db = get_db()
  50 |     cursor = db.cursor()
  51 |     cursor.execute("DELETE FROM itens_pedido")
  52 |     cursor.execute("DELETE FROM pedidos")
  53 |     cursor.execute("DELETE FROM produtos")
  54 |     cursor.execute("DELETE FROM usuarios")
  55 |     db.commit()
  ...
  59 | @app.route("/admin/query", methods=["POST"])
  60 | def executar_query():
  61 |     dados = request.get_json()
  62 |     query = dados.get("sql", "")
  ...
  69 |         cursor.execute(query)
  70 |         if query.strip().upper().startswith("SELECT"):
  ```

- **Descrição técnica:** `executar_query` lê o campo `sql` do corpo e o executa sem restrição; se começar com `SELECT`, devolve as linhas, caso contrário faz `commit`. `reset_database` executa `DELETE FROM` em todas as tabelas. Nenhuma das duas rotas tem autenticação, flag de ambiente ou bloqueio em produção, e ambas acessam a persistência direto da rota.
- **Princípio violado:** OWASP A01:2021 e A05:2021; menor privilégio; separação entre ferramentas operacionais e API pública.
- **Impacto:** qualquer cliente pode ler todas as senhas (`SELECT * FROM usuarios`), alterar preços/estoques, criar administradores, apagar tabelas (`DROP TABLE`) ou zerar o banco inteiro com uma única requisição.
- **Justificativa da severidade:** CRITICAL — "execução arbitrária de SQL ou destruição total de dados sem autenticação" (catálogo AP-07) e regra de escalonamento 3.1 (explorável sem autenticação, permite execução arbitrária).
- **Direcionamento de melhoria:** remover `POST /admin/query`; mover o reset para um comando de CLI (`flask reset-db`) / script fora da API HTTP (RP-07).
- **Altera contrato:** Sim — `POST /admin/query` e `POST /admin/reset-db` deixam de existir na API HTTP (reset passa a ser comando de CLI).

---

### [CRITICAL] F-02 — SQL Injection em todo o acesso a dados (AP-02)

- **Categoria:** Segurança
- **Arquivo:** `models.py:109-111` (adicionais: `models.py:289-297`, `models.py:47-50`, `models.py:57-61`, `models.py:126-129`, `models.py:279-281`, `models.py:148-151`, `models.py:157-166`, `models.py:28`, `models.py:68`, `models.py:92`, `models.py:140`, `models.py:155`, `models.py:174`, `models.py:188`, `models.py:192`, `models.py:220`, `models.py:224`)
- **Localização:** `login_usuario()` (`POST /login`), `buscar_produtos()` (`GET /produtos/busca`), `criar_produto()`/`atualizar_produto()` (`POST`/`PUT /produtos`), `criar_usuario()` (`POST /usuarios`), `criar_pedido()` (`POST /pedidos`), `atualizar_status_pedido()` e todas as consultas por ID
- **Evidência:**

  ```python
  105 | def login_usuario(email, senha):
  ...
  109 |     cursor.execute(
  110 |         "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
  111 |     )
  ...
  289 |     query = "SELECT * FROM produtos WHERE 1=1"
  290 |     if termo:
  291 |         query += " AND (nome LIKE '%" + termo + "%' OR descricao LIKE '%" + termo + "%')"
  292 |     if categoria:
  293 |         query += " AND categoria = '" + categoria + "'"
  ...
  126 |     cursor.execute(
  127 |         "INSERT INTO usuarios (nome, email, senha, tipo) VALUES ('" +
  128 |         nome + "', '" + email + "', '" + senha + "', '" + tipo + "')"
  129 |     )
  ```

- **Descrição técnica:** todas as consultas de `models.py` são montadas por concatenação. Texto livre vindo do cliente chega ao SQL em: `email`/`senha` (`controllers.py:170-171` → login), `q`/`categoria` (`controllers.py:113-114` → busca), `nome`/`descricao`/`categoria` (`controllers.py:37-41`, `81-85` → criar/atualizar produto; no update a categoria nem passa por whitelist), `nome`/`email`/`senha` (`controllers.py:153-155` → criar usuário), `produto_id`/`quantidade`/`usuario_id` de `POST /pedidos` (JSON sem conversão de tipo, `controllers.py:195-196`). IDs de rota (`<int:id>`) são convertidos pelo Flask, mas seguem o mesmo padrão inseguro (latente). O driver suporta `?` e o próprio projeto o usa no seed (`database.py:71`, `database.py:81`).
- **Princípio violado:** OWASP A03:2021 (Injection); queries parametrizadas.
- **Impacto:** login sem senha com `email = "admin@loja.com' --"`; `GET /produtos/busca?q=' UNION SELECT ...` extrai a tabela `usuarios` (com senhas em claro, F-04); inserções/atualizações podem alterar qualquer registro. Também quebra entradas legítimas com apóstrofo (ex.: produto `Monitor 27''`).
- **Justificativa da severidade:** CRITICAL — "SQL Injection" é exemplo literal da escala do curso; entrada externa livre, rotas públicas, inclusive a de autenticação.
- **Direcionamento de melhoria:** parâmetros vinculados (`?`) em todas as consultas; filtros dinâmicos montados por lista de cláusulas + lista de parâmetros; acesso a dados centralizado em models/repositórios parametrizados (RP-02).
- **Altera contrato:** Não

---

### [CRITICAL] F-03 — Senhas em claro e segredo de configuração nas respostas (AP-04)

- **Categoria:** Segurança
- **Arquivo:** `models.py:79-86` (adicionais: `models.py:95-102`, `controllers.py:285-289`)
- **Localização:** `get_todos_usuarios()` (`GET /usuarios`), `get_usuario_por_id()` (`GET /usuarios/<id>`), `health_check()` (`GET /health`)
- **Evidência:**

  ```python
  79 |         result.append({
  80 |             "id": row["id"],
  81 |             "nome": row["nome"],
  82 |             "email": row["email"],
  83 |             "senha": row["senha"],
  ...
  285 |             "versao": "1.0.0",
  286 |             "ambiente": "producao",
  287 |             "db_path": "loja.db",
  288 |             "debug": True,
  289 |             "secret_key": "minha-chave-super-secreta-123"
  ```

- **Descrição técnica:** os dois serializadores de usuário incluem o campo `senha` (texto puro, F-04) e são devolvidos por rotas públicas. O `login_usuario` (`models.py:114-119`) omite a senha, o que evidencia que a exposição nas outras rotas não é intencional. `GET /health` devolve a `SECRET_KEY`, o caminho do banco e a flag de debug.
- **Princípio violado:** OWASP A01/A02:2021 (Excessive Data Exposure); separação entre entidade de persistência e DTO de resposta; minimização de dados (LGPD).
- **Impacto:** qualquer cliente obtém e-mail e senha em claro de todos os usuários, incluindo o administrador (`admin@loja.com` / `admin123`), e a chave de assinatura do Flask. Combina-se com F-04 (senhas sem hash) e F-05 (segredo literal).
- **Justificativa da severidade:** CRITICAL — "senha em claro, segredo de configuração na resposta" (catálogo AP-04); rotas públicas.
- **Direcionamento de melhoria:** serializador de usuário com lista explícita de campos públicos (`id, nome, email, tipo, criado_em`); `health` devolvendo apenas status e contagens (RP-04).
- **Altera contrato:** Sim — campo `senha` deixa de existir em `GET /usuarios` e `GET /usuarios/<id>`; campos `secret_key`, `db_path`, `debug` e `ambiente` saem de `GET /health`.

---

### [CRITICAL] F-04 — Senhas armazenadas e comparadas em texto puro (AP-03)

- **Categoria:** Segurança
- **Arquivo:** `models.py:122-131` (adicionais: `models.py:109-111`, `database.py:75-83`, `controllers.py:157-158`)
- **Localização:** `criar_usuario()`, `login_usuario()`, seed em `get_db()`
- **Evidência:**

  ```python
  122 | def criar_usuario(nome, email, senha, tipo="cliente"):
  ...
  127 |         "INSERT INTO usuarios (nome, email, senha, tipo) VALUES ('" +
  128 |         nome + "', '" + email + "', '" + senha + "', '" + tipo + "')"
  ...
  110 |         "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"
  ...
  76 |                 ("Admin", "admin@loja.com", "admin123", "admin"),
  77 |                 ("João Silva", "joao@email.com", "123456", "cliente"),
  ```

- **Descrição técnica:** a senha recebida é gravada sem qualquer hash e verificada por igualdade no SQL. O seed grava senhas triviais em texto puro. A única política é presença (`controllers.py:157`).
- **Princípio violado:** OWASP A02:2021 (Cryptographic Failures); OWASP Password Storage Cheat Sheet.
- **Impacto:** qualquer leitura do banco (backup, F-01, F-02, F-03) revela todas as senhas, reutilizáveis em outros serviços.
- **Justificativa da severidade:** CRITICAL — "texto puro" (catálogo AP-03).
- **Direcionamento de melhoria:** `werkzeug.security.generate_password_hash`/`check_password_hash` (já instalado com o Flask, sem nova dependência); busca por e-mail + verificação do hash; seed com hashes; migração das senhas em claro existentes no boot (RP-03).
- **Altera contrato:** Não (o login continua aceitando e-mail/senha; mesmas respostas).

---

### [CRITICAL] F-05 — Segredo e configuração sensível fixos no código (AP-01)

- **Categoria:** Segurança
- **Arquivo:** `app.py:7-8` (adicionais: `app.py:88`, `controllers.py:287-289`, `database.py:5`)
- **Localização:** configuração do app e boot
- **Evidência:**

  ```python
  7 | app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
  8 | app.config["DEBUG"] = True
  9 | CORS(app)
  ...
  88 |     app.run(host="0.0.0.0", port=5000, debug=True)
  ```

- **Descrição técnica:** chave de assinatura literal, debug ligado e bind em todas as interfaces, sem nenhuma leitura de ambiente no projeto (nenhum `os.getenv`/`os.environ`). O caminho do banco (`database.py:5`) e a porta também são fixos. Com `debug=True`, o debugger interativo do Werkzeug fica acessível na rede. CORS liberado para qualquer origem.
- **Princípio violado:** Twelve-Factor III (Config); OWASP A05:2021.
- **Impacto:** a chave está no repositório (e é exposta por F-03); o debugger permite execução de código em caso de erro; impossível configurar ambientes diferentes sem editar código.
- **Justificativa da severidade:** CRITICAL — "credenciais hardcoded" é exemplo literal do curso (chave de assinatura de sessão literal sem override).
- **Direcionamento de melhoria:** módulo `config.py` lendo variáveis de ambiente, debug desligado por padrão, host/porta/caminho do banco configuráveis, `.env.example` documentado; recomendar rotação da chave (RP-01).
- **Altera contrato:** Não (comando `python app.py` preservado; porta 5000 por padrão).

---

### [HIGH] F-06 — Criação de pedido sem transação atômica nem rollback (AP-13)

- **Categoria:** Dados
- **Arquivo:** `models.py:133-169`
- **Localização:** `criar_pedido()` — `POST /pedidos`
- **Evidência:**

  ```python
  139 |     for item in itens:
  140 |         cursor.execute("SELECT * FROM produtos WHERE id = " + str(item["produto_id"]))
  ...
  144 |         if produto["estoque"] < item["quantidade"]:
  ...
  148 |     cursor.execute(
  149 |         "INSERT INTO pedidos (usuario_id, status, total) VALUES (" +
  ...
  154 |     for item in itens:
  ...
  157 |         cursor.execute(
  158 |             "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (" +
  ...
  163 |         cursor.execute(
  164 |             "UPDATE produtos SET estoque = estoque - " + str(item["quantidade"]) +
  ...
  168 |     db.commit()
  ```

- **Descrição técnica:** 1 + 2N escritas dependentes, com um único `commit` no final e **nenhum `rollback`**. Como a conexão é global e compartilhada (F-10), se uma exceção ocorrer no meio do laço (ex.: item sem `quantidade` → `KeyError`), as escritas já executadas ficam pendentes na conexão e são efetivadas pelo próximo `commit()` de **qualquer** outra requisição. A verificação de estoque (linha 144) e a baixa (linha 163) não são isoladas: duas requisições concorrentes podem vender o mesmo estoque.
- **Princípio violado:** atomicidade (ACID); Unit of Work.
- **Impacto:** pedidos sem itens, estoque baixado sem pedido, estoque negativo por venda concorrente — inconsistência no fluxo principal de receita.
- **Justificativa da severidade:** HIGH — regra 3.1 "fluxo principal de receita com escritas dependentes sem transação".
- **Direcionamento de melhoria:** transação explícita no serviço de pedidos (`with conn:` / `BEGIN IMMEDIATE` + rollback em erro), validação completa antes de escrever, baixa condicional de estoque (`UPDATE ... WHERE estoque >= ?`) (RP-12).
- **Altera contrato:** Não

---

### [HIGH] F-07 — Validação de entrada insuficiente, com corrupção de dados financeiros (AP-16)

- **Categoria:** Qualidade
- **Arquivo:** `controllers.py:195-201` (adicionais: `controllers.py:43-46`, `controllers.py:72-90`, `controllers.py:118-121`, `controllers.py:169-171`, `controllers.py:239-240`, `controllers.py:153-158`, `app.py:61-62`)
- **Localização:** `criar_pedido`, `criar_produto`, `atualizar_produto`, `buscar_produtos`, `login`, `atualizar_status_pedido`, `criar_usuario`, `executar_query`
- **Evidência:**

  ```python
  195 |         usuario_id = dados.get("usuario_id")
  196 |         itens = dados.get("itens", [])
  197 |
  198 |         if not usuario_id:
  199 |             return jsonify({"erro": "Usuario ID é obrigatório"}), 400
  200 |         if not itens or len(itens) == 0:
  ...
  43 |         if preco < 0:
  ...
  118 |         if preco_min:
  119 |             preco_min = float(preco_min)
  ...
  169 |         dados = request.get_json()
  170 |         email = dados.get("email", "")
  ```

- **Descrição técnica:** em `POST /pedidos`, `quantidade` e `produto_id` de cada item não são validados: `quantidade` negativa passa na checagem de estoque (`models.py:144`), gera total negativo (`models.py:146`) e **aumenta** o estoque (`models.py:164`); `quantidade` ausente → `KeyError` → 500; `usuario_id` inexistente é aceito; `itens` não-lista quebra. Em produtos, `preco`/`estoque` não têm tipo verificado (`"10" < 0` → `TypeError` → 500), e o update não valida tamanho do nome nem categoria. `float("abc")` em `/produtos/busca` → 500. `login` e `atualizar_status_pedido` chamam `.get` sobre `request.get_json()` sem verificar se é objeto (corpo vazio → 500). E-mail sem verificação de formato nem unicidade.
- **Princípio violado:** validação na fronteira (fail fast); invariantes de domínio.
- **Impacto:** pedidos com total negativo distorcem `faturamento_bruto`/`ticket_medio` do relatório de vendas e inflam o estoque; erros do cliente aparecem como 500.
- **Justificativa da severidade:** HIGH — faixa típica MEDIUM ("validações ausentes nas rotas"), escalonada pela regra 3.1: no fluxo principal de receita, a entrada não validada corrompe dados financeiros (total negativo, estoque inflado).
- **Direcionamento de melhoria:** validadores únicos por operação (produto, usuário, pedido, status, busca), aplicados na fronteira, com 400 e mensagens claras; invariantes (quantidade inteira > 0, produto e usuário existentes) no serviço (RP-14).
- **Altera contrato:** Não (entradas inválidas que hoje geram 500 ou dados corrompidos passam a receber 400 — correção de defeito).

---

### [HIGH] F-08 — Ausência total de autenticação e autorização (AP-06)

- **Categoria:** Segurança
- **Arquivo:** `app.py:11-30` (adicionais: `controllers.py:176-180`)
- **Localização:** registro de rotas; `login()`
- **Evidência:**

  ```python
  14 | app.add_url_rule("/produtos", "criar_produto", controllers.criar_produto, methods=["POST"])
  15 | app.add_url_rule("/produtos/<int:id>", "atualizar_produto", controllers.atualizar_produto, methods=["PUT"])
  16 | app.add_url_rule("/produtos/<int:id>", "deletar_produto", controllers.deletar_produto, methods=["DELETE"])
  17 |
  18 | app.add_url_rule("/usuarios", "listar_usuarios", controllers.listar_usuarios, methods=["GET"])
  ...
  24 | app.add_url_rule("/pedidos", "listar_todos_pedidos", controllers.listar_todos_pedidos, methods=["GET"])
  ...
  26 | app.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", controllers.atualizar_status_pedido, methods=["PUT"])
  ...
  28 | app.add_url_rule("/relatorios/vendas", "relatorio_vendas", controllers.relatorio_vendas, methods=["GET"])
  ...
  176 |         usuario = models.login_usuario(email, senha)
  177 |         if usuario:
  ...
  180 |             return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
  ```

- **Descrição técnica:** não há nenhum mecanismo de autenticação no projeto (nenhum decorator/middleware). O login valida as credenciais mas não emite token ou sessão, então nenhuma rota pode verificar identidade. O campo `tipo` (`admin`/`cliente`) existe e nunca é consultado. Rotas de escrita de catálogo, gestão de usuários, todos os pedidos, mudança de status e relatório financeiro são públicas.
- **Princípio violado:** OWASP A01:2021 (Broken Access Control); deny by default; menor privilégio.
- **Impacto:** qualquer cliente altera preços, apaga produtos, aprova/cancela pedidos de terceiros e lê o faturamento da loja e os pedidos de todos os clientes.
- **Justificativa da severidade:** HIGH — "rotas administrativas/destrutivas ou de dados de terceiros sem autenticação" (catálogo AP-06). Os casos que expõem credenciais ou executam SQL arbitrário já estão em F-01/F-03.
- **Direcionamento de melhoria:** login emitindo token assinado (via `itsdangerous`, já instalado como dependência do Flask, assinado pela `SECRET_KEY`); decorators `login_required`/`admin_required` nas rotas de escrita de catálogo, gestão de usuários, listagem global de pedidos, status e relatório (RP-06).
- **Altera contrato:** Sim — `POST /login` passa a devolver também um campo `token`; rotas sensíveis passam a exigir `Authorization: Bearer <token>` (401/403 sem ele).

---

### [HIGH] F-09 — Regras de negócio na camada de dados e persistência nos controllers/rotas (AP-09)

- **Categoria:** Arquitetura
- **Arquivo:** `models.py:235-273` (adicionais: `models.py:137-146`, `controllers.py:208-210`, `controllers.py:247-250`, `controllers.py:264-274`, `app.py:49-55`, `app.py:66-76`)
- **Localização:** `relatorio_vendas()`, `criar_pedido()` (models); `criar_pedido`, `atualizar_status_pedido`, `health_check` (controllers); handlers admin (`app.py`)
- **Evidência:**

  ```python
  256 |     desconto = 0
  257 |     if faturamento > 10000:
  258 |         desconto = faturamento * 0.1
  259 |     elif faturamento > 5000:
  260 |         desconto = faturamento * 0.05
  ...
  208 |         print("ENVIANDO EMAIL: Pedido " + str(resultado["pedido_id"]) + " criado para usuario " + str(usuario_id))
  209 |         print("ENVIANDO SMS: Seu pedido foi recebido!")
  210 |         print("ENVIANDO PUSH: Novo pedido recebido pelo sistema")
  ...
  266 |         db = get_db()
  267 |         cursor = db.cursor()
  268 |         cursor.execute("SELECT 1")
  ```

- **Descrição técnica:** `models.py` atende os quatro domínios e contém a política de desconto do relatório e as regras do pedido (cálculo do total, verificação de estoque). Os controllers disparam notificações (e-mail/SMS/push simulados) e `health_check` executa SQL diretamente; `app.py` também executa SQL em handlers. Não existe camada de serviço. Separação de rotas existe (registro em `app.py`), por isso não é God Class (regra de desempate 3.3-3).
- **Princípio violado:** SRP; MVC (controllers finos, regras em serviços, persistência isolada).
- **Impacto:** regras não testáveis sem banco; mudança de política de desconto ou de notificação exige editar o acesso a dados ou o controller; impossível introduzir transação no nível do caso de uso.
- **Justificativa da severidade:** HIGH — "lógicas de negócio pesadas presas" fora do lugar, padrão sistemático em todos os domínios; não é CRITICAL porque roteamento está separado.
- **Direcionamento de melhoria:** serviços por domínio (produtos, usuários, pedidos, relatórios) com as regras; models/repositórios só com SQL; serviço de notificação; controllers finos (RP-09, RP-10).
- **Altera contrato:** Não

---

### [HIGH] F-10 — Conexão global compartilhada com schema e seed escondidos na obtenção (AP-11, AP-12)

- **Categoria:** Arquitetura
- **Arquivo:** `database.py:4-86` (consumidores: `app.py:4`, `controllers.py:3`, `models.py:1` + todas as 14 funções de `models.py`)
- **Localização:** `get_db()`
- **Evidência:**

  ```python
   4 | db_connection = None
   5 | db_path = "loja.db"
   6 |
   7 | def get_db():
   8 |     global db_connection
   9 |     if db_connection is None:
  10 |         db_connection = sqlite3.connect(db_path, check_same_thread=False)
  ...
  14 |         cursor.execute("""
  15 |             CREATE TABLE IF NOT EXISTS produtos (
  ...
  56 |         cursor.execute("SELECT COUNT(*) FROM produtos")
  57 |         if cursor.fetchone()[0] == 0:
  ```

- **Descrição técnica:** uma única conexão SQLite em variável global, com `check_same_thread=False`, é compartilhada por todas as requisições do servidor multi-thread do Flask. A mesma função que "obtém a conexão" cria o schema e insere o seed. Todos os módulos importam a função concreta, sem ponto de injeção nem app factory.
- **Princípio violado:** evitar estado global mutável; DIP; separação entre inicialização e acesso a dados.
- **Impacto:** transações de requisições concorrentes se misturam (causa direta do problema de F-06); testes não conseguem usar outro banco; efeitos colaterais (DDL/seed) na primeira chamada de qualquer função.
- **Justificativa da severidade:** HIGH — "estado global mutável em toda a aplicação" e "forte acoplamento sem DI" (exemplos literais do curso). Um único finding por serem a mesma causa (catálogo AP-11, passo 4).
- **Direcionamento de melhoria:** app factory (`create_app`) como composition root; conexão por requisição via `flask.g` + `teardown_appcontext`; schema e seed em módulo dedicado executado no boot (RP-11).
- **Altera contrato:** Não

---

### [MEDIUM] F-11 — Tratamento de erros genérico que vaza detalhes e mascara erros do cliente (AP-17)

- **Categoria:** Qualidade
- **Arquivo:** `controllers.py:10-12` (adicionais: `controllers.py:21-22`, `60-62`, `95-96`, `108-109`, `125-126`, `133-134`, `143-144`, `164-165`, `185-186`, `218-220`, `226-227`, `234-235`, `254-255`, `261-262`, `291-292`, `app.py:77-78`, `models.py:142-145`, `models.py:275-283`)
- **Localização:** todos os controllers; `executar_query`; `criar_pedido` e `atualizar_status_pedido` (models)
- **Evidência:**

  ```python
  10 |     except Exception as e:
  11 |         print("ERRO: " + str(e))
  12 |         return jsonify({"erro": str(e)}), 500
  ...
  142 |         if produto is None:
  143 |             return {"erro": "Produto " + str(item["produto_id"]) + " não encontrado"}
  ...
  279 |     cursor.execute(
  280 |         "UPDATE pedidos SET status = '" + novo_status + "' WHERE id = " + str(pedido_id)
  281 |     )
  282 |     db.commit()
  283 |     return True
  ```

- **Descrição técnica:** 17 blocos `except Exception` devolvem `str(e)` ao cliente com 500, inclusive para erros do cliente (ex.: corpo não-JSON gera `UnsupportedMediaType` do Werkzeug, capturado e devolvido como 500). Não há `@app.errorhandler`. O model sinaliza erro de domínio com dict `{"erro": ...}` em vez de exceção. `PUT /pedidos/<id>/status` responde 200 para pedido inexistente (sem checar `rowcount`). O formato de erro é inconsistente (`sucesso: false` às vezes presente; `health` usa `status/detalhes`).
- **Princípio violado:** tratamento centralizado de erros; OWASP A05:2021 (mensagens verbosas); contrato consistente.
- **Impacto:** mensagens internas do SQLite (estrutura de tabelas) expostas, ajudando a explorar F-02; clientes não distinguem erro próprio de falha do servidor.
- **Justificativa da severidade:** MEDIUM — "padrão genérico/inconsistente, vazamento de mensagem técnica" (catálogo AP-17); nenhuma exceção derruba o processo.
- **Direcionamento de melhoria:** exceções de domínio (`ValidationError`, `NotFoundError`, `ConflictError`), handler central mapeando para 400/404/409/500 com corpo `{"erro": ..., "sucesso": false}` e log do detalhe técnico; 404 para pedido inexistente (RP-15).
- **Altera contrato:** Sim — erros 500 passam a ter mensagem genérica (sem `str(e)`); `PUT /pedidos/<id>/status` com ID inexistente passa de 200 para 404; erros de cliente hoje respondidos com 500 passam a 400.

---

### [MEDIUM] F-12 — Mapeamento, consultas e validações duplicados, com divergência (AP-18)

- **Categoria:** Qualidade
- **Arquivo:** `models.py:171-233` (adicionais: `models.py:12-21`, `31-40`, `304-313`, `79-86`, `95-102`, `controllers.py:28-50` × `controllers.py:72-90`)
- **Localização:** `get_pedidos_usuario` × `get_todos_pedidos`; mapeamento de produto (3×) e de usuário (2×); validação de `criar_produto` × `atualizar_produto`
- **Evidência:**

  ```python
  171 | def get_pedidos_usuario(usuario_id):
  ...
  174 |     cursor.execute("SELECT * FROM pedidos WHERE usuario_id = " + str(usuario_id))
  ...
  203 | def get_todos_pedidos():
  ...
  206 |     cursor.execute("SELECT * FROM pedidos")
  ...
  47 |         if len(nome) < 2:
  48 |             return jsonify({"erro": "Nome muito curto"}), 400
  ...
  52 |         categorias_validas = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
  ```

- **Descrição técnica:** `get_pedidos_usuario` e `get_todos_pedidos` são idênticas (31 linhas) exceto pelo `WHERE`. O dict de produto é montado campo a campo em 3 funções e o de usuário em 2 (é por isso que a senha vaza nas duas, F-03). A validação de criação foi copiada para a atualização, mas a cópia **divergiu**: `atualizar_produto` não valida tamanho do nome nem categoria, permitindo gravar via PUT o que o POST rejeita.
- **Princípio violado:** DRY; fonte única da verdade.
- **Impacto:** produtos com categoria inválida via PUT; qualquer correção (ex.: remover a senha) precisa ser repetida em vários pontos.
- **Justificativa da severidade:** MEDIUM — "regras/validações/serialização replicadas, com divergência" (catálogo AP-18).
- **Direcionamento de melhoria:** um mapeador por entidade, uma consulta de pedidos com filtro opcional, um validador de produto usado por POST e PUT (RP-16).
- **Altera contrato:** Não (o PUT passar a rejeitar categoria inválida e nome fora do tamanho é correção de defeito — mesmas regras já documentadas no POST).

---

### [MEDIUM] F-13 — N+1 nas listagens de pedidos (AP-14)

- **Categoria:** Dados
- **Arquivo:** `models.py:203-233` (adicionais: `models.py:171-201`, `models.py:139-141` × `154-156`)
- **Localização:** `get_todos_pedidos()` (`GET /pedidos`), `get_pedidos_usuario()` (`GET /pedidos/usuario/<id>`), `criar_pedido()`
- **Evidência:**

  ```python
  206 |     cursor.execute("SELECT * FROM pedidos")
  ...
  209 |     for row in rows:
  ...
  220 |         cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
  221 |         itens = cursor2.fetchall()
  222 |         for item in itens:
  223 |             cursor3 = db.cursor()
  224 |             cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))
  ```

- **Descrição técnica:** 1 consulta de pedidos + 1 por pedido + 1 por item = 1 + N + M consultas. Em `criar_pedido` cada produto é consultado duas vezes (linhas 140 e 155). Observação (não N+1): `relatorio_vendas` faz 5 consultas separadas para contagens por status fixo (`models.py:239-254`), substituíveis por uma agregação.
- **Princípio violado:** delegar junções ao banco (JOIN/IN).
- **Impacto:** tempo de resposta cresce linearmente com pedidos × itens.
- **Justificativa da severidade:** MEDIUM — exemplo literal do curso ("Queries N+1").
- **Direcionamento de melhoria:** uma consulta de pedidos + uma consulta de itens com `JOIN produtos` filtrada por `pedido_id IN (...)`; reutilizar os produtos lidos na validação do pedido; relatório com `GROUP BY status` (RP-13).
- **Altera contrato:** Não

---

### [MEDIUM] F-14 — Sem integridade referencial; exclusão de produto deixa itens órfãos (AP-15)

- **Categoria:** Dados
- **Arquivo:** `database.py:36-53` (adicionais: `models.py:65-70`, `models.py:196`, `models.py:228`)
- **Localização:** DDL de `pedidos`/`itens_pedido`; `deletar_produto()` — `DELETE /produtos/<id>`
- **Evidência:**

  ```python
  45 |         cursor.execute("""
  46 |             CREATE TABLE IF NOT EXISTS itens_pedido (
  47 |                 id INTEGER PRIMARY KEY AUTOINCREMENT,
  48 |                 pedido_id INTEGER,
  49 |                 produto_id INTEGER,
  ...
  65 | def deletar_produto(id):
  ...
  68 |     cursor.execute("DELETE FROM produtos WHERE id = " + str(id))
  ...
  196 |                 "produto_nome": prod["nome"] if prod else "Desconhecido",
  ```

- **Descrição técnica:** `pedidos.usuario_id`, `itens_pedido.pedido_id` e `itens_pedido.produto_id` não têm FK, e `PRAGMA foreign_keys` não é ativado. `DELETE /produtos/<id>` apaga fisicamente produtos já vendidos; as listagens passam a exibir "Desconhecido" (o código já admite órfãos). A coluna `ativo` existe e nunca é usada.
- **Princípio violado:** integridade referencial; preservação de dados financeiros.
- **Impacto:** histórico de pedidos perde a referência ao produto vendido.
- **Justificativa da severidade:** MEDIUM — "exclusões que geram órfãos em dados de negócio" (catálogo AP-15).
- **Direcionamento de melhoria:** exclusão lógica usando a coluna `ativo` existente quando o produto possui itens de pedido (exclusão física apenas quando não há referências); FKs declaradas no schema para bancos novos (RP-19).
- **Altera contrato:** Sim — `DELETE /produtos/<id>` de produto com vendas passa a marcar `ativo = 0` em vez de apagar; o produto continua aparecendo em `GET /produtos/<id>` com `ativo: 0` (mesma resposta do DELETE).

---

### [LOW] F-15 — `print` como logger, notificações simuladas e e-mail em log (AP-23, AP-05)

- **Categoria:** Qualidade
- **Arquivo:** `controllers.py:208-210` (adicionais: `controllers.py:8`, `11`, `57`, `61`, `106`, `161`, `179`, `182`, `219`, `248`, `250`, `app.py:56`)
- **Localização:** controllers e `reset_database`
- **Evidência:**

  ```python
  161 |         print("Usuário criado: " + email)
  ...
  179 |             print("Login bem-sucedido: " + email)
  ...
  182 |             print("Login falhou: " + email)
  ```

- **Descrição técnica:** 15 `print` em código de aplicação, sem nível, timestamp nem configuração; notificações de pedido são apenas `print`. E-mails de usuários (inclusive de tentativas falhas de login) vão para o stdout.
- **Princípio violado:** logging configurado centralmente; minimização de dados em logs.
- **Impacto:** observabilidade pobre; PII em log.
- **Justificativa da severidade:** LOW — AP-23 é LOW; o dado sensível é apenas e-mail (AP-05 LOW, reportado junto conforme catálogo).
- **Direcionamento de melhoria:** `logging` da biblioteca padrão configurado no boot; e-mails mascarados; notificações em um serviço dedicado (RP-05).
- **Altera contrato:** Não

---

### [LOW] F-16 — Magic numbers e strings de domínio (AP-20)

- **Categoria:** Qualidade
- **Arquivo:** `models.py:257-262` (adicionais: `controllers.py:52`, `controllers.py:242`, `controllers.py:47-50`, `models.py:150`, `models.py:247-253`, `app.py:35`, `controllers.py:285`)
- **Localização:** faixas de desconto, categorias, status, limites de nome, versão
- **Evidência:**

  ```python
  242 |         if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]:
  ...
  257 |     if faturamento > 10000:
  258 |         desconto = faturamento * 0.1
  ```

- **Descrição técnica:** faixas/taxas de desconto, lista de categorias, lista de status, limites 2/200 do nome e a versão `"1.0.0"` (duplicada em `app.py:35` e `controllers.py:285`) são literais espalhados.
- **Princípio violado:** constantes nomeadas; fonte única da verdade.
- **Impacto:** mudanças de regra exigem caçar literais.
- **Justificativa da severidade:** LOW — exemplo literal do curso.
- **Direcionamento de melhoria:** módulo de constantes de domínio (RP-18).
- **Altera contrato:** Não

---

### [LOW] F-17 — Imports e consultas sem uso (AP-21)

- **Categoria:** Qualidade
- **Arquivo:** `database.py:2` (adicionais: `models.py:2`, `controllers.py:268`)
- **Localização:** imports; `health_check`
- **Evidência:**

  ```python
   2 | import os
  ...
   2 | import sqlite3
  ...
  268 |         cursor.execute("SELECT 1")
  ```

- **Descrição técnica:** `os` não é usado em `database.py`; `sqlite3` não é usado em `models.py`; o resultado do `SELECT 1` é descartado (a consulta seguinte já prova a conexão).
- **Princípio violado:** YAGNI; higiene de código.
- **Impacto:** ruído.
- **Justificativa da severidade:** LOW.
- **Direcionamento de melhoria:** remover (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-18 — Nomes que sombreiam built-ins e nomes pouco descritivos (AP-22)

- **Categoria:** Qualidade
- **Arquivo:** `controllers.py:56` (adicionais: `controllers.py:14`, `64`, `98`, `136`, `160`; `models.py:24`, `54`, `65`, `89`, `187`, `191`)
- **Localização:** parâmetros/variáveis `id`; `cursor2`/`cursor3`
- **Evidência:**

  ```python
  56 |         id = models.criar_produto(nome, descricao, preco, estoque, categoria)
  ...
  187 |         cursor2 = db.cursor()
  ```

- **Descrição técnica:** `id` sombreia o built-in em 10 funções; `cursor2`/`cursor3` não revelam intenção.
- **Princípio violado:** PEP 8 / Clean Code.
- **Impacto:** legibilidade.
- **Justificativa da severidade:** LOW — exemplo literal do curso.
- **Direcionamento de melhoria:** renomear internamente (`produto_id`, `usuario_id`), sem mudar caminhos de rota (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-19 — Código verboso / não idiomático (AP-24)

- **Categoria:** Qualidade
- **Arquivo:** `controllers.py:200` (adicionais: `controllers.py:118-121`, `models.py:146`, `models.py:63`, `models.py:70`, `models.py:283`)
- **Localização:** `criar_pedido`, `buscar_produtos`, models de escrita
- **Evidência:**

  ```python
  200 |         if not itens or len(itens) == 0:
  ...
  118 |         if preco_min:
  119 |             preco_min = float(preco_min)
  ...
  146 |         total = total + (produto["preco"] * item["quantidade"])
  ```

- **Descrição técnica:** checagem redundante (`not itens` já cobre lista vazia); `if preco_min:` trata `preco_min=0` como ausente; `return True` incondicional em funções de escrita cujo retorno ninguém usa.
- **Princípio violado:** Clean Code; idiomas Python.
- **Impacto:** legibilidade.
- **Justificativa da severidade:** LOW.
- **Direcionamento de melhoria:** simplificar; `is not None` para filtros numéricos (RP-20).
- **Altera contrato:** Não

## 6. APIs deprecated

Nenhuma API deprecated identificada para Python 3.14 (ambiente local; versão do projeto não fixada), Flask 3.1.1 e flask-cors 5.0.1. Verificados: `datetime.utcnow`/`utcfromtimestamp` (não usados), `before_first_request`, `flask.escape`/`Markup`, `_app_ctx_stack`/`_request_ctx_stack`, `json_encoder`, módulos removidos (`distutils`, `imp`, `cgi`, `crypt`), `pkg_resources` e adaptadores/conversores padrão de datas do `sqlite3` (deprecated no 3.12; o projeto não usa `detect_types`).

## 7. Considerações finais

O projeto é um **monolito plano** de 4 arquivos com separação apenas nominal (controllers/models). Os riscos mais graves são de segurança e todos exploráveis sem autenticação: execução arbitrária de SQL e reset do banco via HTTP (F-01), SQL injection em todas as consultas, incluindo o login (F-02), e senhas em texto puro que são devolvidas pela API junto com a chave secreta (F-03, F-04, F-05). No fluxo de receita, pedidos não são atômicos e aceitam quantidades negativas (F-06, F-07).

Ponto de partida da refatoração: criar `config` e uma app factory com conexão por requisição (F-05, F-10), o que habilita transações (F-06); em seguida extrair models/repositórios parametrizados (F-02, F-12, F-13), serviços por domínio com regras, validação e notificações (F-07, F-09, F-15), controllers finos com serializadores e handler central de erros (F-03, F-11), e por fim autenticação (F-08), remoção dos endpoints admin (F-01) e exclusão lógica (F-14).

Limitações: a versão do Python do projeto não é declarada; a análise considerou o ambiente local 3.14.5. Não há testes automatizados nem arquivo `.http`; o baseline da Fase 3 será montado a partir do inventário de endpoints acima. O banco `loja.db` não foi lido (fase somente leitura).

================================
Total: 19 findings
================================
