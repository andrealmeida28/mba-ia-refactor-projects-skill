# Catálogo de Anti-patterns

Catálogo usado na **Fase 2 (Auditoria)**. Cada entrada descreve um padrão conceitual e reutilizável, com sinais de detecção concretos e independentes de tecnologia, e exemplos em mais de uma linguagem.

**Como usar:**
1. Percorra **todas** as entradas, na ordem do índice.
2. Use os *Sinais de detecção* para localizar candidatos (as buscas textuais são pontos de partida, não veredito).
3. Aplique a *Estratégia de investigação* lendo o contexto de cada candidato.
4. Confirme apenas com as *Evidências necessárias* e descarte os *Falsos positivos*.
5. Classifique com `severity-classification.md`, partindo da faixa indicada em *Severidade*.
6. No relatório, cite o ID do anti-pattern (AP-xx) e o padrão de correção (RP-xx) de `refactoring-playbook.md`.

> Os comandos de busca usam `rg` (ripgrep) como exemplo. Use a ferramenta de busca disponível e **sempre exclua** `.claude/`, `node_modules/`, `venv/`, `.venv/` e `.git/`.

---

## Índice

| ID | Nome | Grupo | Severidade típica | Correção |
|---|---|---|---|---|
| AP-01 | Hardcoded Secrets & Insecure Configuration | Segurança | CRITICAL | RP-01 |
| AP-02 | SQL / Command Injection | Segurança | CRITICAL | RP-02 |
| AP-03 | Insecure Password Storage | Segurança | CRITICAL | RP-03 |
| AP-04 | Sensitive Data Exposure in Responses | Segurança | CRITICAL / HIGH | RP-04 |
| AP-05 | Sensitive Data in Logs | Segurança | CRITICAL / LOW | RP-05 |
| AP-06 | Broken Access Control | Segurança | HIGH | RP-06 |
| AP-07 | Unsafe Administrative / Debug Endpoints | Segurança | CRITICAL | RP-07 |
| AP-08 | God Class / God Module | Arquitetura | CRITICAL | RP-08 |
| AP-09 | Mixed Responsibilities (Fat Controller / Logic in Data Layer) | Arquitetura | HIGH | RP-09, RP-10 |
| AP-10 | Bypassed or Orphaned Layers | Arquitetura | HIGH | RP-16 |
| AP-11 | Global Mutable State | Arquitetura | HIGH / MEDIUM | RP-11 |
| AP-12 | Tight Coupling & Hidden Initialization Side Effects | Arquitetura | HIGH | RP-11 |
| AP-13 | Missing Transaction Management | Dados | HIGH | RP-12 |
| AP-14 | N+1 Queries | Dados | MEDIUM | RP-13 |
| AP-15 | Missing Referential Integrity / Unsafe Delete | Dados | MEDIUM | RP-19 |
| AP-16 | Insufficient Input Validation | Qualidade | MEDIUM / HIGH | RP-14 |
| AP-17 | Improper Error Handling | Qualidade | MEDIUM | RP-15 |
| AP-18 | Code Duplication | Qualidade | MEDIUM | RP-16 |
| AP-19 | Deprecated / Legacy APIs | Qualidade | MEDIUM | RP-17 |
| AP-20 | Magic Numbers & Strings | Qualidade | LOW | RP-18 |
| AP-21 | Dead Code & Unused Dependencies | Qualidade | LOW | RP-20 |
| AP-22 | Poor Naming | Qualidade | LOW | RP-20 |
| AP-23 | Improper Logging (print/console as logger) | Qualidade | LOW | RP-05 |
| AP-24 | Convoluted / Non-idiomatic Code | Qualidade | LOW | RP-20 |

Distribuição de severidade típica: CRITICAL (AP-01, 02, 03, 04, 05, 07, 08) · HIGH (AP-06, 09, 10, 11, 12, 13) · MEDIUM (AP-14, 15, 16, 17, 18, 19) · LOW (AP-20, 21, 22, 23, 24).

### Pares relacionados que devem ser reportados separadamente

| Par | Por que separar |
|---|---|
| AP-03 × AP-04 | Algoritmo de armazenamento da senha × campo sensível na resposta. Correções diferentes (hashing × serialização) |
| AP-04 × AP-05 | Vazamento para o cliente HTTP × vazamento para logs. Destinos e correções diferentes |
| AP-01 × AP-04 / AP-05 | Segredo escrito no código × segredo emitido em tempo de execução |
| AP-06 × AP-07 | Falta de controle de acesso × funcionalidade que não deveria existir (remover, e não só proteger) |
| AP-02 × AP-07 | Injeção (dados viram código sem intenção) × execução arbitrária como funcionalidade |
| AP-16 × AP-17 | Ausência de validação na fronteira × forma como os erros são capturados e respondidos |
| AP-09 × AP-10 | Lógica no lugar errado × abstrações existentes e não usadas |
| AP-18 × AP-10 | A duplicação é o custo; a camada ignorada é a causa. Reporte ambos quando existirem os dois |

---

# Grupo 1 — Segurança

## AP-01 — Hardcoded Secrets & Insecure Configuration

**Descrição.** Segredos (chaves de assinatura, senhas de banco, chaves de API, credenciais SMTP, tokens) e configurações sensíveis ao ambiente (debug, host de bind, URL do banco) escritos literalmente no código-fonte, sem leitura de variáveis de ambiente ou de um provedor de segredos. Inclui servidores iniciados com modo de depuração ligado e expostos em todas as interfaces.

**Princípios violados.** Twelve-Factor App (III — Config); OWASP A05:2021 (Security Misconfiguration); OWASP A07:2021 (Identification and Authentication Failures); gestão de segredos fora do controle de versão.

**Sinais de detecção.**
- Atribuição de literal a chaves com nomes sensíveis: `SECRET`, `SECRET_KEY`, `PASSWORD`, `PASS`, `PWD`, `TOKEN`, `API_KEY`, `KEY`, `CREDENTIAL`, `PRIVATE`, `DSN`.
- Prefixos típicos de chaves reais: `pk_live_`, `sk_live_`, `AKIA`, `ghp_`, `xox`, `-----BEGIN`.
- Connection strings com usuário e senha embutidos (`postgres://user:senha@`).
- `debug=True`, `DEBUG = True`, `app.run(debug=True)`, `NODE_ENV` forçado para desenvolvimento no código.
- Bind em `0.0.0.0` combinado com debug ligado.
- Ausência total de `os.environ`, `os.getenv`, `process.env`, `System.getenv`, `config()` no projeto.
- Biblioteca de `.env` declarada no manifesto mas nunca importada.

```bash
rg -n -i "(secret|passw|pwd|token|api_?key|credential)\w*\s*[:=]\s*['\"][^'\"]+['\"]" --glob '!.claude/**'
rg -n "debug\s*=\s*True|DEBUG\s*=\s*True|app\.run\(.*debug" --glob '!.claude/**'
rg -n "os\.environ|os\.getenv|process\.env|getenv\(" --glob '!.claude/**'   # ausência é sinal
```

**Estratégia de investigação.**
1. Para cada literal candidato, verifique se é um segredo real (usado para autenticar, assinar ou conectar) ou um valor não sensível (rótulo, nome de campo).
2. Verifique se existe override por ambiente (`os.getenv("X", "valor")`): se existe, o literal é um default; avalie se o default é seguro.
3. Rastreie se o segredo também é **emitido** em resposta ou log (gera AP-04/AP-05 separadamente).
4. Verifique o modo debug e o host no ponto de entrada.
5. Confira se o `.gitignore` ignora `.env` e se existe `.env.example`.

**Exemplos.**
```python
# Python / Flask
app.config["SECRET_KEY"] = "chave-fixa-123"          # segredo literal
app.run(host="0.0.0.0", port=5000, debug=True)       # debug exposto na rede
```
```javascript
// Node.js
const settings = { smtpPassword: "mail-pass-01", stripeKey: "sk_live_xyz" };
```
```java
// Java
private static final String DB_PASSWORD = "Pa55w0rd!";
```

**Evidências necessárias.** Arquivo e linha do literal; demonstração de que o valor é usado como segredo (onde é consumido) ou de que tem formato de credencial; ausência de leitura de ambiente para aquela chave.

**Severidade.**
| Situação | Severidade |
|---|---|
| Credencial real, chave de assinatura de sessão/JWT, chave de serviço externo ou senha de banco no código | CRITICAL |
| Apenas debug ligado + bind em todas as interfaces, sem segredos | HIGH |
| Configuração não sensível fixa (caminho de banco, porta) sem possibilidade de override | MEDIUM (normalmente reportada junto com o finding de segredos, não isolada) |
| Default de desenvolvimento com override por ambiente e aviso claro | Não reportar, ou LOW se o default for usado em produção |

**Falsos positivos.**
- `os.getenv("SECRET_KEY")` sem default, ou com default lançando erro.
- Valores em arquivos de teste/fixtures claramente isolados (`tests/`, `conftest.py`, `*.spec.js`).
- Nomes de campos (`password = db.Column(...)`, `{ password: req.body.password }`), que não são segredos.
- `.env.example` com placeholders (`SECRET_KEY=change-me`).

