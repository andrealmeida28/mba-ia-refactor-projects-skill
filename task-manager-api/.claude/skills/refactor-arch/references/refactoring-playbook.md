# Playbook de Refatoração (Fase 3)

Procedimentos concretos de transformação para cada anti-pattern do catálogo. Cada padrão tem: problema que resolve, quando aplicar, pré-condições, estratégia, exemplo antes/depois, cuidados para preservar o comportamento e testes de validação.

Os exemplos usam domínios fictícios (biblioteca, clínica, eventos) e alternam Python e JavaScript. Adapte nomes, bibliotecas e idiomas à stack detectada na Fase 1.

**Prioridades:** segurança → integridade de dados → comportamento funcional → separação arquitetural → legibilidade. Não faça refatorações apenas estéticas.

---

## Índice

| ID | Padrão | Resolve | Altera contrato? |
|---|---|---|---|
| RP-01 | Externalize Configuration & Secrets | AP-01 | Não (exige variáveis de ambiente ou defaults de dev) |
| RP-02 | Parameterize Queries | AP-02 | Não |
| RP-03 | Adopt Adaptive Password Hashing | AP-03 | Não (credenciais existentes continuam válidas) |
| RP-04 | Introduce Response Serializers (DTO) | AP-04 | **Sim** — remove campos sensíveis |
| RP-05 | Sanitize Logs & Adopt Structured Logging | AP-05, AP-23 | Não |
| RP-06 | Enforce Authentication & Authorization | AP-06 | **Sim** — rotas passam a exigir credencial |
| RP-07 | Remove or Restrict Dangerous Endpoints | AP-07 | **Sim** — rota removida ou protegida |
| RP-08 | Decompose God Class into MVC Layers | AP-08 | Não |
| RP-09 | Extract Service Layer (Thin Controllers) | AP-09 | Não |
| RP-10 | Extract Repository / Data Access | AP-09, apoio a AP-02/AP-18 | Não |
| RP-11 | Replace Global State with Dependency Injection | AP-11, AP-12 | Não |
| RP-12 | Introduce Transaction Boundaries (+ async/await) | AP-13 | Não (corrige estados parciais) |
| RP-13 | Eliminate N+1 Queries | AP-14 | Não |
| RP-14 | Centralize Input Validation | AP-16 | Parcial — entradas inválidas passam a receber 400 |
| RP-15 | Centralize Error Handling | AP-17 | Parcial — formato de erro padronizado |
| RP-16 | Consolidate Duplication & Reconnect Abstractions | AP-18, AP-10 | Não |
| RP-17 | Replace Deprecated APIs | AP-19 | Não |
| RP-18 | Replace Magic Values with Constants/Enums | AP-20 | Não |
| RP-19 | Enforce Referential Integrity & Explicit Delete Policy | AP-15 | Possível — depende da política escolhida |
| RP-20 | Safe Cleanup: Dead Code, Naming & Readability | AP-21, AP-22, AP-24 | Não (exceto renomear campos públicos) |

"Parcial" = muda respostas apenas para entradas inválidas ou erros, sem afetar o caminho de sucesso. Registre como **diferença esperada** no relatório final; não exige aprovação específica além da aprovação do finding.

---

## Ordem de execução

Execute em grupos, nesta ordem, validando ao menos o boot/import ao fim de cada grupo:

| Grupo | Padrões | Por quê |
|---|---|---|
| 0. Rede de segurança | Baseline (`validation-protocol.md`) | Sem baseline, não há como provar que nada quebrou |
| 1. Fundação | RP-01, RP-11 (composition root, conexão/sessão injetável, schema/seed separados) | Todas as outras camadas dependem de config e de acesso a dados injetável |
| 2. Estrutura | RP-08 / RP-10 / RP-09 (criar camadas e mover código **sem mudar lógica**) | Mover primeiro, corrigir depois: diffs menores e regressões identificáveis |
| 3. Segurança sem mudança de contrato | RP-02, RP-03, RP-05 | Correções de maior impacto, sem afetar clientes |
| 4. Robustez | RP-15, RP-14, RP-12, RP-19 | Erros e validação centralizados, transações e integridade |
| 5. Performance e APIs | RP-13, RP-17 | Dependem da camada de dados já isolada |
| 6. Qualidade | RP-16, RP-18, RP-20 | Limpeza com a estrutura estável |
| 7. Mudanças de contrato aprovadas | RP-04, RP-06, RP-07 | Por último, para que a comparação com o baseline isole o efeito delas; aplicar apenas se aprovadas |

Dependências frequentes:
- RP-09 (services) depende de RP-10/RP-11 (dados injetáveis).
- RP-12 (transações em Node) depende da promisificação do driver (parte de RP-10).
- RP-14 e RP-15 andam juntos: o validador lança `ValidationError`; o handler central a traduz.
- RP-16 depende de RP-09/RP-10 (há um lugar único para onde consolidar).
- RP-06 depende de RP-01 (segredo de assinatura vindo da configuração).

Projetos com **camadas parciais** normalmente pulam a maior parte do grupo 2: em vez de criar camadas, movem a lógica das rotas para as camadas existentes (RP-09, RP-16).

---

## RP-01 — Externalize Configuration & Secrets

1. **Problema que resolve.** Segredos e configuração de ambiente escritos no código (AP-01).
2. **Quando aplicar.** Qualquer literal de segredo, debug ligado por código, caminho/URL de banco fixo, configuração espalhada.
3. **Pré-condições.** Inventário de todas as chaves de configuração usadas (Fases 1 e 2).
4. **Estratégia.**
   1. Criar um módulo único de configuração que lê variáveis de ambiente.
   2. Defaults seguros para produção (debug desligado). Para segredos em desenvolvimento: gerar valor aleatório por processo ou ler de `.env` local; em produção, falhar se ausente.
   3. Se a biblioteca de `.env` já está declarada no manifesto, usá-la; não adicionar uma nova sem aprovação.
   4. Substituir todos os usos dos literais por leituras do módulo de configuração, injetadas pelo composition root.
   5. Criar `.env.example` com as chaves e valores fictícios; confirmar que `.env` está no `.gitignore`.
   6. Remover configuração de respostas de diagnóstico (ver RP-04).
