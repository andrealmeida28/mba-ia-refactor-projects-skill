================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js, versão não fixada; ambiente local v24.16.0) + Express ^4.18.2 (resolvido 4.22.1) + SQLite em memória (sqlite3 ^5.1.6, resolvido 5.1.7) / SQL manual
Files:   3 analyzed | ~180 lines of code
Date:    2026-12-06
Skill:   refactor-arch

## 1. Caracterização do projeto

| Item | Valor |
|---|---|
| Linguagem | JavaScript (CommonJS) — Node.js sem `engines` declarado (ambiente local: v24.16.0) |
| Framework | Express ^4.18.2 (lockfile: 4.22.1) |
| Dependências relevantes | `express`, `sqlite3` ^5.1.6 (lockfile: 5.1.7). Nenhuma lib de validação, autenticação, logging ou `.env`. Sem dependências declaradas sem uso. `node_modules/` não está instalado. |
| Banco de dados | SQLite `:memory:` (dados perdidos a cada reinício) via SQL manual com placeholders `?`; schema e seed executados no boot por `AppManager.initDb()` |
| Ponto de entrada / comando | `src/app.js` — `npm start` (`node src/app.js`), porta 3000 fixa |
| Domínio | LMS com checkout — usuários, cursos, matrículas, pagamentos e log de auditoria |
| Endpoints | 3 — `POST /api/checkout`, `GET /api/admin/financial-report`, `DELETE /api/users/:id` |
| Tabelas / entidades | `users` (com `pass`), `courses`, `enrollments`, `payments`, `audit_logs` — nenhuma FK declarada |

## 2. Visão geral da arquitetura

Projeto no formato **God Class**: `src/AppManager.js` concentra a conexão com o banco, a criação do schema, o seed, o registro das três rotas, a validação, as regras de negócio (aprovação de pagamento, cálculo de receita) e a montagem das respostas. `src/utils.js` mistura configuração com segredos literais, um cache global mutável e a função de "hash" de senha. `src/app.js` é apenas o ponto de composição. Não existem autenticação, error handler central, injeção de dependência, camada de serviço nem transações; o fluxo assíncrono é escrito em callbacks aninhados de até 6 níveis.

Fluxo típico: `POST /api/checkout → AppManager.setupRoutes (handler inline) → SELECT course → SELECT user → [INSERT user] → regra cartão "4..." → INSERT enrollment → INSERT payment → INSERT audit_log → globalCache → res.json`

## 3. Summary

CRITICAL: 4 | HIGH: 4 | MEDIUM: 4 | LOW: 5 | Total: 17

| ID | Severidade | Anti-pattern | Arquivo principal | Altera contrato |
|---|---|---|---|---|
| F-01 | CRITICAL | Hardcoded Secrets & Insecure Configuration (AP-01) | `src/utils.js` | Não |
| F-02 | CRITICAL | Sensitive Data in Logs (AP-05) | `src/AppManager.js` | Não |
| F-03 | CRITICAL | Insecure Password Storage (AP-03) | `src/utils.js` | Sim |
| F-04 | CRITICAL | God Class (AP-08) | `src/AppManager.js` | Não |
| F-05 | HIGH | Broken Access Control (AP-06) | `src/AppManager.js` | Sim |
| F-06 | HIGH | Missing Transaction Management (AP-13) | `src/AppManager.js` | Não |
| F-07 | HIGH | Insufficient Input Validation — derruba o processo (AP-16) | `src/AppManager.js` | Não |
| F-08 | HIGH | Tight Coupling & Hidden Initialization Side Effects (AP-12) | `src/AppManager.js` | Não |
| F-09 | MEDIUM | Missing Referential Integrity / Unsafe Delete (AP-15) | `src/AppManager.js` | Sim |
| F-10 | MEDIUM | Improper Error Handling (AP-17) | `src/AppManager.js` | Não |
| F-11 | MEDIUM | N+1 Queries (AP-14) | `src/AppManager.js` | Não |
| F-12 | MEDIUM | Global Mutable State (AP-11) | `src/utils.js` | Não |
| F-13 | LOW | Magic Numbers & Strings (AP-20) | `src/AppManager.js` | Não |
| F-14 | LOW | Dead Code (AP-21) | `src/utils.js` | Não |
| F-15 | LOW | Poor Naming (AP-22) | `src/AppManager.js` | Não |
| F-16 | LOW | Improper Logging (AP-23) | `src/AppManager.js` | Não |
| F-17 | LOW | Convoluted / Non-idiomatic Code (AP-24) | `src/AppManager.js` | Não |

