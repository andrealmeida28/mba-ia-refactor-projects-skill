# Análise de Projeto (Fase 1)

Este documento ensina a **compreender um projeto antes de diagnosticá-lo**. Tudo aqui é somente leitura: nenhuma instalação, execução da aplicação ou escrita de arquivos.

A análise é agnóstica de tecnologia. Os exemplos citam ecossistemas comuns, mas a lógica vale para qualquer stack: **procure evidências no repositório, não presuma**.

---

## 1. Escopo da análise

### 1.1 O que excluir

Antes de contar arquivos e linhas, exclua:

| Tipo | Exemplos |
|---|---|
| Diretório desta Skill e de ferramentas | `.claude/`, `.gemini/`, `.codex/`, `.vscode/`, `.idea/` |
| Dependências instaladas | `node_modules/`, `venv/`, `.venv/`, `env/`, `site-packages/`, `vendor/` |
| Artefatos gerados | `__pycache__/`, `*.pyc`, `dist/`, `build/`, `target/`, `coverage/`, `.next/` |
| Dados e binários | `*.db`, `*.sqlite`, `*.sqlite3`, imagens, PDFs |
| Controle de versão | `.git/` |
| Lockfiles (contam como manifesto, não como fonte) | `package-lock.json`, `yarn.lock`, `poetry.lock`, `Pipfile.lock` |

### 1.2 O que é arquivo-fonte

Arquivos de código da aplicação (`.py`, `.js`, `.ts`, `.mjs`, `.cjs`, `.java`, `.go`, `.rb`, `.php`, `.cs`...), incluindo scripts de seed e migração. Arquivos auxiliares relevantes (`.http`, `.sql`, `README.md`, manifestos) são lidos, mas reportados separadamente.

### 1.3 Contagem

Liste os arquivos-fonte com seus tamanhos em linhas. Exemplo com ferramentas comuns:

```bash
# listar fontes ignorando diretórios irrelevantes (ajuste extensões à stack)
find . \( -name node_modules -o -name .git -o -name .claude -o -name venv -o -name .venv -o -name __pycache__ \) -prune \
  -o -type f \( -name '*.py' -o -name '*.js' -o -name '*.ts' \) -print | xargs wc -l
```

Reporte "N files analyzed | ~L lines of code". O número precisa coincidir com a realidade: o checklist de validação confere isso.

---

## 2. Detecção de linguagem e versão

| Evidência | Indica |
|---|---|
| `requirements.txt`, `pyproject.toml`, `setup.py`, `setup.cfg`, `Pipfile` | Python |
| `package.json` (+ `.js`/`.ts`) | Node.js (JavaScript/TypeScript) |
| `tsconfig.json` | TypeScript |
| `pom.xml`, `build.gradle(.kts)` | Java/Kotlin |
| `go.mod` | Go |
| `Gemfile` | Ruby |
| `composer.json` | PHP |
| `*.csproj`, `*.sln` | C#/.NET |

**Versão da linguagem**, em ordem de confiabilidade:
1. Declarada: `python_requires`/`requires-python` (pyproject), `.python-version`, `runtime.txt`, `engines.node` (package.json), `.nvmrc`, `<java.version>`, diretiva `go`.
2. Imagem base em `Dockerfile` (`FROM python:3.12`, `FROM node:20`).
3. Não declarada: registre **"não fixada"**. Você pode informar a versão instalada no ambiente (`python --version`, `node --version`) identificando-a como "ambiente local", nunca como versão do projeto.

Se houver mais de uma linguagem, identifique a principal pelo volume de código e pelo ponto de entrada.

---

## 3. Detecção de framework

Procure no manifesto **e** confirme no código (import + uso):

| Ecossistema | Manifesto | Sinal no código |
|---|---|---|
| Flask | `flask` | `Flask(__name__)`, `@app.route`, `Blueprint(` |
| Django | `django` | `settings.py`, `urls.py`, `INSTALLED_APPS` |
| FastAPI | `fastapi` | `FastAPI()`, `@app.get`, `APIRouter` |
| Express | `express` | `express()`, `app.get(`, `express.Router()` |
| NestJS | `@nestjs/core` | `@Controller`, `@Module` |
| Fastify / Koa / Hapi | `fastify` / `koa` / `@hapi/hapi` | `fastify()`, `new Koa()` |
| Spring Boot | `spring-boot-starter-web` | `@RestController`, `@SpringBootApplication` |
| Gin / Echo | `gin-gonic/gin` / `labstack/echo` | `gin.Default()`, `echo.New()` |
| Rails / Laravel | `rails` / `laravel/framework` | `config/routes.rb` / `routes/web.php` |