5. **Antes/depois.**
   ```python
   # ANTES
   app.config["SECRET_KEY"] = "s3cr3t-fixo"
   app.run(host="0.0.0.0", port=8000, debug=True)
   ```
   ```python
   # DEPOIS — <pacote>/config/settings.py
   import os, secrets

   class Settings:
       SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)  # dev: aleatória por processo
       DEBUG = os.environ.get("APP_DEBUG", "0") == "1"
       HOST = os.environ.get("HOST", "0.0.0.0")      # mesmo host do original, agora configurável
       PORT = int(os.environ.get("PORT", "8000"))    # mesma porta do original
       DATABASE_PATH = os.environ.get("DATABASE_PATH", "library.db")

   # entry point
   app = create_app(Settings)
   app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
   ```
   ```javascript
   // ANTES
   const settings = { smtpPassword: "mail-pass-01", stripeKey: "sk_live_xyz", port: 8080 };
   // DEPOIS — src/config/index.js
   const config = Object.freeze({
     port: Number(process.env.PORT || 8080),
     smtpPassword: process.env.SMTP_PASSWORD || "",
     stripeKey: process.env.STRIPE_KEY || "",
     nodeEnv: process.env.NODE_ENV || "development",
   });
   if (config.nodeEnv === "production" && !config.stripeKey) {
     throw new Error("STRIPE_KEY é obrigatória em produção");
   }
   module.exports = config;
   ```
6. **Cuidados.**
   - **Host e porta:** mantenha os valores originais como default (configuráveis). Mudar o host padrão pode quebrar o acesso documentado (contêiner, outra máquina).
   - Segredo aleatório por processo invalida sessões/tokens a cada restart em dev — aceitável; documente.
   - Não grave segredos reais em `.env.example`.
7. **Testes de validação.** App inicia sem variáveis definidas (modo dev); busca por literais de segredo retorna zero; debug desligado por padrão; endpoints do baseline respondem.

---

## RP-02 — Parameterize Queries

1. **Problema que resolve.** Injeção de SQL/comandos (AP-02).
2. **Quando aplicar.** Toda query montada com concatenação/interpolação de valores.
3. **Pré-condições.** Lista completa de ocorrências (finding); placeholder do driver (`?` sqlite3, `%s` psycopg/pymysql, `$1` pg, `:nome` em `text()` do SQLAlchemy).
4. **Estratégia.**
   1. Substituir cada valor concatenado por placeholder e passar os valores em tupla/array.
   2. Filtros opcionais: lista de cláusulas + lista de parâmetros.
   3. `LIKE`: os `%` vão no **parâmetro**, não no SQL.
   4. Identificadores dinâmicos (coluna de ordenação) apenas por whitelist.
   5. Concentrar as queries em repositories (RP-10).
5. **Antes/depois.**
   ```python
   # ANTES
   sql = "SELECT * FROM books WHERE 1=1"
   if title:
       sql += " AND title LIKE '%" + title + "%'"
   if author:
       sql += " AND author = '" + author + "'"
   cursor.execute(sql)
   ```
   ```python
   # DEPOIS
   clauses, params = [], []
   if title:
       clauses.append("title LIKE ?")
       params.append(f"%{title}%")
   if author:
       clauses.append("author = ?")
       params.append(author)
   sql = "SELECT * FROM books" + (" WHERE " + " AND ".join(clauses) if clauses else "")
   cursor.execute(sql, params)
   ```
   ```javascript
   // ANTES
   db.all(`SELECT * FROM appointments WHERE doctor_id = ${req.query.doctor}`, cb);
   // DEPOIS
   const rows = await all(db, "SELECT * FROM appointments WHERE doctor_id = ?", [req.query.doctor]);
   ```
6. **Cuidados.** Preserve a semântica de filtros vazios (sem filtro = tudo). Converta tipos quando a query original dependia de coerção implícita (número concatenado como texto → passe o número). Preserve a ordenação original.
7. **Testes de validação.** Busca por concatenação em chamadas de execução retorna zero; payloads clássicos (`' OR '1'='1`, `x' --`) não alteram o resultado (autenticação falha, busca retorna vazio); endpoints do baseline com as mesmas respostas para entradas normais.

---

## RP-03 — Adopt Adaptive Password Hashing

1. **Problema que resolve.** Senhas em texto puro, hash fraco ou caseiro, senha padrão, política trivial (AP-03).
2. **Quando aplicar.** Sempre que a senha é gravada/verificada sem KDF adaptativo com salt.
3. **Pré-condições.** Pontos de gravação (cadastro, seed, atualização) e de verificação (login) mapeados.
4. **Estratégia.**
   1. Criar `hash_password(plain)` e `verify_password(plain, stored)` em um módulo de segurança.
   2. Usar o que já está disponível, sem nova dependência: Werkzeug (`generate_password_hash`/`check_password_hash`, instalado com Flask), Node `crypto.scrypt` + `timingSafeEqual`, Java `PBKDF2WithHmacSHA256`.
   3. Gravar sempre o hash; verificar sempre com a função de verificação (nunca comparar no SQL).
   4. Seed: gravar o hash das senhas de exemplo (as mesmas senhas continuam válidas para login).
   5. Bancos persistentes com hashes legados: verificação com fallback para o formato legado e **re-hash no login bem-sucedido**.
   6. Remover senha padrão: senha ausente → decisão com o usuário (exigir, o que altera contrato, ou gerar senha aleatória não divulgada). Política mínima mais forte apenas para novos cadastros, se aprovada.
5. **Antes/depois.**
   ```python
   # ANTES
   def set_password(self, raw): self.password = hashlib.sha1(raw.encode()).hexdigest()
   def check_password(self, raw): return self.password == hashlib.sha1(raw.encode()).hexdigest()
   ```
   ```python
   # DEPOIS
   import hashlib, hmac
   from werkzeug.security import generate_password_hash, check_password_hash

   LEGACY_SHA1_LEN = 40

   def set_password(self, raw):
       self.password = generate_password_hash(raw)

   def check_password(self, raw):
       if len(self.password) == LEGACY_SHA1_LEN and "$" not in self.password:   # formato legado
           ok = hmac.compare_digest(self.password, hashlib.sha1(raw.encode()).hexdigest())
           if ok:
               self.set_password(raw)          # re-hash; persistir na mesma transação do login
           return ok
       return check_password_hash(self.password, raw)
   ```
   ```javascript
   // ANTES
   const stored = Buffer.from(req.body.password || "changeme").toString("base64");
   // DEPOIS — src/utils/password.js
   const crypto = require("crypto");
   function hashPassword(plain) {
     const salt = crypto.randomBytes(16).toString("hex");
     const hash = crypto.scryptSync(plain, salt, 64).toString("hex");
     return `scrypt$${salt}$${hash}`;
   }
   function verifyPassword(plain, stored) {
     const [scheme, salt, hash] = String(stored).split("$");
     if (scheme !== "scrypt" || !salt || !hash) return false;
     const candidate = crypto.scryptSync(plain, salt, 64);
     return crypto.timingSafeEqual(candidate, Buffer.from(hash, "hex"));
   }
   module.exports = { hashPassword, verifyPassword };
   ```
