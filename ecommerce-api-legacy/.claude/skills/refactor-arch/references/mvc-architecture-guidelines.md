# Diretrizes de Arquitetura MVC (Fase 3)

Este documento define a **arquitetura-alvo** da refatoração: as camadas, suas responsabilidades, as regras de dependência e a adaptação a cada stack e a cada nível de maturidade do projeto.

O objetivo não é produzir uma estrutura de pastas bonita, e sim **separar responsabilidades** de modo que cada regra tenha um único lugar, possa ser testada isoladamente e possa mudar sem efeitos colaterais.

---

## 1. MVC aplicado a backends

| Camada MVC | Em uma aplicação web com páginas | Em uma API REST/JSON |
|---|---|---|
| **Model** | Entidades, regras de domínio, acesso a dados | Igual |
| **View** | Templates HTML renderizados | **Camada de apresentação HTTP:** definição das rotas (URL + método → controller) **e** a representação da resposta (serializers/DTOs de saída). Não existe template. |
| **Controller** | Recebe a requisição, aciona o Model, escolhe a View | Igual: traduz HTTP ↔ aplicação e orquestra o fluxo |

**Regra para APIs REST:** não crie uma pasta `views/` com templates vazios só para cumprir o nome. A "View" de uma API é composta por:
- `routes/` (ou `views/routes`): mapeamento de URLs e métodos para controllers — a camada de "Views/Routes" exigida no checklist;
- `serializers/` / `schemas/` / DTOs de saída: o formato do JSON devolvido.

Use o nome que a stack consagra (`routes/` em Express e Flask; `views/` é aceitável em Flask se contiver os blueprints). Seja consistente e documente a escolha no relatório final.

---

## 2. Responsabilidades por camada

### 2.1 Models

- **Faz:** representa entidades e invariantes do domínio (ex.: "uma tarefa está atrasada se..."); define o mapeamento de persistência (ORM) quando houver; expõe métodos de domínio puros.
- **Não faz:** conhecer HTTP (`request`, `response`, status code); enviar e-mails; ler configuração diretamente; formatar respostas para um cliente específico.
- **Em SQL manual:** o model pode ser uma classe/dataclass de domínio, e o SQL fica no repository.

### 2.2 Views / Routes (apresentação)

- **Faz:** declara rotas e métodos HTTP; aplica middlewares por rota (autenticação, validação); delega para o controller.
- **Não faz:** regras de negócio, SQL, montagem de entidades.

### 2.3 Controllers

- **Faz:** extrai dados da requisição (corpo, parâmetros, usuário autenticado); chama o validador; chama o serviço (ou o model, se não houver serviço); escolhe o status HTTP; aplica o serializer de saída.
- **Não faz:** cálculos de domínio, SQL, controle de transação, efeitos colaterais de infraestrutura.
- **Tamanho de referência:** um handler de controller raramente precisa de mais de 10–20 linhas.

### 2.4 Services (camada de aplicação/domínio) — complementar

- **Crie quando:** há regra de negócio além de CRUD trivial; há orquestração de várias entidades ou de infraestrutura (pagamento, notificação); há transação envolvendo várias escritas; a mesma regra é usada por vários controllers.
- **Faz:** regras de negócio, orquestração, fronteira de transação, disparo de notificações via abstração injetada.
- **Não faz:** conhecer HTTP; montar SQL diretamente (usa repositories/models).

### 2.5 Repositories (acesso a dados) — complementar

- **Crie quando:** o projeto usa SQL manual; ou as consultas são complexas/reutilizadas; ou é preciso isolar o ORM para testes.
- **Faz:** consultas parametrizadas, mapeamento linha → objeto, eager loading, agregações.
- **Não faz:** regras de negócio, validação de entrada, HTTP.
- **Com ORM simples:** métodos de classe no próprio model (`Loan.find_late()`) podem bastar. Não crie repository que só repassa chamadas.

### 2.6 DTOs / Serializers / Schemas

- **Entrada:** definem campos aceitos, tipos e regras de formato (usados pelos validators).
- **Saída:** definem **explicitamente** os campos públicos. Campos sensíveis (senha, hash, tokens, segredos) nunca aparecem.
- Use a biblioteca já declarada no projeto, quando houver (marshmallow, pydantic, joi, zod). Sem biblioteca, funções puras (`to_public_dict(user)`).

### 2.7 Validators

- **Faz:** validação de presença, tipo, formato, faixa e referências, na fronteira, antes de qualquer acesso a dados. Retorna erros estruturados (lança exceção de validação).
- Uma única definição por operação, reutilizada (ex.: `criar` e `atualizar` compartilham regras).

### 2.8 Configuration

- **Faz:** lê configuração do ambiente (variáveis de ambiente, `.env` local) em **um único módulo**; define defaults seguros (debug desligado); falha cedo se um segredo obrigatório faltar em produção; expõe configuração por ambiente (dev/test/prod) quando útil.
- **Não faz:** ser importada como dicionário global mutável; conter segredos reais como default.
- Acompanha um `.env.example` com as chaves necessárias e valores fictícios.