## 4. Problemas prioritários

1. **F-02** — número completo do cartão e chave live do gateway vão para o stdout em todo checkout (violação PCI DSS em produção).
2. **F-01** — senha de banco e chave `pk_live_` versionadas no código; precisam sair do repositório e ser rotacionadas.
3. **F-03** — o "hash" de senha é reversível/colidente e há senha padrão silenciosa `123456`.
4. **F-07** — um único `card` numérico derruba o processo inteiro (indisponibilidade com uma requisição).
5. **F-04 / F-06** — a decomposição da God Class é pré-requisito para introduzir a transação do checkout e as demais correções.

## 5. Findings

### [CRITICAL] F-01 — Segredos e configuração fixos no código (AP-01)

- **Categoria:** Segurança
- **Arquivo:** `src/utils.js:1-7` (adicionais: `src/app.js:12`, `src/AppManager.js:7`)
- **Localização:** objeto `config` exportado por `utils.js`
- **Evidência:**

  ```javascript
  1 | const config = {
  2 |     dbUser: "admin_master",
  3 |     dbPass: "senha_super_secreta_prod_123", 
  4 |     paymentGatewayKey: "pk_live_1234567890abcdef",
  5 |     smtpUser: "no-reply@fullcycle.com.br",
  6 |     port: 3000
  7 | };
  ```

- **Descrição técnica:** credencial de banco (`dbPass`, sufixo `_prod_`) e chave de gateway de pagamento com prefixo de chave real (`pk_live_`) estão literais no código-fonte. Não existe nenhuma leitura de `process.env` no projeto; a porta e o caminho do banco (`':memory:'`, `AppManager.js:7`) também são fixos. Não há `.env.example` nem `.gitignore`.
- **Princípio violado:** Twelve-Factor App III (Config); OWASP A05:2021 (Security Misconfiguration).
- **Impacto:** qualquer pessoa com acesso ao repositório obtém a chave live do gateway e a senha de produção; impossível ter configurações diferentes por ambiente sem editar código.
- **Justificativa da severidade:** "credenciais hardcoded" é exemplo literal de CRITICAL na escala do curso; a chave tem formato de credencial live.
- **Direcionamento de melhoria:** módulo `config` lendo `process.env` (via recurso nativo do Node, sem nova dependência), sem defaults para segredos, `.env.example` com placeholders e `.gitignore`; recomendar rotação das chaves expostas (RP-01).
- **Altera contrato:** Não

---

### [CRITICAL] F-02 — Número do cartão e chave do gateway em log (AP-05)

- **Categoria:** Segurança
- **Arquivo:** `src/AppManager.js:45`
- **Localização:** `processPaymentAndEnroll` dentro do handler `POST /api/checkout`
- **Evidência:**

  ```javascript
  33 |             let cc = req.body.card;
  ...
  45 |                         console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
  ```

- **Descrição técnica:** o PAN completo recebido em `req.body.card` e a chave secreta do gateway são escritos no stdout a cada tentativa de checkout, inclusive as recusadas.
- **Princípio violado:** PCI DSS (proibição de registrar PAN sem mascaramento); OWASP A09:2021.
- **Impacto:** qualquer agregador de logs, operador ou backup passa a conter números de cartão e a chave de pagamento — vazamento em massa a cada venda.
- **Justificativa da severidade:** CRITICAL — "cartão ou chave de serviço em log de produção" (catálogo AP-05); expõe dados sensíveis no fluxo principal.
- **Direcionamento de melhoria:** remover a chave do log e mascarar o cartão (`****4444`), usando logger central com níveis (RP-05).
- **Altera contrato:** Não

---

### [CRITICAL] F-03 — Armazenamento inseguro de senha e senha padrão (AP-03)

