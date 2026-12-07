# Exemplos de Detecção (Fase 2)

Casos resolvidos que mostram o raciocínio esperado: **trecho → sinais → investigação → veredito → severidade**. Metade dos casos são **falsos positivos** ou casos limítrofes, porque saber quando **não** apontar um problema é tão importante quanto detectá-lo.

Os domínios e trechos são fictícios e cobrem várias stacks (Python/Flask com SQL manual, Flask-SQLAlchemy, Node/Express, Go).

---

## Caso 1 — Busca com f-string em SQL (Python, sqlite3)

```python
41 | @app.route("/books/search")
42 | def search():
43 |     q = request.args.get("q", "")
44 |     rows = db.execute(f"SELECT * FROM books WHERE title LIKE '%{q}%'").fetchall()
```

- **Sinais:** f-string dentro de `execute` (AP-02).
- **Investigação:** `q` vem de `request.args` (linha 43), sem conversão de tipo e sem whitelist. Rota pública.
- **Veredito:** **AP-02 confirmado.**
- **Severidade:** CRITICAL — entrada externa livre concatenada no SQL, exemplo literal do curso.
- **Correção:** RP-02 (`LIKE ?` com `f"%{q}%"` como parâmetro).

---

## Caso 2 — Interpolação de nome de coluna validado (falso positivo)

```python
12 | SORTABLE = {"title", "author", "year"}
13 | def list_books(sort):
14 |     column = sort if sort in SORTABLE else "title"
15 |     return db.execute(f"SELECT * FROM books ORDER BY {column}").fetchall()
```

- **Sinais:** f-string em SQL.
- **Investigação:** o valor interpolado só pode ser um dos itens da whitelist fixa da linha 12. Identificadores não podem ser parametrizados com `?`, e a whitelist é a técnica correta para esse caso.
- **Veredito:** **não reportar** (falso positivo previsto em AP-02).

---

## Caso 3 — Concatenação em Go

```go
27 | func GetPatient(w http.ResponseWriter, r *http.Request) {
28 |     id := r.URL.Query().Get("id")
29 |     row := db.QueryRow("SELECT name FROM patients WHERE id = " + id)
```

- **Sinais:** concatenação dentro de `QueryRow`.
- **Investigação:** `id` vem da query string como string, sem `strconv.Atoi`.
- **Veredito:** **AP-02 confirmado** (o padrão é independente de linguagem).
- **Severidade:** CRITICAL.
- **Correção:** RP-02 (`db.QueryRow("... WHERE id = ?", id)` ou `$1`, conforme o driver).

---

## Caso 4 — Segredo com default de desenvolvimento (limítrofe)

```javascript
3 | const JWT_SECRET = process.env.JWT_SECRET || "dev-only-secret";
```

- **Sinais:** literal atribuído a uma chave com nome sensível.
- **Investigação:** existe override por ambiente. Não há nenhuma verificação que impeça o uso do default em produção. Se a variável não for definida no deploy, qualquer pessoa que leia o repositório consegue forjar tokens.
- **Veredito:** **AP-01 confirmado, com severidade reduzida.** É diferente de um segredo fixo sem override.
- **Severidade:** LOW. Justificativa: há externalização, mas o default é inseguro e não há falha explícita fora do ambiente de desenvolvimento. Se não houvesse override, seria CRITICAL.
- **Correção:** RP-01 (falhar no boot quando `NODE_ENV=production` e a variável estiver ausente).

---

## Caso 5 — Segredo fixo + o mesmo segredo devolvido por endpoint (dois findings)

```python
 8 | app.config["SECRET_KEY"] = "abc-123-fixa"
...
90 | @app.route("/status")
91 | def status():
92 |     return {"ok": True, "secret": app.config["SECRET_KEY"], "db": DB_FILE}
```

- **Investigação:** a linha 8 é um literal no código (AP-01). A linha 92 emite o segredo para qualquer cliente (AP-04). As correções são diferentes: externalizar a configuração × remover o campo da resposta.
- **Veredito:** **dois findings**: AP-01 (CRITICAL) e AP-04 (CRITICAL, segredo na resposta). Cada um cita o outro no campo *Impacto*, mas a severidade de nenhum é agravada pela combinação.