### 2.9 Middleware

- **Faz:** preocupações transversais por requisição: autenticação, autorização, CORS, parsing de corpo, logging de requisição, tratamento de erros.
- **Uso inadequado (evitar):** middleware com regra de negócio; middleware registrado na ordem errada (ex.: error handler antes das rotas no Express; ele deve ser o último).

### 2.10 Tratamento centralizado de erros

- **Exceções de domínio** (ex.: `NotFoundError`, `ValidationError`, `ConflictError`, `UnauthorizedError`) lançadas por services/validators.
- **Um handler central** (`@app.errorhandler` / `register_error_handlers(app)` no Flask; `app.use((err, req, res, next) => ...)` registrado por último no Express) mapeia exceções → status HTTP e corpo padronizado.
- Erros inesperados: log com detalhe técnico + resposta genérica 500 (sem `str(e)`).
- Em Node com callbacks/promises: toda falha assíncrona deve chegar ao `next(err)` (async/await + wrapper), nunca escapar do ciclo da requisição.

### 2.11 Composition root / entry point

- Um único lugar cria a aplicação, carrega a configuração, inicializa o banco, instancia repositories/services e os injeta nos controllers, registra rotas, middlewares e error handlers.
- Flask: **app factory** `create_app(config=None)`. Express: função `buildApp({ db, config })` ou um módulo de composição.
- O entry point executável (`app.py`, `server.js`, `src/app.js`) apenas chama a factory e inicia o servidor.

---

## 3. Princípios de design

| Princípio | Significado | Como aparece na refatoração |
|---|---|---|
| **SRP** — Single Responsibility | Cada módulo tem um único motivo para mudar | Rotas, controllers, services, repositories e config separados |
| **OCP** — Open/Closed | Estender sem modificar | Novo meio de pagamento = nova implementação de uma interface `PaymentGateway`, sem editar o controller |
| **LSP** — Liskov Substitution | Implementações substituíveis sem quebrar o consumidor | Um repository em memória para testes respeita o mesmo contrato do repository SQL |
| **ISP** — Interface Segregation | Interfaces pequenas e específicas | Services dependem só dos métodos de que precisam (ex.: `UserReader` × `UserWriter` quando fizer sentido); evite um "DataManager" com tudo |
| **DIP** — Dependency Inversion | Módulos de alto nível dependem de abstrações | Services recebem repositories/gateways por construtor ou parâmetro; ninguém importa a conexão global |
| **Baixo acoplamento** | Mudança em um módulo não se propaga | Dependências explícitas e unidirecionais |
| **Alta coesão** | O que muda junto fica junto | Organização por camada **e** por domínio (`user_service`, `order_service`) |
| **Injeção de dependência** | Dependências passadas de fora | Composition root monta o grafo; testes passam dublês |
| **Separação de responsabilidades** | Cada preocupação em seu lugar | HTTP ≠ regra ≠ persistência ≠ configuração |

### Regra de dependência

```
routes → controllers → services → repositories/models → database
                 ↘ validators/serializers
config ← (lida apenas pelo composition root, que injeta valores nas camadas)
middlewares/error handler ← registrados pelo composition root
```

- Camadas internas **nunca** importam camadas externas (um repository não importa `request`; um service não importa o app Flask/Express).
- Não há dependências circulares.

---

## 4. Estruturas-alvo de referência

São **referências**, não moldes obrigatórios. Adapte nomes às convenções do projeto e da stack e **omita camadas sem responsabilidade real**.

### 4.1 Python / Flask (SQL manual ou ORM)

```
<projeto>/
├── app.py                      # entry point preservado: from src import create_app; app = create_app(); app.run(...)
├── src/                        # (ou o pacote já existente do projeto)
│   ├── __init__.py             # create_app(): composition root
│   ├── config/settings.py      # leitura do ambiente, defaults seguros
│   ├── database/               # conexão por requisição/sessão, schema, seed
│   ├── models/                 # entidades por domínio
│   ├── repositories/           # (SQL manual) consultas parametrizadas por domínio
│   ├── services/               # regras de negócio por domínio
│   ├── controllers/            # handlers finos por domínio
│   ├── routes/                 # blueprints: URL → controller (camada View/Routes)
│   ├── schemas/                # validação de entrada e serialização de saída
│   ├── middlewares/            # auth, error_handler
│   └── utils/                  # helpers genéricos sem regra de domínio
├── .env.example
└── requirements.txt
```

- Conexão SQLite por requisição: `flask.g` + `teardown_appcontext`. Com Flask-SQLAlchemy: `db = SQLAlchemy()` + `db.init_app(app)` na factory.
- Schema/seed: função ou comando dedicado (`init_db()`, `flask --app app seed`), chamado explicitamente pelo composition root ou pelo script documentado — nunca escondido em `get_db()`.
- Imports: garanta que funcionam a partir do diretório e do comando documentado (`python app.py` na raiz).

