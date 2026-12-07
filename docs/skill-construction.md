# Construção da Skill `refactor-arch`

Documento de apoio à etapa **"2. Criação da Skill"** do desafio. Ele registra as decisões de design, a forma de distribuição da Skill e a **matriz de rastreabilidade** entre os 39 problemas da análise manual (`readme_manual.md`) e os mecanismos genéricos da Skill.

> Este arquivo fica **fora** da Skill de propósito. Ele cita nomes de projetos, arquivos e IDs P1-xx, P2-xx e P3-xx, que a Skill não pode conhecer para continuar agnóstica. A Skill nunca o lê.

---

## 1. Fonte oficial e distribuição

| Item | Valor |
|---|---|
| **Fonte oficial (única editável)** | `code-smells-project/.claude/skills/refactor-arch/` |
| Espelhos (cópias idênticas) | `ecommerce-api-legacy/.claude/skills/refactor-arch/`, `task-manager-api/.claude/skills/refactor-arch/` |
| Ferramenta de distribuição | `scripts/sync-skill.sh` |
| Quando sincronizar | No início da Fase 3 do desafio e após cada iteração de ajuste da Skill |

Regras:
1. Toda alteração é feita **somente** na fonte oficial.
2. `scripts/sync-skill.sh` copia a fonte para os espelhos e confere que os três ficaram idênticos (checksums SHA-256 de todos os arquivos).
3. O script **se recusa a sincronizar** se um espelho tiver sido editado diretamente desde a última sincronização (detectado pelo manifesto de checksums em `scripts/.skill-sync/`). Isso evita perder ajustes feitos no lugar errado.
4. `scripts/sync-skill.sh --check` só verifica, sem alterar nada.

---

## 2. Estrutura da Skill

```
refactor-arch/
├── SKILL.md                                  # orquestração: fases, portões, regras, quando ler cada referência
├── references/
│   ├── project-analysis.md                   # Fase 1: heurísticas de stack e mapeamento de arquitetura + formato de saída
│   ├── anti-patterns-catalog.md              # Fase 2: 24 anti-patterns com 11 campos cada
│   ├── severity-classification.md            # Fase 2: escala do curso + método contextual
│   ├── audit-report-template.md              # Fase 2: formato do relatório + portão de autorização
│   ├── mvc-architecture-guidelines.md        # Fase 3: arquitetura-alvo, camadas, SOLID, adaptação por stack e maturidade
│   ├── refactoring-playbook.md               # Fase 3: 20 padrões de transformação com antes/depois + ordem de execução
│   └── validation-protocol.md                # Fase 3: baseline, boot, endpoints, critérios de conclusão, relatório final
└── examples/
    ├── detection-examples.md                 # 17 casos de detecção, incluindo falsos positivos
    └── refactoring-examples.md               # 3 walkthroughs: monolito, God Class, camadas parciais
```

### Cobertura das 5 áreas obrigatórias (README, seção 2)

| Área exigida | Arquivo(s) |
|---|---|
| Análise de projeto | `references/project-analysis.md` |
| Catálogo de anti-patterns | `references/anti-patterns-catalog.md` (+ `severity-classification.md`, `examples/detection-examples.md`) |
| Template de relatório | `references/audit-report-template.md` |
| Guidelines de arquitetura | `references/mvc-architecture-guidelines.md` |
| Playbook de refatoração | `references/refactoring-playbook.md` (+ `validation-protocol.md`, `examples/refactoring-examples.md`) |

---

## 3. Decisões de design