**Direcionamento de correção.** RP-01 — criar módulo de configuração que leia do ambiente, debug desligado por padrão, falha explícita na ausência de segredos obrigatórios, `.env.example` documentado. Recomendar rotação dos segredos já expostos (fora do escopo do código).

---

## AP-02 — SQL / Command Injection

**Descrição.** Dados de entrada (corpo, query string, cabeçalhos, parâmetros de rota) concatenados ou interpolados em texto de consulta SQL, comando de shell ou expressão avaliada, em vez de usar parâmetros vinculados (prepared statements).

**Princípios violados.** OWASP A03:2021 (Injection); nunca confiar em dados de entrada; uso obrigatório de queries parametrizadas.

**Sinais de detecção.**
- Concatenação com `+` dentro de chamadas de execução: `execute("... '" + x + "'")`, `db.run("..." + x)`.
- Interpolação: f-strings (`f"... {x}"`), `%` ou `.format()` em SQL; template literals (`` `... ${x}` ``) em SQL.
- Montagem incremental: `query += " AND campo = '" + valor + "'"`.
- `LIKE '%" + termo + "%'`.
- Comandos de shell com entrada: `os.system(`, `subprocess.*(..., shell=True)`, `child_process.exec(` com concatenação; `eval(`/`exec(` sobre entrada.
- ORM em modo cru com interpolação: `text(f"...")`, `sequelize.query(\`...${x}\`)`, `knex.raw("..." + x)`.

```bash
rg -n "(execute|run|all|get|query|raw|exec)\s*\(\s*[\"'\`].*(\+|\$\{|%s|\{\})" --glob '!.claude/**'
rg -n "f[\"'](SELECT|INSERT|UPDATE|DELETE)" -i --glob '!.claude/**'
rg -n "query\s*\+=" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Para cada query montada dinamicamente, rastreie a origem de cada variável concatenada até a fronteira HTTP.
2. Classifique a origem: entrada externa livre (texto) → explorável; entrada convertida para tipo seguro antes (ex.: conversor de rota `<int:id>`, `parseInt` validado) → padrão inseguro latente.
3. Verifique se o driver suporta placeholders (`?`, `%s`, `$1`, `:nome`) e se o próprio projeto já os usa em outro lugar (reforça a evidência).
4. Agrupe todas as ocorrências em **um** finding com lista de localizações; destaque os pontos mais graves (autenticação, busca livre).

**Exemplos.**
```python
# Python / sqlite3
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
cursor.execute(f"SELECT * FROM items WHERE name LIKE '%{term}%'")
```
```javascript
// Node.js / sqlite3 ou pg
db.all(`SELECT * FROM orders WHERE status = '${req.query.status}'`, cb);
```
```php
// PHP
$r = mysqli_query($c, "SELECT * FROM users WHERE id = " . $_GET['id']);
```

**Evidências necessárias.** Linha da montagem da query; caminho da variável desde a entrada HTTP (rota + campo); confirmação de que não há parametrização naquele ponto.

**Severidade.**
| Situação | Severidade |
|---|---|
| Entrada externa (texto livre) concatenada em query ou comando, alcançável por requisição | CRITICAL |
| Apenas valores internos ou já convertidos para tipo numérico seguro, mas com padrão de concatenação | HIGH (padrão inseguro latente; reporte junto se houver ocorrências CRITICAL) |
| Interpolação de identificadores (nome de tabela/coluna) vindos de whitelist fixa | Não reportar |

**Falsos positivos.**
- Placeholders com valores separados: `execute("... WHERE id = ?", (id,))`.
- Interpolação de constantes do código ou de nomes validados contra whitelist explícita.
- Query builders/ORM usados com a API segura (`filter_by(email=email)`, `where({ email })`).
- SQL estático sem variáveis (DDL de schema).

**Direcionamento de correção.** RP-02 — substituir toda concatenação por parâmetros vinculados, centralizar o acesso a dados em repositórios/models que só exponham métodos parametrizados.

---

## AP-03 — Insecure Password Storage

**Descrição.** Senhas armazenadas ou comparadas de forma reversível ou fraca: texto puro, hash rápido sem salt (MD5, SHA-1, SHA-256 simples), codificação confundida com hash (Base64), "hash" caseiro, comparação não constante, senha padrão silenciosa ou política mínima trivial.

**Princípios violados.** OWASP A02:2021 (Cryptographic Failures); OWASP Password Storage Cheat Sheet (argon2id, bcrypt, scrypt, PBKDF2 com salt); "secure by default" (sem credenciais padrão).

**Sinais de detecção.**
- Coluna/campo de senha gravado diretamente com o valor recebido (`INSERT ... senha ... VALUES (... senha ...)`).
- `hashlib.md5`, `hashlib.sha1`, `hashlib.sha256(pwd)` sem salt/iterações; `crypto.createHash('md5'|'sha1')`.
- `base64`, `btoa`, `Buffer.from(pwd).toString('base64')` em função de "hash"/"crypt".
- Funções caseiras de nome sugestivo (`hash`, `crypt`, `encode`, `secure`) com laços, substrings ou XOR.
- Comparação direta `senha == row.senha` ou SQL `WHERE senha = ?`.
- Default de senha: `password || "changeme"`, `data.get("password", "0000")`.
- Política mínima trivial (`len(password) < 4`).
- Seeds com senhas em texto puro.

```bash
rg -n -i "md5|sha1|createHash\(|base64|btoa\(" --glob '!.claude/**'
rg -n -i "(senha|password|pass|pwd)\s*(==|===)" --glob '!.claude/**'
rg -n -i "(senha|password|pwd)\w*\s*(\|\||or)\s*['\"]" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Localize onde a senha é **gravada** (cadastro, seed, atualização) e onde é **verificada** (login).
2. Determine o algoritmo real: leia a função de hash inteira; teste mentalmente propriedades (é reversível? tem salt? tem custo?).
3. Verifique se há senha padrão quando o campo não é enviado.
4. Verifique a política mínima de senha na validação.
5. Não misture com a exposição do campo na resposta (AP-04).

**Exemplos.**
```python
# Python
user.password = hashlib.md5(pwd.encode()).hexdigest()       # rápido, sem salt
cursor.execute("INSERT INTO users (email, senha) VALUES (?, ?)", (email, senha))  # texto puro
```
```javascript
// Node.js — "hash" reversível baseado em Base64
function encodePwd(p) { return Buffer.from(p).toString('base64'); }
const stored = encodePwd(req.body.password || "changeme");  // senha padrão silenciosa
```

**Evidências necessárias.** Linha de gravação e linha de verificação; trecho da função de hash (se existir); valor padrão ou política, quando aplicável.

**Severidade.**
| Situação | Severidade |
|---|---|
| Texto puro, codificação reversível, hash caseiro ou hash rápido sem salt | CRITICAL |
| Hash adaptativo correto, mas com política mínima trivial ou senha padrão | HIGH |
| Hash adaptativo com parâmetros de custo abaixo do recomendado | MEDIUM |

**Falsos positivos.**
- `generate_password_hash`/`check_password_hash` (Werkzeug), `bcrypt`, `argon2`, `scrypt`, `pbkdf2` com salt.
- MD5/SHA usados para checksums, ETags ou chaves de cache, não para senhas.
- Base64 usado para transporte de dados não sensíveis.

**Direcionamento de correção.** RP-03 — hash adaptativo com salt (preferindo o que o framework/biblioteca padrão já oferece), verificação em tempo constante, remoção de senha padrão, política mínima, re-hash do seed e estratégia de migração de hashes legados.

---

## AP-04 — Sensitive Data Exposure in Responses

**Descrição.** Respostas HTTP que incluem dados que o cliente não deveria receber: senhas (em claro ou hash), tokens, segredos de configuração, dados de cartão, ou PII sensível sem necessidade. Normalmente causado por serializar a entidade de persistência inteira ou por endpoints de diagnóstico que devolvem configuração.

**Princípios violados.** OWASP A01/A02:2021 (Excessive Data Exposure); separação entre entidade de persistência e DTO/schema de resposta; minimização de dados (LGPD/GDPR).

**Sinais de detecção.**
- Métodos de serialização (`to_dict`, `toJSON`, `serialize`, `as_dict`) que incluem `password`, `senha`, `hash`, `token`, `secret`.
- `SELECT *` de tabela de usuários retornado diretamente na resposta.
- `jsonify(row)`, `res.json(user)` com objeto de banco completo.
- Endpoints de health/status/debug devolvendo `SECRET_KEY`, caminho de banco, variáveis de ambiente, flag de debug.
- Inconsistência: uma rota omite o campo sensível e outra o inclui (sinal de exposição não intencional).