6. **Cuidados.** A coluna precisa comportar o novo hash (ajuste o tamanho, ex.: 255). Logins com as credenciais do seed continuam funcionando. Se a coluna não é lida em lugar nenhum (fluxo sem login), ainda assim grave hash — o dado não pode ficar recuperável.
7. **Testes de validação.** Login com credenciais do seed retorna o mesmo resultado do baseline; senha errada falha; o valor armazenado não é igual à senha nem a uma codificação/hash rápido dela; dois usuários com a mesma senha têm hashes diferentes.

---

## RP-04 — Introduce Response Serializers (DTO)

1. **Problema que resolve.** Exposição de senhas, hashes, tokens ou configuração em respostas (AP-04).
2. **Quando aplicar.** Serializadores com campos sensíveis; linha do banco devolvida inteira; endpoints de diagnóstico com configuração.
3. **Pré-condições.** Lista das rotas que usam cada serializador; aprovação da mudança de contrato.
4. **Estratégia.**
   1. Serializer de saída com **lista explícita** de campos públicos (allowlist, nunca denylist).
   2. Usá-lo em todas as rotas da entidade (inclusive as que montam o dict à mão).
   3. Health/diagnóstico: apenas status e verificações não sensíveis.
5. **Antes/depois.**
   ```python
   # ANTES
   def to_dict(self):
       return {"id": self.id, "name": self.name, "email": self.email,
               "password": self.password, "role": self.role}
   ```
   ```python
   # DEPOIS — <pacote>/schemas/member_schema.py
   PUBLIC_MEMBER_FIELDS = ("id", "name", "email", "role")

   def serialize_member(member) -> dict:
       return {field: getattr(member, field) for field in PUBLIC_MEMBER_FIELDS}
   ```
   ```javascript
   // ANTES
   router.get("/status", (req, res) => res.json({ ok: true, dbFile: config.dbFile, secret: config.secret }));
   // DEPOIS
   router.get("/status", (req, res) => res.json({ ok: true }));
   ```
6. **Cuidados.** Preserve todos os campos não sensíveis com os mesmos nomes e formatos (datas no mesmo formato). Se o `to_dict` é usado internamente para outra finalidade, não altere o uso interno; crie o serializer público separado.
7. **Testes de validação.** Respostas do baseline idênticas, exceto pela ausência dos campos sensíveis (diferença esperada declarada); busca por campos sensíveis nos serializers retorna zero.

---

## RP-05 — Sanitize Logs & Adopt Structured Logging

1. **Problema que resolve.** Dados sensíveis em log (AP-05) e `print`/`console.log` como logger (AP-23).
2. **Quando aplicar.** Qualquer log com dado sensível; print/console em código de aplicação.
3. **Pré-condições.** Lista de pontos de log.
4. **Estratégia.**
   1. Configurar logger central (Python `logging`; Node: módulo `logger` com níveis sobre `console`, ou biblioteca já presente).
   2. Substituir `print`/`console.log` por `logger.<nível>`, com mensagens parametrizadas.
   3. Remover dados sensíveis; quando necessário, mascarar (últimos 4 dígitos, ID interno).
   4. "Notificações" simuladas por print: mover para um serviço de notificação injetado, mantendo a saída de log se esse é o único efeito atual.
5. **Antes/depois.**
   ```javascript
   // ANTES
   console.log(`Charging card ${cardNumber} using key ${settings.stripeKey}`);
   // DEPOIS
   logger.info("Charging card", { cardLast4: String(cardNumber).slice(-4), invoiceId });
   ```
   ```python
   # ANTES
   print("Tentativa de login: " + email + " / " + password)
   # DEPOIS
   logger = logging.getLogger(__name__)
   logger.warning("Falha de autenticação para member_id=%s", member.id if member else None)
   ```
6. **Cuidados.** Não remova logs com valor operacional — apenas o conteúdo sensível. Mantenha mensagens de inicialização do servidor. Nível padrão que mantenha a saída útil em desenvolvimento.
7. **Testes de validação.** Busca por `print(`/`console.log(` no código de aplicação retorna apenas usos aceitáveis (CLI/seed/boot); executar o fluxo que antes logava dado sensível não o exibe mais.

---

## RP-06 — Enforce Authentication & Authorization

1. **Problema que resolve.** Rotas sensíveis sem autenticação/autorização, tokens falsos, privilégio definido pelo cliente (AP-06).
2. **Quando aplicar.** **Somente com aprovação explícita** (altera contrato).
3. **Pré-condições.** RP-01 aplicado (segredo de assinatura vindo da configuração); lista das rotas sensíveis; papéis existentes no domínio.
4. **Estratégia.**
   1. Emitir token **assinado** no login, sem nova dependência quando possível: Flask → `itsdangerous.URLSafeTimedSerializer` (dependência do próprio Flask) com `SECRET_KEY`; Node → HMAC-SHA256 com `crypto`.
   2. Preservar o formato da resposta de login (mesmo campo de token, se já existia).
   3. Criar middleware/decorator `require_auth` e verificação de papel.
   4. Aplicar às rotas sensíveis aprovadas; manter públicas as intencionalmente públicas (login, cadastro, health).
   5. Ignorar campos de privilégio enviados por clientes não administradores.
5. **Antes/depois.**
   ```python
   # ANTES
   return jsonify({"member": member.to_dict(), "token": "tok_" + str(member.id)})
   ```
   ```python
   # DEPOIS — <pacote>/middlewares/auth.py
   from functools import wraps
   from flask import current_app, request, g
   from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

   def _serializer():
       return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth")

   def issue_token(member):
       return _serializer().dumps({"uid": member.id, "role": member.role})

   def require_auth(role=None):
       def decorator(fn):
           @wraps(fn)
           def wrapper(*args, **kwargs):
               token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
               try:
                   g.auth = _serializer().loads(token, max_age=current_app.config["TOKEN_MAX_AGE"])
               except (BadSignature, SignatureExpired):
                   raise UnauthorizedError("Token inválido ou ausente")
               if role and g.auth.get("role") != role:
                   raise ForbiddenError("Permissão insuficiente")
               return fn(*args, **kwargs)
           return wrapper
       return decorator
   ```
   ```javascript
   // DEPOIS — src/middlewares/auth.js (Express)
   function requireAuth(role) {
     return (req, res, next) => {
       const token = (req.get("authorization") || "").replace(/^Bearer /, "");
       const payload = verifyToken(token, config.authSecret);   // HMAC-SHA256 + expiração
       if (!payload) return next(new UnauthorizedError("Token inválido ou ausente"));
       if (role && payload.role !== role) return next(new ForbiddenError("Permissão insuficiente"));
       req.auth = payload;
       next();
     };
   }
   router.get("/admin/revenue", requireAuth("admin"), asyncHandler(reportController.revenue));
   ```