- **Categoria:** Segurança
- **Arquivo:** `src/utils.js:17-23` (adicionais: `src/AppManager.js:68-69`, `src/AppManager.js:18`)
- **Localização:** `badCrypto()`; criação de usuário no checkout; seed
- **Evidência:**

  ```javascript
  17 | function badCrypto(pwd) {
  18 |     let hash = "";
  19 |     for(let i = 0; i < 10000; i++) {
  20 |         hash += Buffer.from(pwd).toString('base64').substring(0, 2);
  21 |     }
  22 |     return hash.substring(0, 10);
  23 | }
  ```

  ```javascript
  18 |             this.db.run("INSERT INTO users (name, email, pass) VALUES ('Leonan', 'leonan@fullcycle.com.br', '123')");
  ...
  68 |                         let hash = badCrypto(p || "123456");
  69 |                         this.db.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", [u, e, hash], function(err) {
  ```

- **Descrição técnica:** o "hash" é apenas os 2 primeiros caracteres do Base64 da senha repetidos 5 vezes: sem salt, sem custo real (o laço de 10.000 iterações repete a mesma operação) e com colisão massiva — toda senha que começa com o mesmo primeiro caractere (e parte do segundo) gera o mesmo valor. Se `pwd` não vier, a conta é criada silenciosamente com a senha `123456`. O seed grava a senha `'123'` em texto puro.
- **Princípio violado:** OWASP A02:2021 (Cryptographic Failures); OWASP Password Storage Cheat Sheet; secure by default.
- **Impacto:** quem obtiver a tabela `users` recupera/forja senhas trivialmente; contas criadas sem senha ficam acessíveis com `123456`.
- **Justificativa da severidade:** CRITICAL — "hash caseiro/reversível ou texto puro" (catálogo AP-03).
- **Direcionamento de melhoria:** `crypto.scrypt` nativo do Node com salt aleatório e verificação com `timingSafeEqual`; exigir `pwd` para novos usuários com tamanho mínimo; seed com senha hasheada (RP-03).
- **Altera contrato:** Sim — `POST /api/checkout` passa a exigir `pwd` (mínimo de caracteres) quando o e-mail ainda não está cadastrado; antes a conta era criada com `123456`.

---

### [CRITICAL] F-04 — God Class `AppManager` (AP-08)

- **Categoria:** Arquitetura
- **Arquivo:** `src/AppManager.js:4-139`
- **Localização:** classe `AppManager` (`constructor`, `initDb`, `setupRoutes`)
- **Evidência:**

  ```javascript
  4 | class AppManager {
  5 |     constructor() {
  6 | 
  7 |         this.db = new sqlite3.Database(':memory:');
  ...
  10 |     initDb() {
  11 |         this.db.serialize(() => {
  12 |             this.db.run("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)");
  ...
  25 |     setupRoutes(app) {
  ...
  28 |         app.post('/api/checkout', (req, res) => {
  ...
  46 |                         let status = cc.startsWith("4") ? "PAID" : "DENIED";
  ...
  108 |                                     if (payment && payment.status === 'PAID') {
  109 |                                         courseData.revenue += payment.amount;
  ```

- **Descrição técnica:** a mesma classe abre a conexão (7), cria schema e seed (10-23), registra rotas e lê `req`/`res` (25-137), valida entrada (35), aplica regras de negócio (aprovação do pagamento em 46, receita em 108-110) e serializa respostas (60, 112-115), atendendo 4 domínios (usuários, cursos, matrículas/pagamentos, relatórios). O handler de checkout tem 50 linhas e 6 níveis de aninhamento.
- **Princípio violado:** SRP; separação MVC; OCP.
- **Impacto:** qualquer mudança (novo endpoint, troca de banco, nova regra de pagamento) edita a mesma unidade; nada pode ser testado isoladamente.
- **Justificativa da severidade:** CRITICAL — exemplo literal do curso ("God Class contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo"); as três responsabilidades estão presentes.
- **Direcionamento de melhoria:** decompor em config, database (conexão/schema/seed), models (repositórios), services (checkout, relatório, usuários), controllers e routes, com composition root em `app.js` (RP-08).
- **Altera contrato:** Não