```bash
rg -n -i "['\"](password|senha|pass|pwd|hash|token|secret\w*)['\"]\s*:" --glob '!.claude/**'
rg -n -i "def to_dict|toJSON|serialize" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Para cada serializador e cada resposta de rota relacionada a usuários/configuração, liste os campos devolvidos.
2. Rastreie quais rotas usam esse serializador (abrangência).
3. Verifique se as rotas são públicas (sem autenticação), o que amplia o impacto.
4. Se o dado exposto é um segredo de configuração, reporte aqui (exposição) **e** em AP-01 (literal no código), se ambos ocorrerem.

**Exemplos.**
```python
# Python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}
@app.route("/health")
def health(): return {"status": "ok", "secret_key": app.config["SECRET_KEY"]}
```
```javascript
// Node.js
app.get('/users/:id', async (req, res) => res.json(await db.get("SELECT * FROM users WHERE id = ?", [req.params.id])));
```

**Evidências necessárias.** Linha do serializador ou da montagem da resposta com o campo sensível; lista de rotas que o devolvem.

**Severidade.**
| Situação | Severidade |
|---|---|
| Senha em claro, segredo de configuração ou dados de cartão na resposta | CRITICAL |
| Hash de senha, token de sessão ou PII sensível em massa | HIGH |
| PII pontual não necessária (ex.: e-mail de terceiros em listagem pública) | MEDIUM |

**Falsos positivos.**
- Campo sensível presente no modelo, mas explicitamente excluído do serializador.
- Endpoint de login que devolve o token **emitido** para o próprio usuário autenticado (comportamento esperado).
- Campos `password` em schemas de **entrada**.

**Direcionamento de correção.** RP-04 — serializadores/DTOs de saída com lista explícita de campos públicos; remover configuração de endpoints de diagnóstico. **Altera o contrato** (campo deixa de existir na resposta): marcar no relatório.

---

## AP-05 — Sensitive Data in Logs

**Descrição.** Logs (stdout, arquivos, agregadores) recebendo dados sensíveis: números de cartão, CVV, senhas, tokens, chaves de API, ou PII sem necessidade.

**Princípios violados.** OWASP A09:2021 (Security Logging and Monitoring Failures); PCI DSS (não registrar PAN sem mascaramento); minimização de dados (LGPD/GDPR).

**Sinais de detecção.**
- `print`, `console.log`, `logger.*`, `System.out.println` interpolando variáveis com nomes como `card`, `cc`, `cartao`, `cvv`, `password`, `senha`, `token`, `key`, `secret`.
- Log do corpo inteiro da requisição (`console.log(req.body)`, `print(request.json)`).
- Log de objetos de configuração.
- Log de e-mail/CPF/telefone em cada evento.

```bash
rg -n -i "(print|console\.(log|info|debug|error)|log(ger)?\.\w+)\(.*(card|cc\b|cartao|cvv|pass|senha|token|key|secret|req\.body|request\.(json|form))" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Para cada log candidato, identifique a natureza exata do dado registrado (rastreie a variável).
2. Verifique se o log ocorre em fluxo de produção (handler de rota, serviço) ou só em script de desenvolvimento.
3. Distinga do uso de print como logger (AP-23): AP-05 é sobre **o conteúdo** sensível; AP-23 é sobre **o mecanismo**.

**Exemplos.**
```javascript
console.log(`Charging card ${cardNumber} using key ${settings.stripeKey}`);
```
```python
print("Tentativa de login: " + email + " / " + password)
logger.info("payload recebido: %s", request.json)
```

**Evidências necessárias.** Linha do log; origem da variável registrada demonstrando a natureza sensível.

**Severidade.**
| Situação | Severidade |
|---|---|
| Cartão, senha, token ou chave de serviço em log de produção | CRITICAL |
| PII sensível (documento, endereço, saúde) em log | MEDIUM |
| Apenas e-mail/identificador em log de eventos | LOW (reportar junto com AP-23 se o mecanismo também for inadequado) |

**Falsos positivos.**
- Valores mascarados (`****1234`), IDs internos, identificadores de transação.
- Logs em testes automatizados.

**Direcionamento de correção.** RP-05 — remover/mascarar dados sensíveis, logger estruturado com redação de campos, níveis adequados.

---

## AP-06 — Broken Access Control

**Descrição.** Ausência de autenticação e/ou autorização em rotas que manipulam dados de outros usuários, operações administrativas ou destrutivas; tokens falsos ou previsíveis que ninguém verifica; papel/privilégio definido pelo próprio cliente (mass assignment de `role`, `is_admin`).

**Princípios violados.** OWASP A01:2021 (Broken Access Control); OWASP A07:2021 (Identification and Authentication Failures); princípio do menor privilégio; deny by default.

**Sinais de detecção.**
- Nenhum middleware/decorator de autenticação no projeto (`login_required`, `jwt_required`, `@PreAuthorize`, `passport.authenticate`, middleware `auth` antes das rotas).
- Rotas `/admin/*`, `DELETE`, relatórios financeiros, gestão de usuários sem proteção.
- Login que devolve token montado com string fixa + ID (`"token-" + id`) ou não emite credencial nenhuma.
- Métodos de autorização definidos e nunca chamados (`is_admin()`, `has_role()`).
- Cadastro/atualização aceitando `role`, `is_admin`, `active` do corpo da requisição sem checagem de quem pede.