6. **Cuidados.** No relatório final, documente como obter um token (credencial do seed) e quais rotas passaram a exigir autenticação. Se a aprovação não incluir este item, registre-o como **risco residual**.
7. **Testes de validação.** Rota protegida sem token → 401; papel insuficiente → 403; token válido → mesma resposta do baseline; login continua devolvendo o campo de token.

---

## RP-07 — Remove or Restrict Dangerous Endpoints

1. **Problema que resolve.** Execução arbitrária de SQL/código, reset/seed via HTTP (AP-07).
2. **Quando aplicar.** **Somente com aprovação explícita** (altera contrato).
3. **Pré-condições.** Confirmar se existe uso legítimo (ex.: reset em desenvolvimento).
4. **Estratégia.**
   1. Execução arbitrária de SQL/código: **remover** a rota.
   2. Operações de manutenção (reset, seed): mover para comando de CLI (`@app.cli.command`, script npm) ou proteger com autenticação de administrador + bloqueio fora de desenvolvimento.
   3. Acesso a dados restante para repositories/services.
5. **Antes/depois.**
   ```python
   # ANTES
   @app.route("/internal/wipe", methods=["POST"])
   def wipe():
       cursor.execute("DELETE FROM loans"); cursor.execute("DELETE FROM books"); ...
   ```
   ```python
   # DEPOIS — comando de CLI, fora da API HTTP
   @app.cli.command("reset-data")
   def reset_data_command():
       """Apaga e recria os dados de exemplo (somente desenvolvimento)."""
       db = get_db()
       schema.reset(db)
       schema.seed(db)
   ```
6. **Cuidados.** Documente a substituição (como executar o reset agora). Se o usuário recusar a remoção, aplique ao menos a restrição por ambiente, se aprovada, e registre o risco.
7. **Testes de validação.** Rota removida → 404 (diferença esperada); comando substituto funciona; nenhum handler executa SQL vindo do corpo da requisição.

---

## RP-08 — Decompose God Class into MVC Layers

1. **Problema que resolve.** Classe/arquivo com roteamento, persistência, schema/seed e regras de negócio (AP-08).
2. **Quando aplicar.** Finding AP-08 confirmado.
3. **Pré-condições.** Baseline capturado; mapa de responsabilidades por método (Fase 1).
4. **Estratégia.**
   1. Criar a estrutura-alvo (`mvc-architecture-guidelines.md`, seção 4).
   2. Extrair, nesta ordem, **sem mudar lógica**: config → conexão + schema + seed (`database/`) → acesso a dados (`repositories/`/`models/`) → regras (`services/`) → handlers (`controllers/`) → mapeamento de rotas (`routes/`).
   3. Criar o composition root que instancia e injeta as dependências.
   4. O entry point original passa a usar o composition root; a God Class é removida quando ficar vazia (remoção listada no plano aprovado).
   5. Só depois aplicar as correções de lógica (transações, validação etc.).
5. **Antes/depois.**
   ```javascript
   // ANTES — src/Core.js
   class Core {
     constructor() { this.db = new sqlite3.Database("./clinic.db"); }
     bootstrap() { /* CREATE TABLE + seed */ }
     routes(app) { app.post("/appointments", (req, res) => { /* 60 linhas: validação, regra, 4 INSERTs */ }); }
   }
   ```
   ```javascript
   // DEPOIS — src/app.js (entry point preservado)
   const express = require("express");
   const config = require("./config");
   const { createDatabase } = require("./database/connection");
   const { buildRoutes } = require("./routes");
   const { errorHandler } = require("./middlewares/errorHandler");

   async function main() {
     const db = await createDatabase(config);        // conexão + schema + seed, antes de aceitar requisições
     const app = express();
     app.use(express.json());
     app.use(buildRoutes({ db, config }));            // routes → controllers → services → repositories
     app.use(errorHandler);                           // sempre por último
     app.listen(config.port, () => console.log(`Server listening on ${config.port}`));
   }
   main();
   ```
   ```javascript
   // src/routes/index.js — composição por domínio
   function buildRoutes({ db, config }) {
     const patients = new PatientRepository(db);
     const appointments = new AppointmentRepository(db);
     const service = new AppointmentService({ db, patients, appointments, billing: new FakeBillingGateway(config) });
     const controller = new AppointmentController(service);
     const router = express.Router();
     router.post("/appointments", asyncHandler(controller.create));
     return router;
   }
   ```
6. **Cuidados.** Preserve a ordem de inicialização (schema e seed concluídos **antes** de `listen`). Banco em memória: conexão única criada no composition root e injetada (recriá-la por requisição perderia os dados). Preserve mensagens e status do caminho de sucesso.
7. **Testes de validação.** Boot com o comando documentado; todos os endpoints do baseline com as mesmas respostas; a classe original não concentra mais responsabilidades (ou foi removida).

---

## RP-09 — Extract Service Layer (Thin Controllers)

1. **Problema que resolve.** Regras de negócio em controllers/rotas ou na camada de dados; efeitos colaterais no lugar errado (AP-09).
2. **Quando aplicar.** Handlers longos com regras; cálculos de domínio em funções de dados.
3. **Pré-condições.** Dados acessíveis por repository/model injetável (RP-10/RP-11).
4. **Estratégia.**
   1. Para cada domínio, um service com métodos nomeados pelo caso de uso (`reserve_tickets`, `monthly_report`).
   2. Mover regras do handler e da camada de dados para o service, mantendo a mesma ordem de verificações e as mesmas mensagens.
   3. O service lança exceções de domínio em vez de devolver tuplas HTTP.
   4. O controller fica com: extrair entrada → validar → chamar o service → serializar → status.
   5. Efeitos colaterais (notificação, cobrança) via dependência injetada.