**Versão do framework:** use a versão do manifesto. Quando houver faixa (`^4.18.2`, `>=2.0`), procure a versão resolvida no lockfile e reporte ambas (ex.: "Express ^4.18.2, resolvido 4.22.1").

**Extensões relevantes:** CORS, ORM, validação (marshmallow, pydantic, joi, zod), autenticação (JWT, Flask-Login, passport), variáveis de ambiente (python-dotenv, dotenv).

**Dependências declaradas sem uso:** para cada dependência do manifesto, verifique se existe import correspondente. Dependências sem uso são insumo para AP-21 (e, às vezes, revelam intenção não implementada — ex.: lib de `.env` declarada e nenhum acesso a variáveis de ambiente, insumo para AP-01).

---

## 4. Detecção de banco de dados e estilo de acesso

| Evidência | Banco |
|---|---|
| `sqlite3`, `sqlite:///`, `.db`, `:memory:` | SQLite (arquivo ou memória) |
| `psycopg`, `pg`, `postgresql://` | PostgreSQL |
| `mysql`, `pymysql`, `mysql2`, `mysql://` | MySQL/MariaDB |
| `pymongo`, `mongoose`, `mongodb://` | MongoDB |
| `redis` | Redis (cache/fila) |

**Estilo de acesso** (afeta quais anti-patterns e padrões de refatoração se aplicam):

| Estilo | Sinais | Implicações |
|---|---|---|
| SQL manual | `cursor.execute("...")`, `db.run("...")`, `db.query("...")` | Investigar injeção (AP-02), N+1 manual (AP-14), transações manuais (AP-13), mapeamento linha→objeto duplicado (AP-18) |
| ORM | `db.Model`, `declarative_base`, `Sequelize`, `TypeORM`, `Prisma`, `mongoose.Schema` | Investigar lazy loading/N+1 (AP-14), APIs legadas do ORM (AP-19), serialização de entidades (AP-04) |
| Query builder | `knex`, `sqlalchemy.select` | Investigar montagem de SQL cru com `raw` |

Registre também:
- **Persistência:** arquivo em disco, memória (dados perdidos ao reiniciar) ou servidor externo.
- **Criação de schema:** migrações, `create_all()`, DDL no código, ou DDL executada como efeito colateral de outra função (insumo para AP-12).
- **Seed:** script separado, executado no boot ou embutido na conexão.
- **Tabelas/entidades:** nomes, campos sensíveis (senha, token, cartão) e relacionamentos/FKs declarados.

---

## 5. Ponto de entrada e comando de inicialização

1. Leia o `README` do projeto: o **comando documentado** (`python app.py`, `npm start`, passo de seed antes do boot...) é um **contrato** que a Fase 3 precisa preservar.
2. Confirme no manifesto: `scripts.start`/`main` (package.json), `[project.scripts]` (pyproject), `if __name__ == "__main__":`, `app.listen(`, `app.run(`, `uvicorn.run(`.
3. Registre host, porta e modo (debug ligado/desligado) declarados no código.
4. Registre arquivos auxiliares de execução: `.http`/Postman (exemplos de requisições, úteis para o baseline da Fase 3), `docker-compose.yml`, `.env.example`.

---

## 6. Inventário de rotas/endpoints

Monte uma tabela completa — ela será a base do teste de regressão da Fase 3.

| Framework | Onde procurar |
|---|---|
| Flask | `@app.route`, `@<bp>.route`, `app.add_url_rule(`, `methods=[...]` (padrão: GET) |
| FastAPI | `@app.get/post/...`, `@router.<método>` |
| Express | `app.<método>(`, `router.<método>(`, `app.use('/prefixo', router)` (some o prefixo) |
| Django | `urls.py` (`path(`, `re_path(`) |
| Spring | `@GetMapping`, `@PostMapping`, `@RequestMapping` (some o prefixo da classe) |

Formato:

| Método | Caminho | Handler | Arquivo:linha | Corpo/parâmetros esperados | Observações |
|---|---|---|---|---|---|
| POST | /recurso | `criar_recurso` | `routes.py:42` | `{nome, preco}` | sem autenticação |

Inclua prefixos de Blueprint/Router, parâmetros de caminho e conversores (`<int:id>`, `:id`). Anote rotas administrativas, destrutivas (DELETE, reset) e sem autenticação.

---

## 7. Mapeamento de responsabilidades e arquitetura atual

### 7.1 Responsabilidade real de cada arquivo

Classifique **pelo que o código faz**, não pelo nome do arquivo ou da pasta. Um arquivo chamado `models` pode conter regras de negócio e SQL; uma pasta `services/` pode não ser usada por ninguém.

Responsabilidades a procurar:

| Responsabilidade | Sinais |
|---|---|
| Roteamento/HTTP | decorators/registro de rotas, acesso a `request`/`req`, montagem de resposta, status HTTP |
| Controle de fluxo (controller) | orquestra chamadas, traduz entrada/saída |
| Regra de negócio | cálculos, decisões de domínio, transições de estado, políticas (desconto, aprovação, atraso) |
| Validação | checagens de presença, tipo, formato, faixa |
| Persistência | SQL, chamadas de ORM, conexão, transações |
| Serialização | montagem de dicts/objetos de resposta, `to_dict`, `toJSON` |
| Configuração | segredos, URLs, portas, flags |
| Infraestrutura | logging, e-mail, cache, filas, clientes HTTP externos |
| Inicialização | criação de schema, seed, registro de extensões |

Monte a tabela:

| Arquivo | Linhas | Responsabilidades encontradas | Domínios atendidos | Observações |
|---|---|---|---|---|

Um arquivo com 3+ responsabilidades de natureza diferente, ou que atende vários domínios, é candidato a AP-08/AP-09.

### 7.2 Grafo de dependências

Para cada módulo, liste o que ele importa do próprio projeto. Responda:
- Rotas/controllers acessam a persistência diretamente?
- A persistência importa algo de HTTP (request, response)?
- Existe dependência circular?
- Algum módulo é importado por todos (conexão global, config global)?
- **Algum módulo não é importado por ninguém?** Verifique com busca no projeto inteiro. Módulos, funções ou métodos definidos e nunca referenciados são insumo para AP-10 (camada desconectada) ou AP-21 (código morto).

### 7.3 Fluxos principais

Descreva de 2 a 4 fluxos centrais do domínio, do request ao banco e de volta. Exemplo:

```
request → rota (arquivo) → função X (arquivo) → SQL concatenado → conexão global → resposta dict montado à mão
```

Identifique onde ficam a validação, a regra de negócio, o controle de transação e o tratamento de erro em cada fluxo.

### 7.4 Classificação da maturidade arquitetural

| Classe | Características | Implicação para a Fase 3 |
|---|---|---|
| **Monolito plano** | Poucos arquivos com responsabilidades misturadas; separação nominal ou inexistente | Extrair camadas a partir dos módulos misturados |
| **God Class** | Uma classe/arquivo concentra conexão, schema, rotas e regras | Decompor por responsabilidade e criar composition root |
| **Camadas parciais** | Pastas por camada existem, mas a lógica está nas rotas e há abstrações sem uso | Preservar a estrutura, reconectar abstrações, mover lógica, criar apenas o que falta |
| **Camadas adequadas** | Responsabilidades separadas e dependências na direção correta | Focar nos findings de código; sem reestruturação estética |

### 7.5 Domínio

Infira o domínio a partir de nomes de entidades, tabelas, rotas e dados de seed. Descreva-o em uma linha com as entidades principais (ex.: "API de agendamento — pacientes, médicos, consultas").

---

## 8. Checklist da Fase 1

- [ ] Fontes listados com exclusões corretas, contagem de arquivos e linhas
- [ ] Linguagem e versão (ou "não fixada")
- [ ] Framework e versão (declarada e resolvida)
- [ ] Dependências relevantes e dependências sem uso
- [ ] Banco, estilo de acesso, persistência, criação de schema, seed, tabelas
- [ ] Ponto de entrada e comando de inicialização documentado
- [ ] Inventário completo de endpoints
- [ ] Responsabilidade real por arquivo e grafo de dependências
- [ ] Fluxos principais
- [ ] Maturidade arquitetural e domínio

---

## 9. Formato de saída da Fase 1

Imprima exatamente neste formato (valores em uma linha cada; use "não identificado" quando aplicável, nunca invente):

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Project:       <nome do diretório>
Language:      <linguagem> <versão ou "(versão não fixada)">
Framework:     <framework> <versão declarada> [resolvida <x.y.z>]
Dependencies:  <dependências relevantes>  [sem uso: <lista>]
Database:      <banco> (<arquivo|memória|servidor>) via <ORM|SQL manual|query builder>
DB tables:     <tabela1>, <tabela2>, ...
Domain:        <descrição do domínio — entidades principais>
Entry point:   <arquivo> — start: `<comando documentado>`
Architecture:  <classe de maturidade> — <descrição em uma frase>
Source files:  <N> files analyzed | ~<L> lines of code
Endpoints:     <N> (<lista curta ou "ver tabela abaixo">)
================================
```

Em seguida, inclua as tabelas de endpoints e de responsabilidades por arquivo (de forma resumida) e os fluxos principais. Essas informações alimentam as seções "Caracterização do projeto" e "Visão geral da arquitetura" do relatório da Fase 2.