```bash
rg -n -i "login_required|jwt_required|authenticate|authorize|@PreAuthorize|isAuthenticated|verify(Token|Jwt)" --glob '!.claude/**'   # ausência é sinal
rg -n -i "role|is_admin|isAdmin" --glob '!.claude/**'
rg -n -i "token['\"]?\s*[:=]\s*['\"][^'\"]*['\"]\s*\+" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. A partir do inventário de endpoints da Fase 1, marque quais são sensíveis (leitura de dados de terceiros, escrita, exclusão, administrativos).
2. Para cada um, verifique se há qualquer verificação de identidade e de permissão no caminho da requisição.
3. Verifique se o token emitido no login é verificável (assinado) e se alguma rota o verifica.
4. Verifique se campos de privilégio são atribuíveis pelo cliente.

**Exemplos.**
```python
@bp.route("/users/<int:uid>", methods=["DELETE"])
def delete_user(uid): ...                       # sem autenticação
user.role = data.get("role", "user")            # cliente escolhe o próprio papel
return {"token": "tok_" + str(user.id)}         # token previsível, nunca verificado
```
```javascript
app.get('/api/admin/report', (req, res) => { /* sem middleware de auth */ });
```

**Evidências necessárias.** Lista de rotas sensíveis sem proteção (com arquivo:linha); ausência de mecanismo de verificação no projeto; linha de atribuição de privilégio vindo do cliente, quando houver.

**Severidade.**
| Situação | Severidade |
|---|---|
| Rotas administrativas/destrutivas ou de dados de terceiros sem autenticação; escalonamento de privilégio pelo cliente | HIGH |
| Rota pública que devolve credenciais ou executa operação arbitrária | CRITICAL (normalmente coberta por AP-04 ou AP-07) |
| Autenticação existe, mas é inconsistente entre rotas equivalentes | MEDIUM |

**Falsos positivos.**
- Rotas intencionalmente públicas (health básico, catálogo público, login, cadastro sem campo de privilégio).
- Proteção aplicada globalmente (middleware registrado no app ou no router antes das rotas). Verifique o registro antes de concluir.
- Proteção feita por API gateway/proxy documentado no projeto.

**Direcionamento de correção.** RP-06 — autenticação verificável e autorização por papel via middleware/decorator; privilégios atribuídos apenas por administradores. **Altera o contrato** (rotas passam a exigir credencial): marcar no relatório.

---

## AP-07 — Unsafe Administrative / Debug Endpoints

**Descrição.** Endpoints cuja própria funcionalidade é perigosa: executar SQL ou comandos arbitrários enviados pelo cliente, resetar/apagar o banco, recarregar seeds, expor variáveis de ambiente, consoles de depuração. Diferente de AP-02 (não há injeção: a execução arbitrária é o objetivo) e de AP-06 (mesmo com autenticação, muitos desses endpoints não deveriam existir em produção).

**Princípios violados.** OWASP A01:2021 e A05:2021; menor privilégio; separação entre ferramentas operacionais e API pública; separação de camadas (rota acessando a persistência diretamente).

**Sinais de detecção.**
- Rota que lê `sql`, `query`, `cmd`, `command`, `script` do corpo e passa para `execute`, `exec`, `eval`, `system`.
- Rotas como `/reset`, `/wipe`, `/seed`, `/debug`, `/env`, `/console`, `/internal/*`.
- Sequência de `DELETE FROM` / `DROP TABLE` em handler de rota.

```bash
rg -n -i "(get|\[)\s*\(?\s*['\"](sql|query|cmd|command|script)['\"]" --glob '!.claude/**'
rg -n -i "reset|drop table|delete from \w+\s*['\"]?\s*\)" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Leia o handler inteiro: confirme que a entrada do cliente é executada como código/consulta, ou que a operação é destrutiva em massa.
2. Verifique se há qualquer proteção (autenticação, flag de ambiente, bloqueio em produção).
3. Avalie se há uso legítimo (ex.: reset só em ambiente de teste) para orientar a correção (remover × mover para CLI × proteger).

**Exemplos.**
```python
@app.route("/internal/sql", methods=["POST"])
def run_sql():
    cursor.execute(request.json["statement"])    # console SQL público
```
```javascript
app.post('/debug/exec', (req, res) => res.send(eval(req.body.code)));
```

**Evidências necessárias.** Linhas do handler mostrando a origem da entrada e a execução/destruição; ausência de proteção.

**Severidade.**
| Situação | Severidade |
|---|---|
| Execução arbitrária de SQL/código ou destruição total de dados sem autenticação | CRITICAL |
| Mesma funcionalidade, mas protegida por autenticação de administrador | HIGH (ainda inadequada para API pública) |
| Endpoint de diagnóstico que expõe só metadados não sensíveis | LOW |

**Falsos positivos.**
- Comandos de CLI/manage (`flask seed`, `npm run seed`) fora da API HTTP.
- Endpoints de teste registrados apenas quando uma configuração de teste está ativa, com verificação explícita.

**Direcionamento de correção.** RP-07 — remover execução arbitrária; mover operações de manutenção para comandos de CLI/scripts; se precisarem permanecer, proteger com autenticação + papel + bloqueio por ambiente. **Altera o contrato**: marcar no relatório.

---

# Grupo 2 — Arquitetura

## AP-08 — God Class / God Module

**Descrição.** Uma única classe ou arquivo concentra responsabilidades de **todas** as camadas: conexão/persistência, criação de schema/seed, roteamento HTTP, validação, regras de negócio e formatação de resposta. Qualquer mudança toca a mesma unidade.

**Princípios violados.** SRP; separação MVC; OCP (novos comportamentos exigem editar a classe central); alta coesão.

**Sinais de detecção.**
- Uma classe/arquivo que, ao mesmo tempo: abre conexão ou executa SQL/ORM **e** registra rotas ou recebe `req`/`request` **e** contém regras de negócio (cálculos, decisões de domínio).
- Classes com nomes genéricos de orquestração total: `Manager`, `Handler`, `Core`, `Main`, `System`, `App` como classe, `Service` único.
- Métodos com dezenas de linhas e vários níveis de aninhamento.
- Arquivo que atende vários domínios sem divisão.

```bash
# arquivos que contêm ao mesmo tempo roteamento e persistência
rg -l "(app|router)\.(get|post|put|delete)\(|@\w+\.route\(" --glob '!.claude/**' | xargs rg -l "execute\(|\.run\(|\.query\(|session\.|\.all\("
```

**Estratégia de investigação.**
1. Para o arquivo/classe candidato, liste cada método/função e a responsabilidade dele (use a tabela de responsabilidades de `project-analysis.md`).
2. Confirme a presença das **três** responsabilidades: HTTP/roteamento, persistência e regra de negócio.
3. Meça tamanho (linhas), número de domínios atendidos e profundidade de aninhamento.
4. Se faltar alguma das três (ex.: rotas estão em outro arquivo), reclassifique como AP-09.

**Exemplos.**
```javascript
class Core {
  constructor() { this.db = new Database("./clinic.db"); }
  bootstrap() { this.db.run("CREATE TABLE ..."); this.db.run("INSERT ... seed"); }
  routes(app) {
    app.post("/appointments", (req, res) => { /* validação + regra de cobrança + 3 INSERTs */ });
  }
}
```
```python
# server.py com rotas + sqlite3 + cálculo de multa + formatação, para 4 domínios
```

**Evidências necessárias.** Intervalo de linhas da unidade; lista de responsabilidades com linhas representativas de cada uma.

**Severidade.**
| Situação | Severidade |
|---|---|
| Roteamento + persistência + regras de negócio na mesma unidade | CRITICAL (exemplo literal do curso) |
| Duas das três responsabilidades, vários domínios | HIGH (reportar como AP-09) |

**Falsos positivos.**
- Arquivo de composição (`app.py`, `main.ts`) que apenas instancia e conecta componentes, sem regras.
- Microaplicações intencionalmente de arquivo único com 1–2 rotas triviais (avaliar o contexto e registrar).

**Direcionamento de correção.** RP-08 — decompor por responsabilidade (config, database, models, repositories, services, controllers, routes) com um composition root que injeta as dependências.

---

## AP-09 — Mixed Responsibilities (Fat Controller / Logic in Data Layer)

**Descrição.** Responsabilidades em camadas erradas, mesmo havendo alguma separação nominal: regras de negócio pesadas em handlers de rota/controllers; regras de negócio ou efeitos colaterais (notificações) dentro da camada de dados; controllers/rotas acessando a persistência diretamente; um módulo de dados atendendo vários domínios.

**Princípios violados.** SRP; MVC (controllers finos, regras no domínio/serviço, persistência isolada); baixa coesão; testabilidade.

**Sinais de detecção.**
- Handler de rota com mais de ~30 linhas contendo validação + cálculos + persistência + serialização.
- Cálculos de domínio (descontos, totais, estatísticas, transições de status) dentro de funções de acesso a dados.
- Rotas/controllers que executam SQL ou chamam o ORM diretamente (`db.session.add`, `Model.query`, `cursor.execute`) quando existe (ou deveria existir) camada de dados.
- Notificações, e-mails, chamadas externas disparadas de dentro do controller ou do model.
- Controle de transação (`commit`/`rollback`) espalhado nos handlers.

```bash
rg -n "cursor\.execute|\.query\.|session\.(add|commit|delete)|db\.(run|all|get)\(" --glob '!.claude/**' --glob '**/*route*' --glob '**/*controller*'
```

**Estratégia de investigação.**
1. Para cada handler/controller, classifique cada bloco: HTTP, validação, regra, persistência, serialização.
2. Para cada função da camada de dados, verifique se contém regras de negócio ou efeitos colaterais.
3. Meça abrangência: quantos handlers seguem o padrão.
4. Se a mesma unidade também faz roteamento, reclassifique como AP-08.

**Exemplos.**
```python
# regra de negócio dentro da camada de dados
def late_fees_report():
    days = cursor.execute("SELECT SUM(days_late) FROM loans").fetchone()[0]
    fee = days * 2.5 if days > 30 else days * 1.5        # política de multa na camada de dados
```
```javascript
// controller faz tudo
router.post('/reservations', async (req, res) => {
  if (!req.body.email || !req.body.email.includes('@')) ...
  const event = await Event.findByPk(req.body.eventId);   // persistência direta
  const soldOut = event.taken + req.body.seats > event.capacity;  // regra de domínio
  await Reservation.create({...}); await mailer.send(...); // efeito colateral
});
```

**Evidências necessárias.** Linhas representativas de cada responsabilidade misturada; quantidade de handlers/funções afetados.

**Severidade.**
| Situação | Severidade |
|---|---|
| Padrão sistemático (maioria dos handlers ou módulo de dados de vários domínios) | HIGH (exemplo literal do curso: "lógicas de negócio pesadas presas dentro de Controllers") |
| Ocorrência pontual em 1–2 handlers | MEDIUM |

**Falsos positivos.**
- Controllers que fazem apenas orquestração simples (chamar serviço, montar resposta).
- Validação de formato HTTP (presença de campos, tipos) no controller — é aceitável; regras de domínio não.
- Projetos CRUD triviais em que a "regra" é apenas persistir (avaliar se a camada de serviço agregaria valor).

**Direcionamento de correção.** RP-09 (extrair serviços, controllers finos) e RP-10 (isolar persistência em repositórios/models).

---

## AP-10 — Bypassed or Orphaned Layers

**Descrição.** O projeto **tem** abstrações (serviços, validadores, utilitários, constantes, métodos de domínio nos models), mas elas não são usadas: a lógica real foi reimplementada nas rotas. A estrutura de pastas sugere uma arquitetura que o fluxo de execução não segue. Típico de projetos parcialmente organizados.

**Princípios violados.** SRP; DRY; coesão; "fonte única da verdade"; clareza arquitetural (a estrutura engana o leitor).

**Sinais de detecção.**
- Módulos em `services/`, `validators/`, `utils/`, `helpers/` não importados por nenhum outro arquivo.
- Funções/métodos de domínio (`is_late`, `validate_*`, `can_*`, `calculate_*`) definidos e nunca chamados, enquanto a mesma lógica aparece inline nas rotas.
- Constantes de domínio definidas (`VALID_STATUSES`) e literais equivalentes usados nas rotas.
- Imports de helpers que nunca são chamados.

```bash
# para cada função/classe definida em services/utils/models, contar referências fora da definição
rg -n "^\s*(def|class|function|export function|const \w+ = \()\s*(\w+)" --glob '!.claude/**' -r '$2' -o
rg -n -w "<nome>" --glob '!.claude/**'     # repetir para cada nome; só a definição = órfão
```

**Estratégia de investigação.**
1. Liste os símbolos públicos das camadas auxiliares (services, utils, validators, métodos de model).
2. Para cada um, busque referências no projeto inteiro. Uma única ocorrência (a definição) indica abstração órfã.
3. Para cada órfão, procure a lógica equivalente reimplementada em outro lugar (isso diferencia AP-10 de AP-21: aqui há uma camada ignorada **e** lógica duplicada no lugar errado).
4. Registre o mapa: abstração existente → lugares que deveriam usá-la.

**Exemplos.**
```python
# models/order.py
def is_late(self): return self.due < now() and self.status not in FINAL
# routes/orders.py — reimplementa em vez de chamar o método
late = o.due < datetime.now() and o.status != "done" and o.status != "cancelled"
```
```javascript
// services/emailService.js existe e nunca é importado; o controller usa console.log("enviando email")
```

**Evidências necessárias.** Arquivo:linha da abstração; resultado da busca mostrando zero usos; arquivo:linha da reimplementação equivalente.

**Severidade.**
| Situação | Severidade |
|---|---|
| Camadas inteiras (serviços/validadores) desconectadas, com a lógica real nas rotas | HIGH (geralmente reportar junto com AP-09 se ambos forem a mesma causa) |
| Apenas alguns helpers/métodos sem uso, sem reimplementação | LOW (reportar como AP-21) |

**Falsos positivos.**
- Símbolos usados dinamicamente (registro por nome, plugins, `getattr`, injeção por reflexão) ou por testes, CLIs, jobs.
- APIs públicas de biblioteca (o projeto é uma lib).

**Direcionamento de correção.** RP-16 — reconectar as abstrações existentes (usar os métodos/validadores/serviços já escritos), consolidar a lógica duplicada nelas, remover o que continuar sem propósito.

---

## AP-11 — Global Mutable State

**Descrição.** Estado mutável compartilhado no escopo do módulo/processo: conexões de banco globais reutilizadas por todas as requisições, caches em objetos globais sem limite, contadores/acumuladores globais, singletons mutáveis exportados. Cria acoplamento oculto, condições de corrida e impede testes isolados.

**Princípios violados.** Evitar estado global mutável; DIP; isolamento por requisição; thread-safety.

**Sinais de detecção.**
- `global x` (Python) ou variáveis de módulo reatribuídas dentro de funções.
- `let`/`var` no topo do módulo com objetos mutáveis exportados (`module.exports = { cache }`).
- Conexão criada uma vez e guardada em variável de módulo; `check_same_thread=False` (SQLite) desligando a proteção de concorrência.
- Caches `{}`/`dict()` globais preenchidos por requisição sem expiração/limite.
- Atributos de classe mutáveis usados como estado compartilhado.

```bash
rg -n "^\s*global\s+\w+" --glob '!.claude/**'
rg -n "check_same_thread\s*=\s*False" --glob '!.claude/**'
rg -n "^(let|var)\s+\w+\s*=\s*(\{|\[|0|null|new )" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Para cada estado global, liste quem escreve e quem lê (abrangência).
2. Verifique se é acessado por requisições concorrentes (servidor multi-thread/assíncrono).
3. Verifique crescimento sem limite (memória) e se o estado é efetivamente lido (estado sem leitor também é AP-21).
4. Se o estado global é o **mecanismo de acoplamento** (todos importam a conexão global), reporte AP-11 e AP-12 juntos em um único finding, citando os dois IDs — são a mesma causa.