---

### [HIGH] F-05 — Rotas administrativas e destrutivas sem autenticação (AP-06)

- **Categoria:** Segurança
- **Arquivo:** `src/AppManager.js:80` (adicionais: `src/AppManager.js:131`)
- **Localização:** `GET /api/admin/financial-report`, `DELETE /api/users/:id`
- **Evidência:**

  ```javascript
  80 |         app.get('/api/admin/financial-report', (req, res) => {
  ...
  131 |         app.delete('/api/users/:id', (req, res) => {
  132 |             let id = req.params.id;
  133 |             this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => {
  ```

- **Descrição técnica:** não existe nenhum middleware ou verificação de identidade no projeto (`src/app.js:6` registra apenas `express.json()`). O relatório financeiro (receita por curso e nome de cada aluno) e a exclusão de qualquer usuário estão abertos a qualquer cliente.
- **Princípio violado:** OWASP A01:2021 (Broken Access Control); deny by default.
- **Impacto:** qualquer pessoa lê dados financeiros e PII de alunos e apaga contas arbitrárias por ID sequencial.
- **Justificativa da severidade:** HIGH — "rotas administrativas/destrutivas sem autenticação" (catálogo AP-06). Não é CRITICAL porque não expõe credenciais nem executa código arbitrário.
- **Direcionamento de melhoria:** middleware de autorização administrativa por token lido do ambiente (`ADMIN_API_TOKEN`), enviado no cabeçalho `Authorization: Bearer <token>` e comparado em tempo constante, aplicado às duas rotas; sem token configurado, as rotas negam acesso (RP-06).
- **Altera contrato:** Sim — as duas rotas passam a exigir `Authorization: Bearer <ADMIN_API_TOKEN>`; sem ele respondem 401.

---

### [HIGH] F-06 — Checkout com várias escritas sem transação (AP-13)

- **Categoria:** Dados
- **Arquivo:** `src/AppManager.js:43-75`
- **Localização:** handler `POST /api/checkout` (`processPaymentAndEnroll`)
- **Evidência:**

  ```javascript
  48 |                         if (status === "DENIED") return res.status(400).send("Pagamento recusado");
  49 | 
  50 |                         this.db.run("INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)", [userId, cid], function(err) {
  51 |                             if (err) return res.status(500).send("Erro Matrícula");
  52 |                             let enrId = this.lastID;
  53 | 
  54 |                             self.db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)", [enrId, course.price, status], function(err) {
  55 |                                 if (err) return res.status(500).send("Erro Pagamento");
  ...
  66 |                     if (!user) {
  67 | 
  68 |                         let hash = badCrypto(p || "123456");
  69 |                         this.db.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", [u, e, hash], function(err) {
  70 |                             if (err) return res.status(500).send("Erro ao criar usuário");
  71 |                             processPaymentAndEnroll(this.lastID);
  ```

- **Descrição técnica:** até quatro escritas dependentes (usuário → matrícula → pagamento → audit log) sem `BEGIN/COMMIT/ROLLBACK`. O usuário é gravado **antes** da decisão de pagamento (48), então um pagamento recusado deixa a conta criada; falha no INSERT de pagamento deixa matrícula sem pagamento.
- **Princípio violado:** atomicidade (ACID); Unit of Work.
- **Impacto:** matrículas gratuitas (sem pagamento) e usuários fantasmas no fluxo principal de receita.
- **Justificativa da severidade:** HIGH — "fluxo principal do negócio (pagamento, matrícula) com escritas dependentes sem transação" (catálogo AP-13 e regra de escalonamento 3.1).
- **Direcionamento de melhoria:** serviço de checkout com async/await, decidir o pagamento antes de qualquer escrita e envolver todas as escritas em transação com rollback (RP-12).
- **Altera contrato:** Não (comportamento correto preservado; em pagamento recusado a conta deixa de ser criada — correção de defeito).

---

### [HIGH] F-07 — Validação só de presença; `card` não-string derruba o processo (AP-16)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:29-46`
- **Localização:** handler `POST /api/checkout`
- **Evidência:**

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