5. **Antes/depois.**
   ```python
   # ANTES — rota com regra de negócio, persistência e efeito colateral
   @bp.route("/events/<int:event_id>/reservations", methods=["POST"])
   def reserve(event_id):
       data = request.get_json()
       event = Event.query.get(event_id)
       taken = Reservation.query.filter_by(event_id=event_id).count()
       if taken + data["seats"] > event.capacity:
           return jsonify({"error": "Lotado"}), 400
       r = Reservation(event_id=event_id, seats=data["seats"], email=data["email"])
       db.session.add(r); db.session.commit()
       print("EMAIL: reserva confirmada para " + data["email"])
       return jsonify({"id": r.id}), 201
   ```
   ```python
   # DEPOIS — <pacote>/services/reservation_service.py
   class ReservationService:
       def __init__(self, events, reservations, notifier):
           self.events, self.reservations, self.notifier = events, reservations, notifier

       def reserve(self, event_id, seats, email):
           event = self.events.get(event_id)
           if event is None:
               raise NotFoundError("Evento não encontrado")
           if self.reservations.seats_taken(event_id) + seats > event.capacity:
               raise ValidationError("Lotado")                     # mensagem original preservada
           reservation = self.reservations.create(event_id, seats, email)
           self.notifier.reservation_confirmed(reservation)
           return reservation

   # <pacote>/controllers/reservation_controller.py
   def reserve(event_id):
       payload = validate_reservation(request.get_json(silent=True))
       reservation = reservation_service.reserve(event_id, payload["seats"], payload["email"])
       return jsonify({"id": reservation.id}), 201
   ```
6. **Cuidados.** Mesmas mensagens e status do baseline para os mesmos cenários. Não altere a regra ao movê-la (corrija defeitos em passo separado e documentado).
7. **Testes de validação.** Endpoints com respostas idênticas ao baseline; controllers sem SQL/ORM direto e sem cálculos de domínio.

---

## RP-10 — Extract Repository / Data Access

1. **Problema que resolve.** Persistência espalhada em rotas/controllers; SQL misturado com regra; mapeamento linha→objeto duplicado (AP-09; apoio a AP-02 e AP-18).
2. **Quando aplicar.** SQL manual em vários lugares; queries complexas; necessidade de isolar dados para testes.
3. **Pré-condições.** Conexão/sessão injetável (RP-11).
4. **Estratégia.**
   1. Um repository por agregado/tabela principal, recebendo a conexão/sessão no construtor.
   2. Métodos nomeados por intenção (`find_by_email`, `list_with_lines`), sempre parametrizados.
   3. Mapeamento linha → objeto/dict em **uma** função por entidade.
   4. Node com driver de callbacks: métodos `async` sobre helpers promisificados.
   5. ORM: métodos de classe no model ou repository fino — evite repassadores vazios.
5. **Antes/depois.**
   ```javascript
   // ANTES — SQL dentro da rota, com callback
   app.get("/patients/:id", (req, res) => {
     db.get("SELECT * FROM patients WHERE id = " + req.params.id, (err, row) => res.json(row));
   });
   ```
   ```javascript
   // DEPOIS — src/database/query.js
   const run = (db, sql, params = []) => new Promise((resolve, reject) =>
     db.run(sql, params, function (err) { err ? reject(err) : resolve({ lastID: this.lastID, changes: this.changes }); }));
   const get = (db, sql, params = []) => new Promise((resolve, reject) =>
     db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row))));
   const all = (db, sql, params = []) => new Promise((resolve, reject) =>
     db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows))));
   module.exports = { run, get, all };

   // src/repositories/PatientRepository.js
   class PatientRepository {
     constructor(db) { this.db = db; }
     findById(id) { return get(this.db, "SELECT * FROM patients WHERE id = ?", [id]); }
     findByEmail(email) { return get(this.db, "SELECT * FROM patients WHERE email = ?", [email]); }
     async create({ name, email, passwordHash }) {
       const { lastID } = await run(this.db,
         "INSERT INTO patients (name, email, password_hash) VALUES (?, ?, ?)", [name, email, passwordHash]);
       return lastID;
     }
   }
   ```
6. **Cuidados.** Preserve colunas devolvidas (o serializer decide os campos públicos — RP-04). Preserve a ordenação implícita das consultas originais (adicione `ORDER BY id` se a ordem do baseline depender disso).
7. **Testes de validação.** Nenhuma consulta fora de repositories/models; endpoints iguais ao baseline.

---

## RP-11 — Replace Global State with Dependency Injection

1. **Problema que resolve.** Conexões/caches/estado global mutável; dependências criadas internamente; schema/seed escondidos na obtenção da conexão (AP-11, AP-12).
2. **Quando aplicar.** Variáveis globais mutáveis; `global`; módulos que importam a conexão concreta; efeitos colaterais no import.
3. **Pré-condições.** Mapa de consumidores do estado global.
4. **Estratégia.**
   1. Criar app factory/composition root.
   2. SQLite em arquivo (Python/Flask): conexão por requisição via `flask.g` + `teardown_appcontext`; remover `check_same_thread=False`.
   3. ORM: `db.init_app(app)` na factory; sessão por contexto.
   4. Banco em memória: conexão única **criada no composition root e injetada**.
   5. Separar `init_schema()` e `seed()` da obtenção de conexão; chamá-los explicitamente na inicialização, preservando o comportamento de "banco pronto no primeiro boot".
   6. Caches: remover se não têm leitor; senão, serviço injetado com limite/TTL.
   7. Consumidores recebem dependências por construtor/parâmetro.
5. **Antes/depois.**
   ```python
   # ANTES
   _conn = None
   def get_db():
       global _conn
       if _conn is None:
           _conn = sqlite3.connect("library.db", check_same_thread=False)
           create_tables(_conn)
           insert_sample_data(_conn)
       return _conn
   ```
   ```python
   # DEPOIS — <pacote>/database/connection.py
   import sqlite3
   from flask import g, current_app

   def get_db():
       if "db" not in g:
           g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
           g.db.row_factory = sqlite3.Row
       return g.db

   def close_db(_exc=None):
       db = g.pop("db", None)
       if db is not None:
           db.close()

   def init_app(app):
       app.teardown_appcontext(close_db)
       with app.app_context():
           create_tables(get_db())        # idempotente: CREATE TABLE IF NOT EXISTS
           seed_if_empty(get_db())        # mesmo resultado do boot original
   ```
6. **Cuidados.** Preserve o momento em que o banco fica pronto (antes da primeira requisição) e o formato das linhas (`row_factory`). Em Node com banco em memória e transações (RP-12), serialize as transações para que requisições concorrentes não intercalem comandos na mesma conexão.
7. **Testes de validação.** Nenhum estado global mutável restante (ou apenas casos justificados); boot cria o banco como antes; endpoints iguais ao baseline; requisições seguidas não compartilham estado indevido.

---

## RP-12 — Introduce Transaction Boundaries (+ async/await)