1. **SKILL.md como orquestrador.** O arquivo principal define as fases, os portões, as regras invioláveis e **quando** ler cada referência. Ele não contém o conhecimento de domínio. Assim o contexto fica enxuto (progressive disclosure) e cada referência pode evoluir sozinha.
2. **Fases somente leitura e portão explícito.** As Fases 1 e 2 proíbem qualquer escrita no projeto, com uma única exceção opcional: o relatório no caminho passado como argumento. O portão aceita aprovação total, aprovação parcial (`exceto F-xx`) ou recusa, e trata respostas ambíguas como não autorização.
3. **Mudanças de contrato como categoria explícita.** Correções de segurança que quebram clientes (exigir autenticação, remover endpoint, remover campo) são marcadas no relatório e listadas no portão. Isso torna operacional a regra "preservar contratos salvo autorização".
4. **Severidade contextual.** O catálogo dá a faixa típica e as condições de cada nível. O documento de severidade dá o método (impacto × abrangência × contexto) e as regras de escalonamento, rebaixamento e desempate. Essas regras reproduzem as decisões da análise manual: validação que derruba o processo sobe para HIGH; estado global usado em um único ponto desce para MEDIUM; God Class é CRITICAL só com as três responsabilidades na mesma unidade.
5. **Agrupamento conceitual sem perder distinções.** Os 39 achados viraram 24 anti-patterns. Pares que exigem correções diferentes continuam separados (AP-03 × AP-04, AP-04 × AP-05, AP-06 × AP-07, AP-09 × AP-10, AP-16 × AP-17), e o catálogo documenta por quê.
6. **Detecção por sinais concretos + investigação + falsos positivos.** Cada entrada traz buscas textuais como ponto de partida, mas exige leitura de contexto e evidência antes do veredito. Os falsos positivos evitam apontamentos espúrios, como objetos globais de framework, composition root, MD5 para ETag ou whitelist de colunas.
7. **APIs deprecated dependentes de versão.** AP-19 traz uma tabela por ecossistema (Python, Flask, SQLAlchemy, Node, Express, Java, PHP) com status (legacy, deprecated, removed) e equivalente moderno, e exige confirmação contra a versão declarada no manifesto.
8. **Adaptação por maturidade.** A Fase 1 classifica o projeto (monolito plano, God Class, camadas parciais ou camadas adequadas), e as guidelines, o playbook e os walkthroughs definem estratégias diferentes para cada classe. Em projetos parcialmente organizados, a Skill preserva a estrutura e reconecta as abstrações existentes, em vez de reconstruir.
9. **MVC para APIs REST.** A "View" é interpretada como camada de apresentação HTTP: rotas e serializers de saída. Não se criam templates vazios.
10. **Validação com baseline.** O comportamento original é capturado **antes** da primeira alteração, em um workspace temporário (sem poluir o repositório), e comparado depois. Toda diferença precisa estar ligada a um finding aprovado; as que não estiverem são regressões.
11. **Sem dependências novas por padrão.** O playbook usa recursos já disponíveis (Werkzeug e `itsdangerous` no Flask, `crypto` no Node) para hashing e tokens.

### Como a Skill foi mantida agnóstica

- Nenhum arquivo da Skill cita nomes de projetos, arquivos, classes, tabelas, rotas ou domínios dos projetos de referência. Os exemplos usam domínios fictícios (biblioteca, clínica, eventos) e quatro linguagens (Python, JavaScript, Go, Java/PHP em tabelas).
- Toda informação específica do projeto é **descoberta** na Fase 1 (manifestos, imports, rotas, schema).
- A verificação de agnosticismo é feita por busca automatizada (seção 6).

---

## 4. Matriz de rastreabilidade (39 achados manuais)

Legenda: **AP** = anti-pattern do catálogo · **RP** = padrão do playbook · "Sinal" = regra de detecção genérica que encontra o problema sem conhecer o projeto.

### 4.1 Projeto 1 — code-smells-project (Python/Flask, SQL manual)