**Exemplos.**
```python
_conn = None
def get_db():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect("app.db", check_same_thread=False)
    return _conn
```
```javascript
let cache = {};
function remember(key, value) { cache[key] = value; }   // cresce sem limite
module.exports = { cache, remember };
```

**Evidências necessárias.** Linha de declaração; linhas de escrita e de leitura; lista de módulos que acessam.

**Severidade.**
| Situação | Severidade |
|---|---|
| Estado global usado por toda a aplicação (conexão/sessão compartilhada entre requisições) | HIGH (exemplo literal do curso) |
| Estado global restrito a um único ponto de uso | MEDIUM |
| Constante imutável em escopo de módulo | Não reportar |

**Falsos positivos.**
- Constantes imutáveis, configuração somente leitura carregada no boot.
- Objetos de framework projetados para serem globais e seguros (`db = SQLAlchemy()` com sessão por contexto, `app = Flask(__name__)`, pool de conexões thread-safe, `logger` de módulo).

**Direcionamento de correção.** RP-11 — gerenciar recursos por requisição/contexto ou por injeção a partir de um composition root; caches injetados com TTL/limite; remover estado sem leitor.

---

## AP-12 — Tight Coupling & Hidden Initialization Side Effects

**Descrição.** Componentes criam ou importam diretamente suas dependências concretas (banco, clientes externos, serviços), sem ponto de injeção; funções com efeitos colaterais ocultos na inicialização (criar schema, popular seed ou conectar ao banco ao importar um módulo ou ao "obter conexão").

**Princípios violados.** DIP; injeção de dependência; separação entre inicialização/migração e acesso a dados; princípio da menor surpresa.

**Sinais de detecção.**
- Construtores que instanciam infraestrutura (`this.db = new Database(...)`, `self.client = SmtpClient(...)`).
- Todos os módulos importam a mesma função/objeto concreto de banco (`from database import get_db`).
- `get_db()`/`connect()` que também executa `CREATE TABLE` e `INSERT` de seed.
- Código executado no import (`db.create_all()` no topo do módulo, conexão aberta no import).
- Ausência de app factory/composition root.

**Estratégia de investigação.**
1. Para cada dependência de infraestrutura, identifique quem a cria e como os consumidores a obtêm.
2. Verifique se é possível substituí-la em teste sem alterar o código (há parâmetro, fábrica, contêiner?).
3. Leia funções de conexão/inicialização procurando DDL e seed.
4. Verifique código em nível de módulo que tenha efeitos colaterais no import.

**Exemplos.**
```python
def get_db():
    conn = sqlite3.connect(PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS ...")    # schema escondido na obtenção da conexão
    if not conn.execute("SELECT 1 FROM users").fetchone():
        conn.execute("INSERT INTO users ...")          # seed escondido
    return conn
```
```javascript
class OrderService { constructor() { this.db = new sqlite3.Database('./prod.db'); } }  // sem injeção
```

**Evidências necessárias.** Linhas de criação da dependência; lista de consumidores acoplados; linhas dos efeitos colaterais ocultos.

**Severidade.**
| Situação | Severidade |
|---|---|
| Acoplamento direto em toda a aplicação, sem ponto de injeção | HIGH (exemplo literal do curso) |
| Acoplamento localizado em um componente | MEDIUM |
| Somente efeito colateral de inicialização (schema/seed) em local inesperado | MEDIUM |

**Falsos positivos.**
- Extensões de framework inicializadas com padrão de fábrica (`db.init_app(app)`).
- Scripts de seed/migração explícitos e separados.

**Direcionamento de correção.** RP-11 — composition root/app factory, injeção de dependências por construtor ou parâmetro, schema e seed em módulo/script dedicados.

---

# Grupo 3 — Dados

## AP-13 — Missing Transaction Management

**Descrição.** Operações com várias escritas dependentes (ex.: criar reserva + cobrar + baixar capacidade; consulta + fatura + histórico) executadas sem transação atômica, permitindo estados parciais em caso de falha. Inclui a variação em que o fluxo é escrito em callbacks profundamente aninhados ("pyramid of doom"), o que torna a atomicidade e o tratamento de erro praticamente impossíveis.

**Princípios violados.** Atomicidade (ACID); Unit of Work; uso de promises/async-await para fluxo assíncrono legível.

**Sinais de detecção.**
- Duas ou mais escritas (`INSERT`/`UPDATE`/`DELETE`, `session.add`, `Model.create`) em sequência no mesmo fluxo, sem `BEGIN`/`COMMIT`/`ROLLBACK`, `with session.begin()`, `transaction(`, `@Transactional`.
- Commits intermediários (`commit()` entre escritas do mesmo fluxo).
- Erro em escrita posterior respondido sem desfazer as anteriores.
- Callbacks aninhados com 3+ níveis contendo escritas; `const self = this` para contornar o escopo.
- Validação ("verificar capacidade") separada da escrita ("debitar capacidade") sem isolamento.

```bash
rg -n -i "begin|commit|rollback|transaction" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Para cada fluxo de escrita do inventário, liste as escritas na ordem e os pontos de falha entre elas.
2. Verifique se existe transação englobando todas.
3. Descreva o estado inconsistente resultante de uma falha na 2ª/3ª escrita.
4. Avalie a importância do fluxo (principal de negócio/receita × auxiliar).

**Exemplos.**
```javascript
db.run("INSERT INTO appointments ...", [p, slot], function (err) {
  db.run("INSERT INTO invoices ...", [this.lastID, fee], function (err) {
    if (err) return res.status(500).send("erro");     // consulta já gravada, sem fatura
    db.run("INSERT INTO history ...", [...], () => res.json({ ok: true }));
  });
});
```
```python
cursor.execute("INSERT INTO reservations ...")
for seat in seats:
    cursor.execute("INSERT INTO reserved_seats ...")
    cursor.execute("UPDATE events SET available = available - 1 ...")   # falha aqui deixa reserva parcial