1. **Problema que resolve.** Fluxos multi-escrita sem atomicidade; callbacks aninhados (AP-13).
2. **Quando aplicar.** Duas ou mais escritas dependentes em um mesmo caso de uso.
3. **Pré-condições.** Acesso a dados promisificado (Node) ou sessão/conexão injetável (Python); service do caso de uso (RP-09).
4. **Estratégia.**
   1. Fronteira de transação no **service** (um caso de uso = uma transação).
   2. Python sqlite3: `with conn:` (commit no sucesso, rollback na exceção). SQLAlchemy: um único `commit()` no fim e `rollback()` no `except`.
   3. Node sqlite3: helper `withTransaction(db, fn)` com `BEGIN`/`COMMIT`/`ROLLBACK` e fila quando a conexão é compartilhada.
   4. Decidir condições (cobrança aprovada, capacidade disponível) **antes** das escritas, quando isso não muda o resultado observável.
   5. Achatar callbacks com async/await.
5. **Antes/depois.**
   ```javascript
   // ANTES — escritas dependentes em callbacks aninhados, sem transação
   db.run("INSERT INTO appointments ...", [patientId, slot], function (err) {
     db.run("INSERT INTO invoices ...", [this.lastID, fee, status], function (err) {
       if (err) return res.status(500).send("erro fatura");     // consulta já gravada, sem fatura
       db.run("INSERT INTO history ...", [msg], () => res.json({ ok: true }));
     });
   });
   ```
   ```javascript
   // DEPOIS — src/database/transaction.js
   let queue = Promise.resolve();
   function withTransaction(db, work) {
     const exec = async () => {
       await run(db, "BEGIN");
       try { const result = await work(); await run(db, "COMMIT"); return result; }
       catch (err) { await run(db, "ROLLBACK"); throw err; }
     };
     const p = queue.then(exec, exec);      // serializa transações na conexão compartilhada
     queue = p.catch(() => {});
     return p;
   }

   // src/services/AppointmentService.js
   async book({ patientId, slot, cardNumber }) {
     const fee = await this.pricing.feeFor(slot);
     const status = this.billing.charge(cardNumber, fee);          // decisão antes das escritas
     return withTransaction(this.db, async () => {
       const appointmentId = await this.appointments.create(patientId, slot);
       await this.invoices.create(appointmentId, fee, status);
       await this.history.log(`Consulta ${appointmentId} agendada`);
       return { appointmentId, status };
     });
   }
   ```
6. **Cuidados.** Preserve status e mensagens do caminho de sucesso e dos erros já existentes. Se o fluxo original tinha um comportamento observável em caso de recusa (ex.: gravava registros antes de recusar), mantenha a resposta e documente qualquer mudança de efeito colateral como diferença esperada do finding.
7. **Testes de validação.** Caminho de sucesso igual ao baseline; falha simulada na escrita intermediária (teste local ou inspeção) resulta em rollback; nenhum callback com 3+ níveis restante no fluxo.

---

## RP-13 — Eliminate N+1 Queries

1. **Problema que resolve.** Consultas dentro de laços (AP-14).
2. **Quando aplicar.** Laços sobre resultados com consultas internas; contagens repetidas por valor; tabela inteira carregada para contar.
3. **Pré-condições.** Acesso a dados isolado (RP-10).
4. **Estratégia.**
   - SQL manual: uma consulta com `JOIN` e agrupamento em memória, ou consultas em lote com `IN (...)`.
   - ORM: eager loading (`joinedload`/`selectinload`, `include`, `populate`).
   - Agregações: `GROUP BY` + `COUNT`/`SUM` no banco; filtros (ex.: "vencidos") em SQL.
5. **Antes/depois.**
   ```python
   # ANTES
   loans = Loan.query.all()
   for loan in loans:
       book = Book.query.get(loan.book_id)
       member = Member.query.get(loan.member_id)
   ```
   ```python
   # DEPOIS
   from sqlalchemy import func
   from sqlalchemy.orm import joinedload

   loans = Loan.query.options(joinedload(Loan.book), joinedload(Loan.member)).all()
   counts = dict(db.session.query(Loan.status, func.count(Loan.id)).group_by(Loan.status).all())
   ```
   ```javascript
   // ANTES: 1 + D + 2A consultas (médicos → consultas → paciente e fatura de cada consulta)
   // DEPOIS: uma consulta com LEFT JOIN, agrupada em memória
   const rows = await all(db, `
     SELECT d.id AS doctorId, d.name AS doctor, p.name AS patient, i.amount, i.status
     FROM doctors d
     LEFT JOIN appointments a ON a.doctor_id = d.id
     LEFT JOIN patients p ON p.id = a.patient_id
     LEFT JOIN invoices i ON i.appointment_id = a.id
     ORDER BY d.id, a.id`);
   const report = groupByDoctor(rows);    // mesma estrutura de saída do baseline
   ```
6. **Cuidados.** A **estrutura e os valores** da resposta devem ser idênticos (ordem, campos, tratamento de nulos — ex.: registro relacionado inexistente exibido como antes). `LEFT JOIN` preserva registros sem filhos; `INNER JOIN` os descartaria.
7. **Testes de validação.** Resposta idêntica ao baseline; nenhuma consulta dentro de laço (inspeção) e, quando possível, contagem de consultas pelo log do driver/ORM.

---

## RP-14 — Centralize Input Validation

1. **Problema que resolve.** Validação ausente ou só de presença; tipos não verificados; regras divergentes entre criar e atualizar (AP-16).
2. **Quando aplicar.** Endpoints de escrita e parâmetros de busca.
3. **Pré-condições.** Exceção `ValidationError` e handler central (RP-15).
4. **Estratégia.**
   1. Um schema/validator por operação (biblioteca já declarada; senão, funções puras).
   2. Validar presença, tipo, formato, faixa e referência (existência no banco, no service).
   3. Criar e atualizar compartilham as regras (atualização com campos opcionais).
   4. Corpo ausente/não JSON → 400.
   5. Mensagens de erro: manter as existentes para os casos que já eram validados.
5. **Antes/depois.**
   ```python
   # ANTES
   if not data.get("event_id"):
       return jsonify({"error": "event_id obrigatório"}), 400
   # seats negativo ou texto passa adiante
   ```
   ```python
   # DEPOIS — <pacote>/validators/reservation_validator.py
   def validate_reservation(data):
       if not isinstance(data, dict):
           raise ValidationError("Corpo JSON inválido")
       if not data.get("event_id"):
           raise ValidationError("event_id obrigatório")          # mensagem original preservada
       seats = data.get("seats")
       if isinstance(seats, bool) or not isinstance(seats, int) or seats < 1:
           raise ValidationError("seats deve ser um inteiro positivo")
       return data
   ```
   ```javascript
   // DEPOIS — validação antes de qualquer acesso ao banco
   function validateBooking(body) {
     if (!body || typeof body !== "object") throw new ValidationError("Bad Request");
     const missing = ["patientId", "slot", "card"].filter((f) => body[f] === undefined || body[f] === "");
     if (missing.length) throw new ValidationError("Bad Request", { fields: missing });
     if (!["string", "number"].includes(typeof body.card)) throw new ValidationError("Bad Request", { fields: ["card"] });
     return { ...body, card: String(body.card) };   // normaliza o tipo: métodos de string não lançam mais
   }
   ```