| ID manual | Sev. manual | AP | Sinal de detecção genérico | RP | Validação |
|---|---|---|---|---|---|
| P1-01 | CRITICAL | AP-02 | Concatenação de variáveis de entrada em `execute()`; `query +=` com valores | RP-02 | Busca sem concatenação em chamadas de execução; payload de injeção no login falha; endpoints iguais ao baseline |
| P1-02 | CRITICAL | AP-07 (+AP-06) | Rota lê `sql` do corpo e passa para `execute`; `DELETE FROM` em massa em handler; ausência de autenticação | RP-07 | Rota removida → 404 (contrato aprovado); reset via comando de CLI |
| P1-03 | CRITICAL | AP-01 + AP-04 | Literal em `SECRET_KEY`; `debug=True` com `0.0.0.0`; segredo em dict de resposta de health | RP-01, RP-04 | Busca por literais de segredo = 0; `/health` sem configuração; debug desligado por padrão |
| P1-04 | CRITICAL | AP-03 + AP-04 | Senha gravada como recebida e comparada no SQL; campo `senha` em dict de resposta | RP-03, RP-04 | Login do seed funciona; valor armazenado ≠ senha; respostas de usuário sem senha |
| P1-05 | HIGH | AP-09 (fronteira com AP-08) | Cálculos de domínio em funções de dados; controller com notificações e acesso ao banco; módulo de dados para vários domínios | RP-09, RP-10, RP-08 | Controllers sem SQL; regras em services; endpoints iguais ao baseline |
| P1-06 | HIGH | AP-11 + AP-12 | `global` + conexão de módulo; `check_same_thread=False`; schema/seed dentro de `get_db()`; todos importam a conexão concreta | RP-11 | Sem estado global; conexão por requisição; banco pronto no boot como antes |
| P1-07 | MEDIUM | AP-14 | Consulta dentro de laço sobre resultado de outra consulta (dois níveis) | RP-13 | Nenhuma consulta em laço; resposta de listagem idêntica |
| P1-08 | MEDIUM | AP-16 | Validação só de presença; comparação/uso de `quantidade` sem tipo/faixa; referência sem verificação de existência | RP-14 | Quantidade negativa → 400; estoque inalterado; entradas válidas iguais |
| P1-09 | MEDIUM | AP-17 | `except Exception` devolvendo `str(e)` repetido; ausência de `errorhandler` | RP-15 | Erro de cliente → 4xx sem detalhe interno; handler central único |
| P1-10 | MEDIUM | AP-18 | Montagem de dict idêntica em várias funções; funções quase iguais; validação copiada e divergente | RP-16 | Uma implementação por serialização/validação; criar e atualizar com as mesmas regras |
| P1-11 | LOW | AP-20 | Números em condições de negócio; listas de valores válidos inline | RP-18 | Literais apenas no módulo de constantes; respostas iguais |
| P1-12 | LOW | AP-23 (+AP-05 para e-mail) | `print(` em controllers; notificações simuladas por print; e-mail no log | RP-05 | Sem `print` em código de aplicação; logs sem PII |
| P1-13 | LOW | AP-22 + AP-21 | Parâmetro `id` sombreando built-in; imports sem uso; consulta sem leitura | RP-20 | Linter/busca sem não usados; boot ok |

### 4.2 Projeto 2 — ecommerce-api-legacy (Node.js/Express, sqlite3 em memória)

| ID manual | Sev. manual | AP | Sinal de detecção genérico | RP | Validação |
|---|---|---|---|---|---|
| P2-01 | CRITICAL | AP-08 | Classe com conexão + DDL + seed + registro de rotas + regras (as três responsabilidades na mesma unidade) | RP-08 | Classe decomposta/removida; composition root; endpoints iguais |
| P2-02 | CRITICAL | AP-01 | Literais em chaves `*Pass`, `*Key` com prefixo `pk_live_`; ausência de `process.env` | RP-01 | Busca por literais = 0; boot em dev sem variáveis |
| P2-03 | CRITICAL | AP-05 | `console.log` interpolando variável de cartão e chave de configuração | RP-05 | Log sem número do cartão nem chave (apenas últimos 4 dígitos) |
| P2-04 | CRITICAL | AP-03 | Função de "hash" com Base64/substring; default `pwd || "..."`; seed sem hash | RP-03 | Hash com salt (scrypt); senhas iguais → hashes diferentes; checkout preservado |
| P2-05 | HIGH | AP-06 | Rotas `/admin/*` e `DELETE` sem middleware de autenticação; nenhum mecanismo de auth no projeto | RP-06 | Sem token → 401; com token admin → igual ao baseline (se aprovado) ou risco residual |
| P2-06 | HIGH | AP-13 | Várias escritas dependentes em callbacks aninhados sem `BEGIN/COMMIT/ROLLBACK`; erro de escrita ignorado | RP-12 | Transação única no service; sem callbacks de 3+ níveis; sucesso igual ao baseline |
| P2-07 | HIGH | AP-16 (escalonado) + AP-17 | Validação só de presença; método de string sobre campo cru dentro de callback (exceção fora do ciclo do Express) | RP-14, RP-15 | `card` numérico → 400 e o processo continua no ar |
| P2-08 | MEDIUM | AP-14 | Consultas em `forEach` aninhado; contadores manuais de callbacks pendentes | RP-13 | Uma consulta com `LEFT JOIN`; relatório idêntico |
| P2-09 | MEDIUM | AP-17 | Callbacks `(err, …)` sem `if (err)`; sucesso sem checar linhas afetadas; texto × JSON nas respostas | RP-15 | Handler central; formato padronizado; DELETE inexistente → 404 |
| P2-10 | MEDIUM | AP-15 | DDL com `*_id` sem `REFERENCES`; `DELETE` do pai sem tratar filhos | RP-19 | Política aprovada aplicada em transação; sem órfãos |
| P2-11 | MEDIUM | AP-11 (rebaixado: uso único) | Objeto mutável de módulo exportado, preenchido por requisição, sem limite e sem leitor | RP-11 | Cache removido ou injetado com limite |
| P2-12 | LOW | AP-22 | Variáveis de uma letra; campos públicos abreviados | RP-20 | Nomes internos claros; contrato de campos preservado |
| P2-13 | LOW | AP-21 | Variável/export/chaves de config sem uso | RP-20 | Busca sem não usados |
| P2-14 | LOW | AP-20 | Literal que codifica regra (`startsWith` de prefixo); status como strings soltas | RP-18 | Constantes/enums e gateway nomeado; respostas iguais |