---

## Caso 6 — Hash fraco e hash exposto (dois findings)

```python
20 | def to_dict(self):
21 |     return {"id": self.id, "email": self.email, "password": self.password}
...
30 | def set_password(self, raw):
31 |     self.password = hashlib.sha1(raw.encode()).hexdigest()
```

- **Veredito:** **AP-03** (SHA-1 sem salt, CRITICAL) e **AP-04** (hash devolvido em `to_dict`, HIGH). A exposição envolve um dado derivado, e não a senha em claro, o que justifica a regra de rebaixamento. Não são duplicados: um se corrige com RP-03 e o outro com RP-04.

---

## Caso 7 — Hash para ETag (falso positivo)

```python
55 | etag = hashlib.md5(response_body).hexdigest()
```

- **Investigação:** o MD5 é usado para identificar a versão do conteúdo, não para senhas.
- **Veredito:** **não reportar** (falso positivo de AP-03).

---

## Caso 8 — N+1 com ORM (Flask-SQLAlchemy)

```python
14 | members = Member.query.all()
15 | result = []
16 | for m in members:
17 |     result.append({"name": m.name, "loans": len(m.loans)})
```

- **Sinais:** acesso a relacionamento dentro de um laço sobre o resultado de uma consulta.
- **Investigação:** `Member.loans` é `db.relationship` com `lazy="select"` (padrão), então cada `m.loans` dispara uma consulta. Total: 1 + N.
- **Veredito:** **AP-14 confirmado.**
- **Severidade:** MEDIUM (exemplo literal do curso).
- **Correção:** RP-13 (`selectinload(Member.loans)` ou contagem com `GROUP BY`).

---

## Caso 9 — Consulta em laço sobre lista fixa (não é N+1)

```javascript
40 | for (const status of ["open", "closed", "pending"]) {
41 |   totals[status] = (await get(db, "SELECT COUNT(*) AS c FROM tickets WHERE status = ?", [status])).c;
42 | }
```

- **Investigação:** o laço tem 3 iterações fixas e não depende do volume de dados.
- **Veredito:** **não é AP-14.** Se houver outras ineficiências, uma observação de melhoria (`GROUP BY status`) pode entrar no finding de performance, mas sem contar como N+1.

---

## Caso 10 — Objeto global do framework × estado global mutável

```python
# extensions.py
 3 | db = SQLAlchemy()             # (A)
# routes.py
 9 | _recent = {}                  # (B)
10 | @bp.route("/view/<int:id>")
11 | def view(id):
12 |     _recent[request.remote_addr] = id
```

- **(A):** objeto de extensão projetado para ser global, com sessão por contexto. **Não reportar.**
- **(B):** dicionário mutável no escopo do módulo, escrito por requisição, sem limite e nunca lido em outro lugar. **AP-11 confirmado**, com severidade MEDIUM (um único ponto de uso, regra de rebaixamento). O fato de não haver leitor também é citado.

---

## Caso 11 — Arquivo de composição pequeno (falso positivo de God Class)

```javascript
1  | const express = require("express");
2  | const routes = require("./routes");
3  | const errorHandler = require("./middlewares/errorHandler");
4  | const app = express();
5  | app.use(express.json());
6  | app.use(routes);
7  | app.use(errorHandler);
8  | module.exports = app;
```

- **Investigação:** só registra componentes. Não há persistência nem regras.
- **Veredito:** **não reportar** (composition root correto).

---

## Caso 12 — Projeto em camadas com serviço órfão

```
services/billing_service.py   → define BillingService.charge()
routes/invoice_routes.py:40-75 → calcula juros e "envia" e-mail com print
```

- **Investigação:** buscar `BillingService` e `billing_service` no projeto inteiro retorna apenas a própria definição. A rota reimplementa o cálculo de juros que o serviço já tem (`billing_service.py:22-31`, igual em `invoice_routes.py:52-60`, com uma diferença de arredondamento).
- **Veredito:** **AP-10 confirmado** (camada desconectada + reimplementação), HIGH. A divergência de arredondamento entra no finding de duplicação (AP-18), que é reportado separadamente porque se corrige com a consolidação (RP-16) e precisa de uma decisão sobre qual comportamento manter.