- **Descrição técnica:** só a presença é verificada. Com `"card": 4111222233334444` (número), `cc.startsWith` lança `TypeError` dentro do callback do `sqlite3`, fora do ciclo do Express — exceção não capturada que encerra o processo Node. E-mail sem formato, `c_id` de qualquer tipo e `usr`/`pwd` não-string também são aceitos.
- **Princípio violado:** validação na fronteira (fail fast); robustez.
- **Impacto:** uma única requisição malformada derruba a API para todos os clientes.
- **Justificativa da severidade:** tipicamente MEDIUM, escalado para HIGH pela regra "requisição malformada derruba o processo" (3.1).
- **Direcionamento de melhoria:** validador do payload de checkout (tipos, formato de e-mail, `c_id` inteiro positivo, cartão só dígitos) aplicado antes do serviço, respondendo 400 (RP-14).
- **Altera contrato:** Não (entradas antes aceitas e válidas continuam iguais; inválidas recebem 400 em vez de derrubar o servidor).

---

### [HIGH] F-08 — Banco criado no construtor e schema/seed acoplados (AP-12)

- **Categoria:** Arquitetura
- **Arquivo:** `src/AppManager.js:5-23` (adicionais: `src/app.js:8-10`)
- **Localização:** `AppManager.constructor`, `AppManager.initDb`
- **Evidência:**

  ```javascript
  5 |     constructor() {
  6 | 
  7 |         this.db = new sqlite3.Database(':memory:');
  8 |     }
  ```

  ```javascript
  8 | const manager = new AppManager();
  9 | manager.initDb();
  10 | manager.setupRoutes(app);
  ```

- **Descrição técnica:** a infraestrutura concreta é instanciada dentro da classe, sem ponto de injeção; schema e seed vivem no mesmo objeto que atende as rotas. `initDb()` dispara comandos assíncronos sem aguardar conclusão antes de `app.listen`.
- **Princípio violado:** DIP; injeção de dependência; separação inicialização × acesso a dados.
- **Impacto:** impossível testar com outro banco ou mock; toda a aplicação depende de um objeto concreto criado internamente.
- **Justificativa da severidade:** HIGH — "forte acoplamento sem Injeção de Dependência" (exemplo do curso), abrangendo toda a aplicação.
- **Direcionamento de melhoria:** módulo `database` com fábrica de conexão e funções `initSchema`/`seed` aguardadas no boot; dependências injetadas por construtor a partir de `app.js` (RP-11).
- **Altera contrato:** Não

---

### [MEDIUM] F-09 — Exclusão de usuário deixa órfãos e responde sucesso sem verificar (AP-15)

- **Categoria:** Dados
- **Arquivo:** `src/AppManager.js:131-136` (adicionais: `src/AppManager.js:12-15`)
- **Localização:** `DELETE /api/users/:id`; DDL
- **Evidência:**

  ```javascript
  14 |             this.db.run("CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)");
  15 |             this.db.run("CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)");
  ...
  133 |             this.db.run("DELETE FROM users WHERE id = ?", [id], (err) => {
  134 | 
  135 |                 res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
  ```

- **Descrição técnica:** nenhuma FK declarada; a exclusão física remove o usuário e mantém matrículas/pagamentos apontando para um ID inexistente (a própria mensagem admite). Também não verifica `this.changes`: um ID inexistente responde 200 "Usuário deletado".
- **Princípio violado:** integridade referencial; regras de exclusão explícitas.
- **Impacto:** relatório financeiro passa a listar alunos "Unknown"; cliente recebe sucesso falso.
- **Justificativa da severidade:** MEDIUM — "exclusões que geram órfãos em dados de negócio/financeiros" (catálogo AP-15).
- **Direcionamento de melhoria:** FKs declaradas com `PRAGMA foreign_keys = ON`; como os dados são financeiros, preservar matrículas/pagamentos e **anonimizar** o usuário (remover nome, e-mail e senha) em vez de apagá-lo; 404 quando o usuário não existe (RP-19).
- **Altera contrato:** Sim — ID inexistente passa a responder 404; a mensagem de sucesso muda (deixa de citar "dados sujos"); o aluno excluído aparece como `Unknown` no relatório, como hoje.