conn.commit()
```

**Evidências necessárias.** Intervalo de linhas do fluxo; lista ordenada das escritas; ausência de transação; cenário concreto de inconsistência.

**Severidade.**
| Situação | Severidade |
|---|---|
| Fluxo principal do negócio (vendas, pagamento, matrícula) com escritas dependentes sem transação | HIGH |
| Fluxo secundário ou com duas escritas de baixo impacto | MEDIUM |

**Falsos positivos.**
- Framework/ORM com transação implícita por requisição configurada (verifique a configuração).
- Uma única instrução atômica (`INSERT ... SELECT`, `UPDATE` único).
- SQLite em modo autocommit desligado com um único `commit()` no fim **e** rollback no erro — isso já é transação (confira o rollback).

**Direcionamento de correção.** RP-12 — envolver o fluxo em transação explícita no serviço (Unit of Work), com rollback em erro; achatar callbacks com async/await; decidir condições (ex.: pagamento aprovado) antes de gravar.

---

## AP-14 — N+1 Queries

**Descrição.** Uma consulta inicial retorna N registros e, para cada um, o código executa novas consultas para buscar dados relacionados, totalizando 1 + N (ou 1 + N + M) consultas onde uma ou poucas bastariam. Em ORMs aparece como lazy loading dentro de laços.

**Princípios violados.** Anti-pattern N+1 Select; delegar junções e agregações ao banco (JOIN, IN, GROUP BY); eager loading.

**Sinais de detecção.**
- Chamada de consulta dentro de `for`/`forEach`/`map`/`while` que itera sobre o resultado de outra consulta.
- ORM: acesso a relacionamento (`obj.relacao`, `len(member.loans)`) ou `Model.query.get(x.fk)` dentro de laço.
- Múltiplos `count()` separados para cada valor de uma categoria (status, prioridade) em vez de `GROUP BY`.
- Carregar a tabela inteira em memória para filtrar/contar em Python/JS.
- Contadores manuais de callbacks pendentes para saber quando responder.

```bash
rg -n -A6 "for .* in .*(fetchall|\.all\(\)|query)|\.forEach\(|\.map\(" --glob '!.claude/**' | rg "execute|\.get\(|\.all\(|query|find"
```

**Estratégia de investigação.**
1. Para cada laço sobre resultado de consulta, verifique se o corpo executa consulta.
2. Calcule a fórmula de consultas (1 + N, 1 + N + M, 1 + C + 2E) em função do volume.
3. Verifique se o ORM já declara relacionamentos que permitiriam eager loading.
4. Agrupe todas as ocorrências em um finding com a lista de endpoints afetados.

**Exemplos.**
```python
for loan in Loan.query.all():
    book = Book.query.get(loan.book_id)        # 1 consulta por empréstimo
```
```javascript
const doctors = await all(db, "SELECT * FROM doctors");
for (const d of doctors) {
  d.appointments = await all(db, "SELECT * FROM appointments WHERE doctor_id = ?", [d.id]);
}
```

**Evidências necessárias.** Linha da consulta externa, linha da consulta dentro do laço, fórmula de consultas, endpoint afetado.

**Severidade.**
| Situação | Severidade |
|---|---|
| N+1 em listagens/relatórios | MEDIUM (exemplo literal do curso) |
| N+1 em fluxo de alto volume que já causa timeouts demonstráveis | HIGH (exige evidência) |
| Laço sobre lista pequena e fixa (ex.: 3 constantes) | Não reportar, ou LOW |

**Falsos positivos.**
- Laço com consulta em lote já otimizada (`WHERE id IN (...)` fora do laço).
- Eager loading já configurado (`joinedload`, `include`, `selectinload`, `populate`).
- Iteração sobre coleção já carregada em memória sem novas consultas.

**Direcionamento de correção.** RP-13 — JOIN, consulta em lote com IN, eager loading, agregação com GROUP BY no banco.

---

## AP-15 — Missing Referential Integrity / Unsafe Delete

**Descrição.** Relações entre entidades sem chaves estrangeiras ou política de exclusão; exclusão de entidade pai deixando registros filhos órfãos; exclusões que respondem sucesso sem verificar se algo foi afetado.

**Princípios violados.** Integridade referencial; regras de exclusão explícitas (cascade, restrict, soft delete, anonimização); consistência de dados.

**Sinais de detecção.**
- DDL com colunas `*_id` sem `REFERENCES`/`FOREIGN KEY`; ORM sem `ForeignKey`/relacionamento declarado.
- SQLite sem `PRAGMA foreign_keys = ON` (FKs não são aplicadas por padrão).
- `DELETE FROM pai WHERE id = ?` sem tratar filhos.
- Mensagens ou comentários admitindo dados "sujos"/órfãos.
- Exclusão que não verifica linhas afetadas (`changes`, `rowcount`, `affectedRows`).

```bash
rg -n -i "create table" --glob '!.claude/**'
rg -n -i "delete from|\.delete\(|destroy\(" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. A partir do schema, liste relações pai→filho e verifique FKs e políticas.
2. Para cada exclusão de entidade pai, verifique o que acontece com os filhos.
3. Verifique se relatórios/consultas tratam órfãos (ex.: exibem "Unknown").
4. Avalie a natureza dos dados filhos (financeiros exigem preservação/anonimização, não cascade).

**Exemplos.**
```sql
CREATE TABLE loans (id INTEGER PRIMARY KEY, member_id INTEGER, book_id INTEGER);  -- sem FK
```
```javascript
app.delete('/members/:id', (req, res) => db.run("DELETE FROM members WHERE id = ?", [req.params.id], () => res.send("ok")));
```

**Evidências necessárias.** Linhas do schema e da exclusão; relação afetada; consequência concreta (órfãos, relatórios inconsistentes).

**Severidade.**
| Situação | Severidade |
|---|---|
| Exclusões que geram órfãos em dados de negócio/financeiros | MEDIUM |
| Integridade ausente com corrupção sistemática demonstrada em fluxo principal | HIGH |
| ORM com cascade configurado e consistente | Não reportar |

**Falsos positivos.**
- Bancos não relacionais com modelagem embutida intencional.
- Cascade/soft delete implementados na aplicação de forma consistente.

**Direcionamento de correção.** RP-19 — FKs com política adequada, exclusão em serviço transacional, verificação de linhas afetadas (404), soft delete/anonimização para dados financeiros. Mudança de schema e de comportamento de exclusão **pode alterar o contrato**: marcar no relatório.

---

# Grupo 4 — Qualidade

## AP-16 — Insufficient Input Validation

**Descrição.** Entradas validadas apenas quanto à presença, sem verificação de tipo, formato, faixa e existência de referências. Gera dados corrompidos (quantidades negativas, totais negativos), erros 500 no lugar de 400, e em runtimes de processo único pode derrubar a aplicação.

**Princípios violados.** Validação na fronteira (fail fast); invariantes de domínio; nunca confiar em entrada; robustez.

**Sinais de detecção.**
- Validações do tipo `if not x` / `if (!x)` como única checagem.
- Operações sobre campos crus da requisição: comparação (`x < 0`), conversão (`int(x)`, `parseInt`), métodos de string (`x.startsWith`) sem verificar tipo.
- `request.get_json()`/`req.body` usado sem verificar se é objeto (pode ser `None`/`undefined`).
- Quantidades/preços sem checagem de positividade; IDs de referência sem verificação de existência.
- Atribuição direta de campos do corpo a entidades (`user.active = data['active']`).
- Validação de criação e de atualização divergentes.

**Estratégia de investigação.**
1. Para cada endpoint de escrita, liste os campos lidos e as checagens aplicadas a cada um.
2. Para cada campo, pergunte: e se vier com tipo errado, negativo, vazio, enorme, ou referenciando ID inexistente?
3. Determine o efeito: 400 correto, 500, dado corrompido ou queda do processo.
4. Em runtimes assíncronos (Node), verifique se uma exceção em callback escaparia do ciclo da requisição (queda do processo).

**Exemplos.**
```python
seats = data.get("seats")
if event.available < seats: ...             # seats negativo passa e AUMENTA a capacidade depois
page = int(request.args["page"])            # "abc" → ValueError → 500
```
```javascript
if (!card) return res.status(400).send();
const refused = card.endsWith("0000");     // card numérico → TypeError dentro de callback → processo cai
```

**Evidências necessárias.** Linhas onde o campo é lido e usado; checagem ausente; consequência (demonstrada por leitura do fluxo).

**Severidade.**
| Situação | Severidade |
|---|---|
| Validação ausente (só presença, tipos não verificados), erros 500 ou corrupção localizada | MEDIUM (exemplo literal do curso) |
| Entrada malformada derruba o processo inteiro ou causa perda total de dados | HIGH (regra de escalonamento) |

**Falsos positivos.**
- Validação feita por schema/framework (pydantic, marshmallow `load`, joi/zod, conversores de rota tipados, DTOs anotados).
- Campos opcionais com default seguro e tipo coerente.

**Direcionamento de correção.** RP-14 — schema/validator único por operação, aplicado na fronteira; invariantes de domínio no serviço; 400/404/422 apropriados.

---

## AP-17 — Improper Error Handling

**Descrição.** Tratamento de erros que esconde causas, vaza detalhes internos ou é inconsistente: `except Exception`/`catch (e)` devolvendo `str(e)` ao cliente; `except:` sem tipo; erros de callback ignorados; sucesso respondido após falha; formatos de erro diferentes por rota; ausência de handler centralizado; exceções que escapam do ciclo da requisição.

**Princípios violados.** Tratamento centralizado de erros; capturar exceções específicas; DRY; OWASP A05:2021 (mensagens verbosas); contrato de API consistente.

**Sinais de detecção.**
- `except:` (sem tipo), `except Exception as e: return {"error": str(e)}, 500`.
- `catch (e) { res.status(500).send(e.message) }` repetido por rota.
- Callbacks `(err, rows) =>` sem `if (err)`; promessas sem `.catch`/`try`.
- Ausência de `@app.errorhandler`, `app.use((err, req, res, next) => ...)`, `@ControllerAdvice`.
- Respostas de erro alternando texto e JSON, chaves diferentes (`erro`, `error`, `msg`).
- Exclusão/atualização respondendo sucesso sem verificar linhas afetadas.
- Exceções engolidas sem log.