---

## Caso 13 — Validação ausente que derruba o processo (escalonamento)

```javascript
33 | router.post("/tickets", (req, res) => {
34 |   if (!req.body.code) return res.status(400).send("missing");
35 |   db.get("SELECT * FROM events WHERE id = ?", [req.body.eventId], (err, ev) => {
36 |     const code = req.body.code.toUpperCase();
```

- **Investigação:** `code` só tem a presença verificada. Se vier como número, `toUpperCase` lança `TypeError` **dentro do callback do driver**, fora do ciclo do Express, e o processo Node termina.
- **Veredito:** **AP-16 confirmado, escalonado para HIGH** (uma requisição malformada derruba o serviço inteiro). A ausência de tratamento de erros assíncronos é citada no AP-17, que tem finding próprio e severidade MEDIUM. A queda já foi contada aqui e não é agravada lá.

---

## Caso 14 — `except Exception` no lugar certo (falso positivo)

```python
70 | @app.errorhandler(Exception)
71 | def handle_unexpected(err):
72 |     log.exception("erro não tratado")
73 |     return {"error": "Erro interno"}, 500
```

- **Veredito:** **não reportar.** Esse é o handler central correto. AP-17 aponta blocos genéricos espalhados em controllers que devolvem `str(e)`, e não este.

---

## Caso 15 — Rota admin protegida em nível de blueprint (falso positivo de AP-06)

```python
 5 | admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
 6 | @admin_bp.before_request
 7 | def guard():
 8 |     require_admin_token(request)
...
20 | @admin_bp.route("/stats")
21 | def stats(): ...
```

- **Investigação:** a rota da linha 20 não tem decorator próprio, mas o blueprint inteiro passa pelo `before_request` das linhas 6–8.
- **Veredito:** **não reportar.** Sempre verifique proteções globais (middleware do app, do router ou do blueprint) antes de concluir que falta autenticação.

---

## Caso 16 — API "deprecated" dependente de versão

```python
# pyproject.toml: requires-python = ">=3.10,<3.12"
12 | created = datetime.utcnow()
```

- **Investigação:** `datetime.utcnow()` foi depreciado no Python **3.12**, e o projeto declara versões abaixo disso.
- **Veredito:** **não é finding.** Registre na seção de APIs deprecated como observação ("deprecated a partir do 3.12; relevante em caso de upgrade"). Se o projeto declarasse 3.12+ ou não fixasse versão e o ambiente fosse 3.12+, seria AP-19 (MEDIUM se o uso fosse amplo).

---

## Caso 17 — Deduplicação de ocorrências

Concatenação de SQL encontrada em 14 funções de 2 arquivos.

- **Veredito:** **um** finding AP-02, com todas as localizações no campo *Arquivo* (o principal primeiro) e os 2 ou 3 trechos mais graves na *Evidência* (autenticação e busca livre). Não crie 14 findings.

---

## Resumo das lições

| Lição | Casos |
|---|---|
| Rastreie a origem do dado até a fronteira HTTP antes de concluir | 1, 2, 3, 13 |
| Override por ambiente muda a severidade, mas default inseguro ainda é finding | 4 |
| Mesmo trecho, correções diferentes → findings separados, sem agravar por combinação | 5, 6, 13 |
| Uso não relacionado a segurança não é AP-03 | 7 |
| N+1 depende do crescimento com o volume de dados | 8, 9 |
| Objetos globais do framework não são estado global mutável | 10 |
| Composition root não é God Class | 11 |
| Em projetos com camadas, busque abstrações órfãs e reimplementações | 12 |
| Consequência concreta pode escalonar a severidade | 13 |
| Handler central e proteção global são o padrão correto | 14, 15 |
| Obsolescência depende da versão declarada | 16 |
| Agrupe ocorrências do mesmo problema | 17 |