---

### [MEDIUM] F-10 — Erros ignorados, sucesso após falha e ausência de handler central (AP-17)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:57-60` (adicionais: `src/AppManager.js:38`, `src/AppManager.js:92-93`, `src/AppManager.js:104-106`, `src/AppManager.js:133-135`)
- **Localização:** checkout, relatório financeiro, exclusão de usuário
- **Evidência:**

  ```javascript
  57 |                                 self.db.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [`Checkout curso ${cid} por ${userId}`], (err) => {
  58 |                                     
  59 |                                     logAndCache(`last_checkout_${userId}`, course.title);
  60 |                                     res.status(200).json({ msg: "Sucesso", enrollment_id: enrId });
  ...
  92 |                     this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
  93 |                         let enrPending = enrollments.length;
  ```

- **Descrição técnica:** `err` é ignorado em 57, 92, 104, 106 e 133; em 92-93 uma falha de banco torna `enrollments` `undefined` e `.length` lança fora do Express (queda do processo). Em 38 erro de banco vira 404 "Curso não encontrado". Não há `app.use((err, req, res, next) => ...)`; respostas alternam texto puro e JSON.
- **Princípio violado:** tratamento centralizado de erros; contrato de API consistente.
- **Impacto:** falhas silenciosas (checkout sem audit log respondido como sucesso), diagnósticos enganosos e risco de queda em erro de banco.
- **Justificativa da severidade:** MEDIUM — "erros ignorados, formato inconsistente" (catálogo AP-17). A queda depende de falha de banco, não de entrada do cliente, por isso não foi escalada.
- **Direcionamento de melhoria:** async/await com propagação de erros, classes de erro de domínio (`NotFound`, `Validation`), middleware de erro central que loga o detalhe e responde 500 genérico; manter os textos e códigos atuais das respostas de erro já existentes (RP-15).
- **Altera contrato:** Não (mensagens e códigos atuais preservados; falhas de banco antes mascaradas passam a responder 500).

---

### [MEDIUM] F-11 — N+1 no relatório financeiro (AP-14)

- **Categoria:** Dados
- **Arquivo:** `src/AppManager.js:83-106`
- **Localização:** `GET /api/admin/financial-report`
- **Evidência:**

  ```javascript
  83 |             this.db.all("SELECT * FROM courses", [], (err, courses) => {
  ...
  89 |                 courses.forEach(c => {
  ...
  92 |                     this.db.all("SELECT * FROM enrollments WHERE course_id = ?", [c.id], (err, enrollments) => {
  ...
  102 |                         enrollments.forEach(enr => {
  103 | 
  104 |                             this.db.get("SELECT name, email FROM users WHERE id = ?", [enr.user_id], (err, user) => {
  105 |                                 
  106 |                                 this.db.get("SELECT amount, status FROM payments WHERE enrollment_id = ?", [enr.id], (err, payment) => {
  ```

- **Descrição técnica:** 1 + C + 2E consultas (C cursos, E matrículas), coordenadas por contadores manuais de callbacks pendentes. A ordem dos alunos e dos cursos no resultado depende da ordem de conclusão dos callbacks.
- **Princípio violado:** N+1 Select; delegar junções ao banco.
- **Impacto:** o custo cresce linearmente com matrículas; com milhares de alunos o relatório se torna lento.
- **Justificativa da severidade:** MEDIUM — exemplo literal do curso (Queries N+1).
- **Direcionamento de melhoria:** uma consulta com `LEFT JOIN` courses → enrollments → users → payments e agregação em memória no serviço, preservando o formato `{course, revenue, students[{student, paid}]}` (RP-13).
- **Altera contrato:** Não

---

### [MEDIUM] F-12 — Cache global mutável sem limite (AP-11)

- **Categoria:** Arquitetura
- **Arquivo:** `src/utils.js:9-15` (adicionais: `src/utils.js:25`, `src/AppManager.js:59`)
- **Localização:** `globalCache`, `logAndCache()`
- **Evidência:**

  ```javascript
  9 | let globalCache = {};
  ...
  12 | function logAndCache(key, data) {
  13 |     console.log(`[LOG] Salvando no cache: ${key}`);
  14 |     globalCache[key] = data;
  15 | }
  ```