```bash
rg -n "except\s*:|except Exception" --glob '!.claude/**'
rg -n "str\(e\)|e\.message|err\.message" --glob '!.claude/**'
rg -n "errorhandler|app\.use\(\s*\(err" --glob '!.claude/**'      # ausência é sinal
```

**Estratégia de investigação.**
1. Conte os blocos de captura e classifique: genérico, sem tipo, específico.
2. Verifique o que é devolvido ao cliente em cada caso e se há log.
3. Verifique a existência de handler central.
4. Verifique callbacks/promises sem tratamento de erro.
5. Agrupe em um finding com as localizações.

**Exemplos.**
```python
try: ...
except Exception as e:
    return jsonify({"error": str(e)}), 500   # vaza detalhe interno; erro do cliente vira 500
```
```javascript
db.all(sql, [], (err, rows) => { res.json(rows.length) });   // err ignorado; rows undefined lança
```

**Evidências necessárias.** Localizações dos blocos; exemplo do que é devolvido; ausência de handler central.

**Severidade.**
| Situação | Severidade |
|---|---|
| Padrão genérico/inconsistente, vazamento de mensagem técnica, erros ignorados | MEDIUM |
| Exceção não tratada encerra o processo (comprovado pelo fluxo) | HIGH (se ainda não coberto por AP-16 escalonado) |

**Falsos positivos.**
- `except Exception` na borda mais externa (handler central) que registra log e devolve mensagem genérica — é o padrão correto.
- Re-lançamento após log (`except X: log; raise`).

**Direcionamento de correção.** RP-15 — exceções de domínio, handler centralizado mapeando para 400/404/409/500, log do detalhe técnico, corpo de erro padronizado.

---

## AP-18 — Code Duplication

**Descrição.** Blocos de lógica repetidos: mapeamento linha→objeto, serialização, validações, regras de domínio e consultas quase idênticas. As cópias tendem a divergir, gerando comportamentos inconsistentes entre endpoints.

**Princípios violados.** DRY; fonte única da verdade.

**Sinais de detecção.**
- Dicionários/objetos montados campo a campo de forma idêntica em várias funções.
- Funções quase iguais diferindo apenas em um `WHERE`/filtro.
- Mesma regex, lista de valores válidos ou checagem em vários arquivos.
- Mesma regra de domínio reimplementada em várias rotas.
- Validação de criação copiada para atualização (verifique divergências!).

**Estratégia de investigação.**
1. Compare funções com nomes paralelos (`create_x`/`update_x`, `list_all`/`list_by_owner`).
2. Busque literais repetidos (listas, regex) e blocos de serialização.
3. **Verifique divergências entre as cópias** — elas transformam duplicação em defeito e reforçam a evidência.
4. Agrupe por tipo de duplicação em um finding, com as localizações.

**Exemplos.**
```python
# idêntico em 3 funções
result.append({"id": r["id"], "title": r["title"], "author": r["author"], "isbn": r["isbn"]})
```
```javascript
// mesma regex de e-mail em 3 arquivos, uma delas diferente
```

**Evidências necessárias.** Pares/conjuntos de localizações duplicadas; divergências encontradas.

**Severidade.**
| Situação | Severidade |
|---|---|
| Regras/validações/serialização replicadas em vários pontos (especialmente com divergência) | MEDIUM (exemplo literal do curso) |
| Repetição pequena e local | LOW |

**Falsos positivos.**
- Semelhança acidental entre códigos de domínios diferentes que evoluem de forma independente.
- Testes com setup repetido por clareza.

**Direcionamento de correção.** RP-16 — extrair serializador/validador/consulta única, reutilizada por todos os pontos; resolver divergências preservando o comportamento mais correto (documentar a escolha).

---

## AP-19 — Deprecated / Legacy APIs

**Descrição.** Uso de APIs marcadas como deprecated, removidas ou legadas na versão da linguagem/framework/biblioteca **declarada no projeto**. Cada ocorrência deve vir com o **equivalente moderno**.

**Princípios violados.** Manter dependências em APIs suportadas; compatibilidade futura; datetimes com fuso.

**Sinais de detecção.** Use a tabela abaixo como ponto de partida e confirme sempre contra a versão declarada (manifesto/lockfile).

| Ecossistema | API obsoleta | Status | Equivalente moderno |
|---|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | Deprecated (3.12) | `datetime.now(timezone.utc)`, `datetime.fromtimestamp(ts, timezone.utc)` |
| Python ≥ 3.12 | `distutils`, `imp` | Removidos (3.12) | `setuptools`/`packaging`, `importlib` |
| Python ≥ 3.13 | `cgi`, `cgitb`, `crypt`, `telnetlib`, `pipes` | Removidos (3.13) | `email`/framework web, `hashlib`/bibliotecas de hash, `subprocess`, `shlex` |
| Python | `pkg_resources` | Deprecated | `importlib.metadata`, `importlib.resources` |
| SQLAlchemy 2.x / Flask-SQLAlchemy 3.x | `Model.query.get(id)`, `session.query(M).get(id)` | Legacy (`LegacyAPIWarning`) | `db.session.get(Model, id)` |
| Flask-SQLAlchemy 3.x | `Model.query.get_or_404(id)` | Legacy | `db.get_or_404(Model, id)` |
| SQLAlchemy 2.x | `engine.execute()`, execução de string SQL crua | Removido (2.0) | `with engine.connect() as c: c.execute(text(...))` |
| SQLAlchemy 2.x | `sqlalchemy.ext.declarative.declarative_base` | Movido/deprecated | `sqlalchemy.orm.DeclarativeBase` / `sqlalchemy.orm.declarative_base` |
| Flask ≥ 2.3 | `@app.before_first_request` | Removido (2.3) | Inicialização na app factory / `with app.app_context()` |
| Flask ≥ 2.3 | `app.json_encoder` / `JSONEncoder` customizado | Removido (2.3) | `app.json` (provider `DefaultJSONProvider`) |
| Flask ≥ 3.0 | `from flask import escape, Markup` | Removido (3.0) | `from markupsafe import escape, Markup` |
| Flask ≥ 3.0 | `_app_ctx_stack`, `_request_ctx_stack` | Removido (3.0) | `flask.g`, `current_app`, `request` |
| Flask ≥ 2.2 | `send_file(attachment_filename=...)` | Removido | `send_file(download_name=...)` |
| Node.js | `new Buffer(x)` | Deprecated (DEP0005) | `Buffer.from(x)`, `Buffer.alloc(n)` |
| Node.js | `crypto.createCipher` / `createDecipher` | Removido (Node 22) | `crypto.createCipheriv` com IV aleatório |
| Node.js | `url.parse()` | Legacy | `new URL(input, base)` |
| Node.js | `fs.exists()` | Deprecated | `fs.existsSync()` / `fs.promises.access()` |
| Node.js | `util.isArray`, `util.isDate` etc. | Deprecated | `Array.isArray`, `instanceof Date` |
| Node.js | `querystring` | Legacy | `URLSearchParams` |
| Express 4 | `req.param(name)` | Deprecated (removido no 5) | `req.params`, `req.query`, `req.body` |
| Express 4 | `res.send(status)`, `res.json(status, body)`, `res.send(body, status)` | Deprecated (removido no 5) | `res.status(code).send(body)` / `.json(body)` |
| Express 4 | `res.sendfile()`, `app.del()` | Deprecated | `res.sendFile()`, `app.delete()` |
| Express 4 | `bodyParser()` sem método, `express.bodyParser` | Deprecated | `express.json()`, `express.urlencoded()` (Express ≥ 4.16) |
| Java | `new Integer(x)`, `new Double(x)` | Deprecated (9) | `Integer.valueOf(x)` |
| PHP | `mysql_*` | Removido (7.0) | `PDO` / `mysqli` com prepared statements |

```bash
rg -n "utcnow\(|utcfromtimestamp\(|\.query\.get\(|query\.get_or_404\(|before_first_request|new Buffer\(|req\.param\(|createCipher\(|url\.parse\(" --glob '!.claude/**'
```

**Estratégia de investigação.**
1. Determine a versão da linguagem/framework/biblioteca declarada (e resolvida no lockfile). A obsolescência depende da versão.
2. Busque as APIs da tabela e outras que você conheça para a stack detectada; para APIs fora da tabela, só reporte se tiver certeza do status na versão declarada (cite a versão em que a obsolescência ocorreu).
3. Classifique cada ocorrência como **legacy** (suportada, sem remoção anunciada), **deprecated** (aviso emitido, remoção anunciada) ou **removed** (não existe na versão declarada).
4. Conte as ocorrências e os arquivos.
5. Se não encontrar nenhuma, registre explicitamente no relatório: "Nenhuma API deprecated identificada para <versões>".