6. **Cuidados.** Não rejeite entradas que o baseline aceitava com sucesso e que são válidas no domínio. Para entradas válidas, comportamento idêntico; para inválidas, 400 em vez de 500/corrupção (diferença esperada).
7. **Testes de validação.** Entradas válidas do baseline → mesmas respostas; inválidas (tipo errado, negativo, corpo ausente) → 400 sem stack trace; o processo continua no ar.

---

## RP-15 — Centralize Error Handling

1. **Problema que resolve.** `except` genérico, `str(e)` ao cliente, erros ignorados, formatos inconsistentes, exceções escapando do ciclo da requisição (AP-17).
2. **Quando aplicar.** Sempre que não houver handler central ou houver blocos genéricos repetidos.
3. **Pré-condições.** Nenhuma (pode ser feito cedo).
4. **Estratégia.**
   1. Hierarquia de exceções de domínio: `AppError(status, message)` → `ValidationError(400)`, `UnauthorizedError(401)`, `ForbiddenError(403)`, `NotFoundError(404)`, `ConflictError(409)`.
   2. Handler central: Flask `register_error_handlers(app)`; Express `app.use((err, req, res, next) => ...)` **por último**.
   3. Erros inesperados: log com stack + 500 genérico.
   4. Remover `try/except` repetidos dos controllers; capturar exceções específicas apenas onde há tratamento real.
   5. Node: `asyncHandler` para encaminhar rejeições; verificar `err` em todos os callbacks remanescentes.
   6. Padronizar o corpo de erro **preservando a chave já usada pelo projeto**; se o projeto mistura chaves, escolha a mais usada e registre.
5. **Antes/depois.**
   ```python
   # ANTES — repetido em todos os controllers
   except Exception as e:
       print("ERRO: " + str(e))
       return jsonify({"error": str(e)}), 500
   ```
   ```python
   # DEPOIS — <pacote>/middlewares/error_handler.py
   import logging
   from werkzeug.exceptions import HTTPException

   log = logging.getLogger(__name__)

   def register_error_handlers(app, error_key="error"):
       @app.errorhandler(AppError)
       def handle_app_error(err):
           return {error_key: err.message}, err.status

       @app.errorhandler(HTTPException)
       def handle_http_error(err):
           return {error_key: err.description}, err.code

       @app.errorhandler(Exception)
       def handle_unexpected(err):
           log.exception("Erro não tratado")
           return {error_key: "Erro interno do servidor"}, 500
   ```
   ```javascript
   // DEPOIS — src/middlewares/errorHandler.js
   const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

   function errorHandler(err, req, res, next) {
     if (err instanceof AppError) return res.status(err.status).json({ error: err.message });
     logger.error("Erro não tratado", { message: err.message, stack: err.stack });
     res.status(500).json({ error: "Erro interno do servidor" });
   }
   module.exports = { asyncHandler, errorHandler };
   ```
6. **Cuidados.** Respostas de **sucesso** inalteradas. Erros já tratados mantêm status e mensagem. Se o contrato de erro era texto puro e clientes dependem dele, registre a mudança para JSON como diferença esperada do finding.
7. **Testes de validação.** Entrada que antes gerava 500 com detalhe interno → status correto e mensagem genérica; nenhum `str(e)`/`except:` restante; exceção em fluxo assíncrono não derruba o processo.

---

## RP-16 — Consolidate Duplication & Reconnect Abstractions

1. **Problema que resolve.** Código duplicado (AP-18) e abstrações existentes ignoradas (AP-10).
2. **Quando aplicar.** Serialização, validação, regras ou consultas repetidas; métodos/serviços/constantes definidos e não usados enquanto a lógica é reimplementada.
3. **Pré-condições.** Camadas destino definidas (RP-09/RP-10).
4. **Estratégia.**
   1. Escolher **uma** fonte da verdade para cada regra — de preferência a abstração que já existe (método do model, validador, serviço).
   2. Comparar as cópias e **resolver divergências**: adotar o comportamento correto e documentar a decisão (se afetar respostas, é diferença esperada).
   3. Substituir todas as cópias por chamadas à fonte única.
   4. Integrar serviços órfãos que correspondem a efeitos esperados (ex.: notificação) ou removê-los se não houver uso pretendido (remoção listada no plano).
5. **Antes/depois.**
   ```python
   # ANTES — regra repetida em várias rotas; o método do model nunca é chamado
   if loan.due_at and loan.due_at < now and loan.returned_at is None:
       data["late"] = True
   ```
   ```python
   # DEPOIS — model como fonte única; serializer usa o método
   class Loan(db.Model):
       def is_late(self, now=None):
           now = now or utcnow()
           return bool(self.due_at) and self.due_at < now and self.returned_at is None

   def serialize_loan(loan):
       data = loan.to_dict()
       data["late"] = loan.is_late()
       return data
   ```
6. **Cuidados.** Verifique se todas as cópias produziam o mesmo resultado para os dados do seed; se não, a consolidação muda respostas — registre. Mantenha os nomes dos campos de saída.
7. **Testes de validação.** O trecho duplicado tem uma única implementação; as abstrações antes órfãs agora têm referências; endpoints iguais ao baseline (ou com diferenças documentadas).

---

## RP-17 — Replace Deprecated APIs

1. **Problema que resolve.** Uso de APIs legacy/deprecated/removed (AP-19).
2. **Quando aplicar.** Ocorrências listadas na seção de APIs deprecated do relatório.
3. **Pré-condições.** Versões declaradas confirmadas; equivalente moderno disponível na versão instalada.
4. **Estratégia.**
   1. Substituir cada ocorrência pelo equivalente da tabela do catálogo (AP-19).
   2. Criar helper quando o padrão se repete (ex.: `utcnow()`).
   3. Datetimes: preserve o tipo armazenado. Se as colunas guardam datetimes **naive** em UTC, o helper devolve naive em UTC para não quebrar comparações.