- **Descrição técnica:** objeto de módulo exportado e preenchido com uma chave por usuário a cada checkout (`last_checkout_${userId}`), sem expiração nem limite; nenhum código lê o cache.
- **Princípio violado:** evitar estado global mutável; YAGNI.
- **Impacto:** crescimento de memória proporcional ao número de compradores, sem benefício.
- **Justificativa da severidade:** HIGH típico rebaixado para MEDIUM — estado global restrito a um único ponto de escrita (regra 3.2).
- **Direcionamento de melhoria:** remover o cache sem leitor; manter apenas o registro de log do evento via logger (RP-11).
- **Altera contrato:** Não

---

### [LOW] F-13 — Regras e estados codificados em literais (AP-20)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:46` (adicionais: `src/AppManager.js:21`, `src/AppManager.js:37`, `src/AppManager.js:68`, `src/AppManager.js:108`, `src/utils.js:19`)
- **Localização:** checkout, relatório, seed
- **Evidência:**

  ```javascript
  46 |                         let status = cc.startsWith("4") ? "PAID" : "DENIED";
  ...
  108 |                                     if (payment && payment.status === 'PAID') {
  ```

- **Descrição técnica:** a regra de aprovação simulada ("cartão começa com 4"), os status `PAID`/`DENIED` repetidos, `active = 1` e a senha padrão `"123456"` estão espalhados como literais.
- **Princípio violado:** constantes nomeadas; fonte única da verdade.
- **Impacto:** legibilidade e risco de divergência ao alterar a regra.
- **Justificativa da severidade:** LOW — exemplo literal do curso (magic numbers).
- **Direcionamento de melhoria:** módulo de constantes (`PaymentStatus`, prefixo aprovado do gateway simulado) usado pelo serviço e pelo seed (RP-18).
- **Altera contrato:** Não

---

### [LOW] F-14 — Código morto e configuração não consumida (AP-21)

- **Categoria:** Qualidade
- **Arquivo:** `src/utils.js:10` (adicionais: `src/utils.js:2-3`, `src/utils.js:5`, `src/utils.js:25`, `src/AppManager.js:2`)
- **Localização:** `totalRevenue`, chaves `dbUser`, `dbPass`, `smtpUser`
- **Evidência:**

  ```javascript
  10 | let totalRevenue = 0;
  ...
  25 | module.exports = { config, logAndCache, badCrypto, globalCache, totalRevenue };
  ```

  ```javascript
  2 | const { config, logAndCache, badCrypto, totalRevenue } = require('./utils');
  ```