**Exemplos.**
```python
updated_at = db.Column(db.DateTime, default=datetime.utcnow)   # deprecated no Python 3.12
book = Book.query.get(book_id)                                 # legacy no SQLAlchemy 2.x
```
```javascript
const b = new Buffer(data);            // DEP0005
res.send(404, "not found");            // assinatura deprecated no Express 4
```

**Evidências necessárias.** Linhas das ocorrências; versão declarada que torna a API obsoleta; status (legacy/deprecated/removed); equivalente moderno.

**Severidade.**
| Situação | Severidade |
|---|---|
| API removida na versão instalada (aplicação quebra) | CRITICAL |
| Deprecated com remoção anunciada e uso amplo | MEDIUM |
| Deprecated em poucos pontos, ou legacy sem remoção anunciada | LOW |

**Falsos positivos.**
- API obsoleta apenas em versões **mais novas** do que a declarada, sem plano de upgrade (registre como observação, não como finding).
- Nomes coincidentes de funções próprias do projeto (ex.: método `get` de um repositório próprio).

**Direcionamento de correção.** RP-17 — substituir pelo equivalente moderno, preservando o comportamento (atenção a datetimes naive × aware).

---

## AP-20 — Magic Numbers & Strings

**Descrição.** Literais com significado de domínio espalhados pelo código: limites, taxas, faixas, códigos de status de domínio, listas de valores válidos, regras codificadas em literais (ex.: "cartão começa com 4 = aprovado"). Inclui casos em que constantes já existem, mas não são usadas.

**Princípios violados.** Constantes nomeadas/enums; fonte única da verdade; legibilidade.

**Sinais de detecção.**
- Números em condições/cálculos de negócio (`> 30`, `* 1.5`, `< 6`, `>= 18`).
- Listas literais de valores válidos dentro de funções (`["pending", "done", ...]`).
- Strings de estado repetidas em vários pontos (`"OK"`, `"archived"`).
- Literais que codificam regra (`endsWith("0000")` = cobrança recusada).
- Constantes declaradas e não utilizadas enquanto o literal equivalente aparece.

**Estratégia de investigação.**
1. Liste os literais de domínio e onde aparecem.
2. Verifique se já existem constantes equivalentes no projeto.
3. Agrupe em um finding por projeto (ou por domínio, se forem muitos).

**Exemplos.**
```python
if days_late > 30: fee = days_late * 2.5
if status not in ["draft", "published", "archived"]: ...
```
```javascript
const status = card.endsWith("0000") ? "REFUSED" : "OK";
```

**Evidências necessárias.** Localizações dos literais; significado inferido; constantes existentes não usadas, se houver.

**Severidade.** LOW (exemplo literal do curso). Se a divergência entre literais já causa comportamento inconsistente, reporte a inconsistência como AP-18 (MEDIUM).

**Falsos positivos.**
- `0`, `1`, `-1`, `100` em contextos óbvios (índices, porcentagem, incremento).
- Códigos HTTP (`200`, `404`) usados diretamente — idiomático na maioria dos frameworks.
- Literais em testes e seeds.

**Direcionamento de correção.** RP-18 — constantes/enums de domínio em módulo único, usadas em validação, regras e consultas.

---

## AP-21 — Dead Code & Unused Dependencies

**Descrição.** Código, imports, variáveis, exports, chaves de configuração e dependências declaradas que não são usados. Também consultas cujo resultado nunca é lido.

**Princípios violados.** YAGNI; Clean Code; higiene de dependências.

**Sinais de detecção.**
- Imports sem uso (`import os, re, json` onde só um é usado).
- Variáveis/exports declarados e nunca lidos.
- Chaves de configuração nunca consumidas.
- Dependências no manifesto sem import correspondente.
- Consultas executadas cujo resultado é descartado.

```bash
# Python: ruff/pyflakes se disponíveis (somente leitura): ruff check --select F401,F841 .
# JS: eslint --rule 'no-unused-vars: error' (se configurado)
```
Sem linters disponíveis, faça a verificação manual por busca de cada símbolo.

**Estratégia de investigação.**
1. Para cada import/símbolo, verifique o uso no arquivo e, para exports, no projeto.
2. Para cada dependência do manifesto, busque o import.
3. Diferencie de AP-10 (camada/lógica ignorada com reimplementação em outro lugar).

**Exemplos.**
```python
import os, re, json, time          # só json é usado
```
```javascript
let requestCount = 0;                // exportado e nunca usado
module.exports = { requestCount };
```

**Evidências necessárias.** Linha da declaração; resultado da busca sem usos.

**Severidade.** LOW.

**Falsos positivos.**
- Imports com efeito colateral intencional (registro de modelos, `import models` para o ORM descobrir tabelas).
- Exports consumidos por testes, CLI ou ferramentas externas.
- `__init__.py` que reexporta símbolos de propósito.

**Direcionamento de correção.** RP-20 — remover com segurança após confirmar ausência de uso dinâmico; ajustar o manifesto.

---

## AP-22 — Poor Naming

**Descrição.** Nomes que não revelam intenção: variáveis de uma letra fora de laços curtos, siglas obscuras, nomes que sombreiam built-ins (`id`, `type`, `list`, `input`), nomes enganosos (função "log" que também faz cache), contrato público com campos abreviados.

**Princípios violados.** Clean Code (nomes significativos); convenções da linguagem (PEP 8, guias JS); princípio da menor surpresa.

**Sinais de detecção.**
- Variáveis `u`, `e`, `p`, `x`, `cc`, `tmp`, `data2` em lógica de negócio.
- Parâmetros/variáveis chamados `id`, `type`, `list`, `dict`, `input` (Python); `e` para algo que não é exceção/evento (JS).
- Funções com "and" no nome ou nome que esconde efeito.
- Campos de API abreviados (`nm`, `mail`, `pw`).

**Estratégia de investigação.** Liste os casos mais relevantes (não exaustivo) e agrupe em um finding.

**Exemplos.**
```python
def get(id): ...          # sombreia o built-in id()
```
```javascript
let n = req.body.nm, m = req.body.mail;  // nomes de 1 letra e contrato abreviado
```

**Evidências necessárias.** Localizações representativas.

**Severidade.** LOW (exemplo literal do curso).

**Falsos positivos.** Índices de laço (`i`, `j`), convenções idiomáticas (`req`, `res`, `err`, `db`, `ctx`), lambdas curtas.

**Direcionamento de correção.** RP-20 — renomear internamente. Renomear campos do contrato público **altera o contrato**: só com aprovação, e de preferência com compatibilidade.

---

## AP-23 — Improper Logging (print/console as logger)

**Descrição.** Registro de eventos feito com `print`/`console.log`/`System.out`, sem níveis, timestamps, destino configurável ou estrutura; "notificações" simuladas com `print`.

**Princípios violados.** Uso de logger com níveis e configuração central; observabilidade; minimização de dados em logs.

**Sinais de detecção.**
- `print(`, `console.log(`, `System.out.println(` em handlers, serviços e models.
- Mensagens como "ENVIANDO EMAIL" impressas no lugar de uma integração/serviço.
- Ausência de configuração de logging no projeto.

```bash
rg -n "^\s*print\(|console\.(log|error|warn)\(|System\.out\.print" --glob '!.claude/**'
```

**Estratégia de investigação.** Conte as ocorrências em código de aplicação (excluindo scripts CLI/seed, nos quais o print é aceitável). Verifique se algum log carrega dado sensível (nesse caso, reporte também AP-05).

**Exemplos.**
```python
print("Usuário criado: " + email)
```
```javascript
console.log("salvando reserva " + id);
```

**Evidências necessárias.** Localizações.

**Severidade.** LOW. Se houver dado sensível, a gravidade fica em AP-05.

**Falsos positivos.** Scripts de linha de comando, seeds, mensagens de inicialização do servidor ("Listening on port..."), testes.

**Direcionamento de correção.** RP-05 — logger configurado centralmente, com níveis e sem dados sensíveis; notificações via serviço dedicado.

---

## AP-24 — Convoluted / Non-idiomatic Code

**Descrição.** Construções desnecessariamente verbosas ou não idiomáticas que prejudicam a leitura: `if cond: return True else: return False`, ifs aninhados que poderiam ser guard clauses ou uma expressão, `type(x) == list` em vez de `isinstance`, `const self = this` junto com arrow functions, callbacks aninhados sem necessidade em código síncrono.

**Princípios violados.** Clean Code; Zen of Python ("Flat is better than nested"); idiomas da linguagem.

**Sinais de detecção.**
- Retorno de booleano por `if/else`.
- 3+ níveis de `if` aninhados para uma condição composta.
- `type(x) == ...` (Python), `typeof x == "object"` sem tratar `null` (JS).
- `self = this` em código com arrow functions.

**Estratégia de investigação.** Liste os casos representativos e agrupe em um finding.

**Exemplos.**
```python
def is_active(self):
    if self.status == "active":
        return True
    else:
        return False
if type(items) == list: ...
```
```javascript
const self = this; items.forEach(i => self.process(i));
```

**Evidências necessárias.** Localizações representativas.

**Severidade.** LOW.

**Falsos positivos.** Verbosidade intencional com comentário explicativo; estilo exigido por linter do projeto.

**Direcionamento de correção.** RP-20 — simplificar para expressões diretas, guard clauses, `isinstance`, arrow functions/async-await.