5. **Antes/depois.**
   ```python
   # ANTES
   book = Book.query.get(book_id)
   updated_at = db.Column(db.DateTime, default=datetime.utcnow)
   ```
   ```python
   # DEPOIS — <pacote>/utils/time.py
   from datetime import datetime, timezone

   def utcnow():
       """UTC 'naive', compatível com colunas DateTime sem timezone."""
       return datetime.now(timezone.utc).replace(tzinfo=None)

   book = db.session.get(Book, book_id)
   updated_at = db.Column(db.DateTime, default=utcnow)
   ```
   ```javascript
   // ANTES
   const buf = new Buffer(text); res.send(404, "not found");
   // DEPOIS
   const buf = Buffer.from(text); res.status(404).send("not found");
   ```
6. **Cuidados.** `db.session.get` retorna `None` como `Query.get` — o tratamento de "não encontrado" continua igual. Não migre para datetimes aware sem migrar schema e comparações (decisão separada).
7. **Testes de validação.** Executar com avisos visíveis (`python -W default`, `node --trace-deprecation`) e confirmar ausência dos avisos antes emitidos; busca pelas APIs antigas retorna zero; endpoints iguais ao baseline.

---

## RP-18 — Replace Magic Values with Constants/Enums

1. **Problema que resolve.** Literais de domínio espalhados (AP-20).
2. **Quando aplicar.** Limites, taxas, listas de valores válidos, estados, regras codificadas em literais.
3. **Pré-condições.** Lista de literais e seus significados.
4. **Estratégia.**
   1. Módulo de constantes/enums de domínio (ou reutilizar o existente).
   2. Substituir os literais em validações, regras e consultas.
   3. Regras codificadas em literais (ex.: aprovação simulada de cobrança) vão para um componente nomeado.
5. **Antes/depois.**
   ```python
   # ANTES
   if weight > 30: fee = 50
   elif weight > 10: fee = 20
   else: fee = 8
   ```
   ```python
   # DEPOIS — <pacote>/models/constants.py
   SHIPPING_FEE_TIERS = ((30, 50), (10, 20))   # (peso mínimo exclusivo em kg, taxa)
   DEFAULT_SHIPPING_FEE = 8

   def shipping_fee(weight):
       for threshold, fee in SHIPPING_FEE_TIERS:
           if weight > threshold:
               return fee
       return DEFAULT_SHIPPING_FEE
   ```
   ```javascript
   // ANTES
   const status = card.endsWith("0000") ? "REFUSED" : "OK";
   // DEPOIS
   const ChargeStatus = Object.freeze({ OK: "OK", REFUSED: "REFUSED" });
   const TEST_REFUSAL_SUFFIX = "0000";
   class FakeBillingGateway {
     charge(card) { return String(card).endsWith(TEST_REFUSAL_SUFFIX) ? ChargeStatus.REFUSED : ChargeStatus.OK; }
   }
   ```
6. **Cuidados.** Valores e operadores (`>` × `>=`) idênticos aos originais. Strings persistidas no banco não mudam de valor.
7. **Testes de validação.** Respostas iguais ao baseline; literais de domínio aparecem apenas no módulo de constantes.

---

## RP-19 — Enforce Referential Integrity & Explicit Delete Policy

1. **Problema que resolve.** Órfãos após exclusão; schema sem FKs; exclusão que responde sucesso sem afetar nada (AP-15).
2. **Quando aplicar.** Finding AP-15 aprovado.
3. **Pré-condições.** Política de exclusão definida. **A escolha é decisão de negócio:** se o relatório aprovado não a define, pergunte ao usuário antes de aplicar (cascade, bloquear com 409, soft delete/anonimização).
4. **Estratégia.**
   1. Declarar FKs no schema (SQLite: `PRAGMA foreign_keys = ON` em cada conexão).
   2. Exclusão em service transacional conforme a política.
   3. Verificar linhas afetadas: nada excluído → 404.
   4. Relatórios tratam registros relacionados de forma consistente com a política.
5. **Antes/depois.**
   ```javascript
   // ANTES
   app.delete("/members/:id", (req, res) => {
     db.run("DELETE FROM members WHERE id = ?", [req.params.id], () => res.send("removido"));
   });
   ```
   ```javascript
   // DEPOIS — política aprovada: remover dependentes na mesma transação
   async removeMember(memberId) {
     return withTransaction(this.db, async () => {
       const member = await this.members.findById(memberId);
       if (!member) throw new NotFoundError("Membro não encontrado");
       await this.loans.deleteByMember(memberId);
       await this.members.delete(memberId);
     });
   }
   ```
6. **Cuidados.** Mantenha a resposta de sucesso original (mesmo status e corpo), salvo aprovação. 404 para inexistente é diferença esperada. Dados financeiros: prefira preservar/anonimizar a apagar, se essa política for aprovada.
7. **Testes de validação.** Exclusão de registro existente → mesma resposta do baseline, sem órfãos; inexistente → 404; FKs ativas (inserção com referência inválida falha).

---

## RP-20 — Safe Cleanup: Dead Code, Naming & Readability

1. **Problema que resolve.** Imports/variáveis/dependências sem uso (AP-21), nomes ruins (AP-22), código verboso/não idiomático (AP-24).
2. **Quando aplicar.** Por último, com a estrutura estável.
3. **Pré-condições.** Busca confirmando ausência de uso (inclusive dinâmico, testes, CLI).
4. **Estratégia.**
   1. Remover imports, variáveis, exports e consultas sem uso.
   2. Remover do manifesto dependências sem uso **apenas se o finding as listou e foi aprovado**. Se a dependência passou a ser usada por outra correção (ex.: biblioteca de validação), mantenha.
   3. Renomear identificadores internos para nomes descritivos; não sombrear built-ins.
   4. Simplificar booleanos, achatar ifs com guard clauses, usar `isinstance`, arrow functions sem `self = this`.
   5. **Nunca** renomear campos do contrato público sem aprovação.
5. **Antes/depois.**
   ```python
   # ANTES
   import os, re, json, time            # só json é usado
   def is_active(self):
       if self.status == "active":
           return True
       else:
           return False
   if type(items) == list: ...
   ```
   ```python
   # DEPOIS
   import json
   def is_active(self):
       return self.status == MemberStatus.ACTIVE
   if isinstance(items, list): ...
   ```
   ```javascript
   // ANTES
   let n = req.body.nm, m = req.body.mail;
   // DEPOIS — contrato (nm, mail) preservado; nomes internos claros
   const { nm: name, mail: email } = req.body;
   ```
6. **Cuidados.** Imports com efeito colateral (registro de modelos) não são "sem uso". Rode o import/boot após remover.
7. **Testes de validação.** Linter (se disponível) sem avisos de não uso; boot e endpoints iguais ao baseline.