- **Descrição técnica:** `totalRevenue` é importado e nunca usado; `dbUser`, `dbPass` e `smtpUser` não são lidos em lugar algum (o banco é `:memory:` e não há envio de e-mail).
- **Princípio violado:** YAGNI; Clean Code.
- **Impacto:** ruído e falsa impressão de funcionalidades (SMTP, banco autenticado).
- **Justificativa da severidade:** LOW (catálogo AP-21).
- **Direcionamento de melhoria:** remover símbolos e chaves sem uso (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-15 — Nomes que não revelam intenção (AP-22)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:29-33` (adicionais: `src/utils.js:12`, `src/utils.js:17`)
- **Localização:** checkout; `logAndCache`, `badCrypto`
- **Evidência:**

  ```javascript
  29 |             let u = req.body.usr;
  30 |             let e = req.body.eml;
  31 |             let p = req.body.pwd;
  32 |             let cid = req.body.c_id;
  33 |             let cc = req.body.card;
  ```

- **Descrição técnica:** variáveis de uma letra (`e` sombreia a convenção de exceção/evento), nome de função que esconde efeito (`logAndCache`) e nome que descreve defeito (`badCrypto`). O contrato público também usa campos abreviados (`usr`, `eml`, `pwd`, `c_id`).
- **Princípio violado:** Clean Code (nomes significativos).
- **Impacto:** legibilidade.
- **Justificativa da severidade:** LOW — exemplo literal do curso.
- **Direcionamento de melhoria:** renomear internamente (`name`, `email`, `password`, `courseId`, `cardNumber`), mapeando os campos do contrato na fronteira; os nomes do payload **não** mudam (RP-20).
- **Altera contrato:** Não

---

### [LOW] F-16 — `console.log` como logger (AP-23)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:45` (adicionais: `src/utils.js:13`)
- **Localização:** checkout; `logAndCache`
- **Evidência:**

  ```javascript
  13 |     console.log(`[LOG] Salvando no cache: ${key}`);
  ```

- **Descrição técnica:** eventos de aplicação registrados com `console.log`, sem níveis, timestamp ou configuração central (o conteúdo sensível da linha 45 está no F-02). A mensagem de inicialização em `src/app.js:13` é aceitável.
- **Princípio violado:** logger central com níveis; observabilidade.
- **Impacto:** logs sem estrutura nem controle de verbosidade.
- **Justificativa da severidade:** LOW (catálogo AP-23).
- **Direcionamento de melhoria:** pequeno módulo `logger` sobre `console` com níveis e timestamp, sem nova dependência (RP-05).
- **Altera contrato:** Não

---

### [LOW] F-17 — Callbacks aninhados, `self = this` e contadores manuais duplicados (AP-24)

- **Categoria:** Qualidade
- **Arquivo:** `src/AppManager.js:26` (adicionais: `src/AppManager.js:54`, `src/AppManager.js:95-99`, `src/AppManager.js:117-122`)
- **Localização:** `setupRoutes`
- **Evidência:**

  ```javascript
  26 |         const self = this;
  ...
  95 |                         if (enrPending === 0) {
  96 |                             report.push(courseData);
  97 |                             coursesPending--;
  98 |                             if (coursesPending === 0) res.json(report);
  99 |                             return;
  ...
  118 |                                     if (enrPending === 0) {
  119 |                                         report.push(courseData);
  120 |                                         coursesPending--;
  121 |                                         if (coursesPending === 0) res.json(report);
  ```

- **Descrição técnica:** `const self = this` misturado a arrow functions e `function` (por causa de `this.lastID`); lógica de conclusão duplicada em dois pontos; pirâmide de callbacks em vez de async/await.
- **Princípio violado:** Clean Code; idiomas modernos de JavaScript.
- **Impacto:** legibilidade e propensão a erros de concorrência.
- **Justificativa da severidade:** LOW (catálogo AP-24).
- **Direcionamento de melhoria:** wrapper de promessas para o `sqlite3` e async/await (RP-20).
- **Altera contrato:** Não

## 6. APIs deprecated

Nenhuma API deprecated identificada para Node.js (ambiente v24.16.0, versão do projeto não fixada), Express 4.22.1 e sqlite3 5.1.7. Verificados: `new Buffer` (o projeto usa `Buffer.from`), `req.param`, `res.send(status)`/`res.json(status, body)`, `app.del`, `res.sendfile`, `bodyParser` (o projeto usa `express.json()`), `url.parse`, `crypto.createCipher`.

## 7. Considerações finais

Projeto pequeno (3 arquivos, ~180 linhas) com ponto de partida **God Class**: praticamente toda a aplicação está em `AppManager`. Os riscos mais graves são de segurança (cartão e chave em log, segredos versionados, senha fraca/padrão) e de disponibilidade (uma requisição derruba o processo). O acesso a dados já usa placeholders em todas as consultas — **não há SQL Injection** —, o que reduz o esforço da migração para repositórios. A ordem natural é: configuração e logger → camada de banco com promessas e schema/seed → repositórios → serviços (checkout transacional, relatório com JOIN, exclusão com anonimização) → validação → controllers/rotas → middleware de autenticação e de erro. Observação fora dos findings: o checkout matricula um e-mail já existente sem verificar a senha (qualquer pessoa pode comprar em nome de outra conta); como não há login no contrato atual, isso é registrado como decisão de negócio, não corrigido. Limitações: `node_modules` não está instalado, então nada foi executado nesta fase; a análise é estática.

================================
Total: 17 findings
================================