### 4.3 Projeto 3 — task-manager-api (Python/Flask, Flask-SQLAlchemy, camadas parciais)

| ID manual | Sev. manual | AP | Sinal de detecção genérico | RP | Validação |
|---|---|---|---|---|---|
| P3-01 | CRITICAL | AP-01 | Literal em `SECRET_KEY` e senha SMTP; `debug=True`; lib de `.env` declarada e nunca importada | RP-01 | Busca por literais = 0; config por ambiente |
| P3-02 | CRITICAL | AP-03 | `hashlib.md5` em `set_password`; comparação `==`; política `len < 4` | RP-03 | Hash adaptativo; login do seed funciona (migração do legado) |
| P3-03 | HIGH | AP-04 | `to_dict` com campo `password`; rota que omite o campo × rotas que o incluem | RP-04 | Respostas de usuário sem hash (contrato aprovado) |
| P3-04 | HIGH | AP-06 | Token montado como string fixa + id; `is_admin()` nunca chamado; `role` aceito do corpo | RP-06 | 401/403 nas rotas protegidas (se aprovado) ou risco residual |
| P3-05 | HIGH | AP-09 + AP-10 | Handlers de 70+ linhas com validação/regra/ORM; `services/` e validadores sem nenhuma referência; métodos de model nunca chamados | RP-09, RP-16 | Controllers finos; abstrações antes órfãs com referências |
| P3-06 | MEDIUM | AP-14 | `Model.query.get(fk)` dentro de laço; `len(rel)` em laço; vários `count()` por valor | RP-13 | Eager loading e `GROUP BY`; respostas idênticas |
| P3-07 | MEDIUM | AP-18 | Mesma regra temporal em várias rotas + método equivalente no model; listas de status e regex repetidas | RP-16 | Implementação única (método do model); respostas iguais |
| P3-08 | MEDIUM | AP-17 + AP-16 | `except:` sem tipo; `int()`/comparação sobre entrada crua; `'x' in data` com `data` possivelmente `None` | RP-15, RP-14 | Entradas inválidas → 400; nenhum `except:` |
| P3-09 | MEDIUM | AP-19 | `Model.query.get(`, `datetime.utcnow` com SQLAlchemy 2.x / Python ≥ 3.12 | RP-17 | Boot com `-W default` sem `LegacyAPIWarning`/`DeprecationWarning` |
| P3-10 | LOW | AP-21 | Imports sem uso; helpers importados e não chamados; dependências no manifesto sem import | RP-20 | Linter/busca sem não usados |
| P3-11 | LOW | AP-20 | Literais de limites e listas apesar de constantes definidas | RP-18 | Constantes centralizadas usadas |
| P3-12 | LOW | AP-24 + AP-23 | Booleano retornado por if/else; `type(x) == list`; `print` como log | RP-20, RP-05 | Expressões diretas, `isinstance`, logger |

### 4.4 Verificação de cobertura

| Verificação | Resultado |
|---|---|
| Os 39 achados manuais têm AP, sinal genérico, RP e forma de validação | ✅ 39/39 |
| Todo AP do catálogo é exercitado por ao menos um achado | ✅ AP-01 a AP-24 (AP-10 por P3-05; AP-15 por P2-10; AP-19 por P3-09; AP-24 por P3-12) |
| Todo RP do playbook é usado por ao menos um achado | ✅ RP-01 a RP-20 (RP-08 por P2-01/P1-05; RP-10 por P1-05; RP-19 por P2-10) |
| Cada projeto tem ≥ 5 achados detectáveis, com ≥ 1 CRITICAL/HIGH | ✅ P1: 13 (6 C/H) · P2: 14 (7 C/H) · P3: 12 (5 C/H) |
| APIs deprecated cobertas | ✅ P3-09 → AP-19/RP-17; ausência em P1/P2 registrada pela seção obrigatória do template |