### 4.2 Node.js / Express

```
<projeto>/
├── package.json                # "start" continua funcionando (mesmo comando)
└── src/
    ├── app.js                  # entry point preservado (ou server.js + app.js, se o script for ajustado)
    ├── config/index.js         # process.env + defaults seguros + validação
    ├── database/               # conexão, helpers promisificados, schema, seed
    ├── models/                 # entidades / mapeamento
    ├── repositories/           # consultas parametrizadas
    ├── services/               # regras, transações, gateways
    ├── controllers/            # handlers finos (async, erros para next)
    ├── routes/                 # express.Router por domínio (camada View/Routes)
    ├── middlewares/            # auth, validate, errorHandler (registrado por último)
    └── utils/
```

- Callbacks do driver → promises (`util.promisify` ou wrappers `run/get/all` que retornam Promise), para permitir async/await e transações legíveis.
- Wrapper `asyncHandler(fn)` ou equivalente para encaminhar rejeições a `next(err)` no Express 4.

### 4.3 Outras stacks

Aplique o mesmo mapeamento de responsabilidades com os nomes idiomáticos: FastAPI (`routers/`, `schemas/` pydantic, `services/`, `repositories/`, `Depends` para DI); Django (apps por domínio, `views.py` como controllers, `serializers.py`, `services.py`); Spring (`@RestController`, `@Service`, `@Repository`, DTOs, `@ControllerAdvice`); NestJS (módulos, controllers, providers).

---

## 5. Adaptação por maturidade (diagnóstico da Fase 1)

| Ponto de partida | Estratégia | Cuidados |
|---|---|---|
| **Monolito plano** | Criar a estrutura em camadas; mover funções para o domínio e a camada corretos; converter os arquivos originais em composition root/entry point | Manter o comando de start; mover em passos pequenos, validando o import a cada passo |
| **God Class** | Decompor a classe por responsabilidade (database, models, repositories, services, controllers, routes); a classe deixa de existir ou vira apenas o composition root | Preservar a ordem de inicialização (schema/seed antes de aceitar requisições) |
| **Camadas parciais** | **Preservar** pastas e nomes existentes; mover a lógica das rotas para services/controllers; **reconectar** métodos de model, validadores e serviços já escritos; criar apenas as camadas que faltam (ex.: controllers, error handler, config) | Não renomear pastas sem necessidade; não duplicar camadas existentes com nomes novos |
| **Camadas adequadas** | Corrigir os findings de código no lugar | Sem reestruturação estética |

---

## 6. Regras para não exagerar

- **Não crie camadas vazias** ou que apenas repassam chamadas sem acrescentar responsabilidade (ex.: service com um método que só chama o repository, quando não há regra). Nesse caso, o controller pode chamar o repository/model diretamente — registre a decisão.
- **Não crie interfaces/abstrações sem segunda implementação ou necessidade de teste** em linguagens dinâmicas; injeção por parâmetro já resolve o DIP.
- **Não troque de framework, ORM ou banco.**
- **Não adicione dependências** sem aprovação (ver regra 10 do `SKILL.md`).
- **Prefira a biblioteca já declarada** no projeto a uma nova (ex.: usar marshmallow se já está no manifesto).

---

## 7. Contratos a preservar

A refatoração muda a **estrutura interna**; o comportamento externo permanece, salvo mudanças de contrato aprovadas:

| Contrato | Exemplos |
|---|---|
| Comando de inicialização | `python app.py`, `npm start`, passo de seed documentado |
| Host/porta padrão | mesma porta, configurável por ambiente |
| Rotas | mesmos caminhos, métodos e parâmetros |
| Requests | mesmos nomes de campos aceitos |
| Responses | mesmos campos (exceto os sensíveis removidos com aprovação), mesma estrutura, mesmos status de sucesso |
| Dados de exemplo | seed com os mesmos registros (senhas passam a ser armazenadas com hash, mas continuam válidas para login) |

Quando um defeito for corrigido (ex.: retornar 400 em vez de 500 para entrada inválida, 404 para recurso inexistente), isso é uma melhoria de comportamento: registre no relatório final como "diferença esperada" ligada ao finding.

---

## 8. Checklist da arquitetura-alvo

- [ ] Configuração extraída para módulo único, sem segredos hardcoded
- [ ] Models abstraem os dados e contêm as regras de domínio próprias da entidade
- [ ] Views/Routes separadas, apenas com mapeamento HTTP
- [ ] Controllers finos concentram o fluxo da requisição
- [ ] Services apenas onde há regra/orquestração real
- [ ] Persistência isolada (repositories ou models), sempre parametrizada
- [ ] Validação e serialização centralizadas
- [ ] Tratamento de erros centralizado
- [ ] Composition root/app factory com injeção de dependências
- [ ] Entry point claro, com o mesmo comando documentado
- [ ] Nenhuma camada vazia ou duplicada