**Observação sobre a contagem na execução real.** O catálogo separa itens que a análise manual agrupou em um único achado (ex.: P1-04 = AP-03 + AP-04; P1-06 = AP-11 + AP-12, reportados juntos por terem a mesma causa). Por isso a quantidade de findings da Skill pode diferir da contagem manual sem indicar erro. A comparação na Fase 3 do desafio deve ser feita **por problema**, usando esta matriz.

---

## 5. Requisitos do curso × implementação

| Requisito (README) | Onde é atendido |
|---|---|
| Nome `refactor-arch` + `SKILL.md` obrigatório | `SKILL.md` (frontmatter `name: refactor-arch`) |
| Path `.claude/skills/refactor-arch/` | Fonte oficial em `code-smells-project/.claude/skills/refactor-arch/` |
| 3 fases sequenciais | `SKILL.md` §6 |
| Fase 1 imprime resumo | `project-analysis.md` §9 |
| Fase 2 gera relatório e pede confirmação | `SKILL.md` §6–7; `audit-report-template.md` |
| Fase 2 pausa antes de modificar qualquer arquivo | `SKILL.md` §5 regras 1–2 e §7 |
| Fase 3 reestrutura para MVC | `mvc-architecture-guidelines.md`; `refactoring-playbook.md` |
| Fase 3 valida boot + endpoints | `validation-protocol.md` |
| 5 áreas de conhecimento | §2 deste documento |
| ≥ 8 anti-patterns com severidades distribuídas | 24 anti-patterns (7 CRITICAL, 6 HIGH, 6 MEDIUM, 5 LOW na faixa típica) |
| Detecção de APIs deprecated com equivalente moderno | AP-19 (tabela) + RP-17 + seção 6 obrigatória do relatório |
| ≥ 8 padrões com exemplos antes/depois | 20 padrões, todos com antes/depois |
| Findings com arquivo e linha exatos | `audit-report-template.md` regras 1–2 e checklist |
| Ordenação CRITICAL → LOW | `audit-report-template.md` regra 3 |
| Agnóstica de tecnologia | §3 "Como a Skill foi mantida agnóstica" + §6 |
| Arquivos de referência em Markdown | Todos os arquivos `.md` |

---

## 6. Verificações executadas na construção

| Verificação | Como | Resultado esperado |
|---|---|---|
| Agnosticismo | Busca, nos arquivos da Skill, por nomes de projetos, arquivos, classes, tabelas, rotas, campos e IDs `P1-`/`P2-`/`P3-` dos projetos de referência | 0 ocorrências |
| Consistência de IDs | Todo `AP-xx`/`RP-xx` citado existe no catálogo/playbook; os índices batem com as seções | Sem referências quebradas |
| Referências do SKILL.md | Todo arquivo citado no mapa de referências existe | Sem arquivos ausentes |

Os resultados da última execução estão registrados na entrega da etapa.

---

## 7. Limitações conhecidas

1. **Execução dependente do ambiente.** A validação da Fase 3 exige que as dependências declaradas possam ser instaladas (rede, versões de runtime). Sem isso, a Skill declara os itens como NÃO VALIDADO em vez de aprovar.
2. **Projetos sem endpoints HTTP.** A Fase 3 está centrada em APIs web. Para CLIs, workers ou bibliotecas, a validação precisa ser adaptada (testes existentes, execução do comando principal), e a Skill avisa essa limitação.
3. **Detecção estática.** A Fase 2 é somente leitura, então problemas que só aparecem em execução (concorrência, desempenho real) são inferidos pelo código, e não medidos. A Skill não afirma métricas que não mediu.
4. **Tabela de APIs deprecated não exaustiva.** Ela cobre os ecossistemas mais comuns. Fora dela, a Skill só reporta quando tem certeza do status na versão declarada.
5. **Decisões de negócio.** A política de exclusão (AP-15) e a exigência de autenticação (AP-06) envolvem escolhas de produto. A Skill pergunta em vez de decidir.
6. **Tamanho do contexto.** Em codebases grandes, a leitura integral pode não caber. A Skill prioriza os pontos de entrada, as rotas e a camada de dados, e registra na seção de considerações finais o que não foi analisado.
7. **Variação entre execuções.** Por ser executada por um modelo, a quantidade exata de findings e a redação podem variar entre execuções. O template, os sinais e o checklist reduzem essa variação, mas não a eliminam. O README do desafio prevê de 2 a 4 iterações de ajuste.
