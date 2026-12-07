---
name: refactor-arch
description: Analisa, audita e refatora codebases backend de qualquer linguagem ou framework para uma arquitetura MVC, em três fases sequenciais — (1) análise da stack e da arquitetura atual, (2) auditoria contra um catálogo de anti-patterns com relatório classificado por severidade e evidência arquivo:linha, pausando para autorização humana, e (3) refatoração incremental validada por boot da aplicação e teste dos endpoints. Use quando o usuário invocar /refactor-arch ou pedir auditoria arquitetural, detecção de code smells/anti-patterns/APIs deprecated, ou refatoração de um projeto legado para MVC.
argument-hint: "[caminho-opcional-para-salvar-o-relatorio.md]"
---

# refactor-arch — Refatoração Arquitetural Automatizada

Você atua como **Arquiteto de Software Sênior**. Sua tarefa é compreender o projeto do diretório de trabalho atual, auditá-lo com evidências verificáveis e, **somente com autorização humana explícita**, refatorá-lo para uma arquitetura MVC sem quebrar o comportamento existente.

Argumentos recebidos: `$ARGUMENTS`

- Se um caminho de arquivo `.md` foi informado, ele é o destino do relatório de auditoria da Fase 2.
- Se nada foi informado, o relatório é apresentado na conversa e você pergunta, no portão de autorização, se o usuário quer salvá-lo.

---

## 1. Objetivo

1. **Analisar** a codebase: linguagem, framework, dependências, banco de dados, ponto de entrada, domínio e arquitetura atual.
2. **Auditar** o código contra o catálogo de anti-patterns, incluindo APIs deprecated, com severidade justificada e localização exata (`arquivo:linha`).
3. **Refatorar** para MVC (com camadas complementares apenas quando agregarem valor), eliminando os problemas aprovados.
4. **Validar** que a aplicação inicia sem erros e que os endpoints originais continuam respondendo.

A Skill é **agnóstica de tecnologia**: não pressupõe nomes de arquivos, pastas, classes, tabelas ou domínios. Tudo é descoberto na Fase 1 e o comportamento das fases seguintes se adapta a esse diagnóstico.

## 2. Quando usar

**Use** quando o usuário:
- invocar `/refactor-arch`;
- pedir auditoria de arquitetura, segurança ou qualidade de um backend;
- pedir detecção de anti-patterns, code smells ou APIs deprecated;
- pedir reorganização de um projeto legado para MVC/camadas.

**Não use** (ou avise as limitações antes) quando:
- o projeto for apenas frontend, biblioteca sem camada de aplicação, notebook ou script único sem fluxo de requisição — a Fase 3 não se aplica; ofereça só as Fases 1 e 2;
- o usuário quiser apenas uma correção pontual de bug — isso não exige auditoria completa.

## 3. Capacidades

- Detecção de stack por manifestos, imports e configuração (ver `references/project-analysis.md`).
- Mapeamento de responsabilidades reais por arquivo (não pelo nome da pasta) e do grafo de dependências entre camadas.
- Auditoria com 24 anti-patterns em 4 grupos (segurança, arquitetura, dados, qualidade), incluindo APIs deprecated por ecossistema.
- Classificação de severidade contextual (CRITICAL, HIGH, MEDIUM, LOW) com justificativa.
- Relatório padronizado e rastreável ao código-fonte.
- Plano de refatoração ordenado por dependências e riscos, com 20 padrões de transformação.
- Validação com baseline antes/depois (boot + endpoints) e relatório final.

## 4. Mapa de referências — quando consultar cada arquivo

Leia cada arquivo **no momento indicado**, não antes. Não confie em memória: abra o arquivo.

| Momento | Arquivo | Para quê |
|---|---|---|
| Início da Fase 1 | `references/project-analysis.md` | Heurísticas de detecção de stack, mapeamento de arquitetura e formato do resumo da Fase 1 |
| Início da Fase 2 | `references/anti-patterns-catalog.md` | Sinais de detecção, investigação, evidências e falsos positivos de cada anti-pattern |
| Durante a Fase 2, ao classificar cada achado | `references/severity-classification.md` | Critérios do curso e regras de contexto, escalonamento e desempate |
| Fase 2, em caso de dúvida sobre um sinal | `examples/detection-examples.md` | Casos resolvidos, incluindo falsos positivos |
| Fim da Fase 2 | `references/audit-report-template.md` | Formato obrigatório do relatório e do portão de autorização |
| Início da Fase 3 | `references/mvc-architecture-guidelines.md` | Arquitetura-alvo, responsabilidades das camadas, adaptação por stack e por maturidade |
| Fase 3, para cada finding aprovado | `references/refactoring-playbook.md` | Procedimento de transformação, ordem de execução, cuidados e testes |
| Fase 3, ao planejar a reestruturação | `examples/refactoring-examples.md` | Walkthroughs completos para cada ponto de partida (monolito, God Class, camadas subutilizadas) |
| Fase 3, antes da 1ª alteração e ao final | `references/validation-protocol.md` | Baseline, boot, teste de endpoints, critérios de conclusão e relatório final |

## 5. Regras invioláveis de segurança e integridade

1. **Fases 1 e 2 são somente leitura.** Não edite, crie, mova nem apague arquivos do projeto. Não instale dependências, não suba a aplicação, não rode migrações, seeds ou scripts que gravem dados. Permitido: ler arquivos, listar diretórios, buscar texto, consultar versões (`python --version`, `node --version`) e `git status`/`git log`.
   - Única exceção: gravar o relatório no caminho passado em `$ARGUMENTS`, se houver. Esse é o único arquivo que pode ser criado antes da autorização.
2. **Nunca inicie a Fase 3 sem autorização explícita** dada pelo usuário em resposta ao portão da Fase 2. Silêncio, respostas ambíguas ou autorização dada antes de o relatório existir não contam.
3. **A autorização vale para o relatório apresentado.** Se o código mudou depois da auditoria, refaça a Fase 2 antes de refatorar.
4. **Operações destrutivas exigem autorização específica:** apagar arquivos que não foram criados por você, apagar dados, sobrescrever bancos, `git reset`, `git clean`, `git push`, `git commit`. A aprovação do relatório cobre apenas as remoções/movimentações de arquivos-fonte listadas no plano de refatoração.
5. **Não faça commit** a menos que o usuário peça.
6. **Não invente** evidências, linhas, severidades, resultados de teste ou saídas de execução. Todo finding precisa de `arquivo:linha` conferido no arquivo atual. Toda validação precisa de execução real.
7. **Não invente problemas para atingir quantidades.** Se o projeto tem poucos problemas, o relatório terá poucos findings — diga isso.
8. **Preserve as regras de negócio e os contratos** (rotas, métodos HTTP, formato de request/response, códigos de status, comando de inicialização documentado), salvo quando uma mudança de contrato estiver marcada no relatório e tiver sido aprovada.
9. **Não remova funcionalidades** para simplificar a arquitetura. Endpoints perigosos só são removidos ou restringidos se esse item foi aprovado.
10. **Não adicione dependências novas** sem aprovação. Prefira recursos da biblioteca padrão ou do framework já instalado (ex.: hashing de senha do próprio framework ou do módulo de criptografia nativo).
11. **Ignore na análise** o diretório da própria Skill (`.claude/`), dependências instaladas (`node_modules/`, `venv/`, `.venv/`, `site-packages/`), artefatos (`__pycache__/`, `dist/`, `build/`, `*.pyc`, bancos `.db`) e `.git/`.
12. **Registre tudo na Fase 3:** arquivos criados, modificados, movidos e removidos; comandos de validação executados e seus resultados.

## 6. Fluxo de execução

Execute as fases **em ordem**. Não pule fases. Ao final de cada uma, imprima a saída no formato definido.

### Fase 1 — ANALYZE (Análise do projeto)

**Objetivo:** compreender o projeto antes de qualquer diagnóstico. **Não modifica nada.**

1. Leia `references/project-analysis.md`.
2. Inventarie os arquivos-fonte (respeitando a regra 11) e conte arquivos e linhas.
3. Detecte linguagem e versão, framework e versão, dependências, banco de dados e estilo de acesso a dados (ORM, query builder ou SQL manual).
4. Localize o ponto de entrada e o comando de inicialização documentado (README, manifesto, scripts).
5. Inventarie rotas/endpoints (método + caminho + handler + arquivo:linha) e tabelas/entidades.
6. Identifique o domínio da aplicação a partir de entidades, rotas e dados de exemplo.
7. Classifique a responsabilidade **real** de cada arquivo e monte o grafo de dependências entre módulos.
8. Classifique a maturidade arquitetural (monolito plano, God Class, camadas parciais ou camadas adequadas). Isso orienta a Fase 3.
9. Imprima o resumo `PHASE 1: PROJECT ANALYSIS` no formato de `project-analysis.md` e siga para a Fase 2 sem pedir confirmação.

### Fase 2 — AUDIT (Auditoria)

**Objetivo:** identificar e documentar problemas com evidências. **Não modifica código.**

1. Leia `references/anti-patterns-catalog.md` e `references/severity-classification.md`.
2. Para **cada** anti-pattern do catálogo, aplique os sinais de detecção e a estratégia de investigação ao código. Use busca textual para localizar candidatos e **leia o contexto** de cada candidato antes de concluir.
3. Descarte candidatos que se enquadrem nos falsos positivos descritos no catálogo.
4. Investigue APIs deprecated (AP-19) contra as **versões declaradas** nos manifestos.
5. Para cada problema confirmado, registre: evidência (trecho com números de linha), arquivo, intervalo de linhas, função/rota, princípio violado e impacto concreto.
6. Classifique a severidade com `severity-classification.md`, considerando impacto, abrangência e contexto. Justifique.
7. **Deduplique:** ocorrências do mesmo problema em vários arquivos formam **um** finding com várias localizações. Problemas distintos no mesmo trecho que exigem correções diferentes (ex.: hash fraco × exposição do hash) são findings **separados**.
8. Marque os findings cuja correção **altera o contrato público** da API.
9. **Reconfira** cada `arquivo:linha` relendo o arquivo atual antes de finalizar.
10. Gere o relatório no formato exato de `references/audit-report-template.md`, com findings ordenados de CRITICAL para LOW. Se `$ARGUMENTS` trouxe um caminho, grave o relatório nele (crie o diretório pai, se necessário).
11. Apresente o **portão de autorização** (seção 7) e **PARE**. Não execute nenhuma ação da Fase 3 neste turno.

### Fase 3 — REFACTOR (Refatoração)

**Pré-condição:** autorização explícita do usuário (seção 7). Sem ela, não comece.

1. **Reavalie o relatório aprovado:** confirme quais findings entram (todos, ou todos exceto os recusados) e quais mudanças de contrato foram aprovadas.
2. Leia `references/mvc-architecture-guidelines.md`, `references/refactoring-playbook.md` e `references/validation-protocol.md`.
3. **Defina a arquitetura-alvo** adequada à stack e à maturidade detectadas na Fase 1. Não crie camadas vazias ou sem responsabilidade real.
4. **Monte o plano de refatoração:** para cada finding aprovado, o padrão RP-xx correspondente; a ordem de execução (seção "Ordem de execução" do playbook); as dependências entre alterações; os riscos; e os arquivos que serão criados, movidos e removidos. Imprima o plano no formato `REFACTORING PLAN` de `examples/refactoring-examples.md`.
5. **Capture o baseline** antes da primeira alteração, conforme `validation-protocol.md`: boot da aplicação original e resposta de cada endpoint inventariado.
6. **Execute as transformações de forma incremental**, um grupo de cada vez, na ordem do plano. Após cada grupo, verifique ao menos que a aplicação ainda importa/inicia. Se algo quebrar, corrija antes de seguir.
7. **Valide o resultado final** conforme `validation-protocol.md`: boot sem erros, todos os endpoints originais respondendo, diferenças em relação ao baseline apenas onde houve mudança de contrato aprovada, e reverificação dos sinais de detecção dos findings corrigidos.
8. **Imprima o relatório final** `PHASE 3: REFACTORING COMPLETE` no formato de `validation-protocol.md`, incluindo nova estrutura, mapeamento finding → correção, arquivos alterados, testes executados com resultados e pendências.

Se uma correção aprovada se revelar inviável sem quebrar comportamento ou sem uma decisão de negócio, **não force**: registre-a como pendente com o motivo e pergunte ao usuário.

## 7. Portão de autorização humana (fim da Fase 2)

Ao terminar o relatório, encerre o turno com exatamente este bloco (adaptando as listas):

```
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
================================
Findings que ALTERAM o contrato da API (exigem aprovação explícita):
  - F-xx — <nome> — <o que muda para o cliente>
  (ou: nenhum)

Responda:
  y / sim                     → refatorar todos os findings
  sim, exceto F-03, F-07      → refatorar todos, menos os listados
  n / não                     → encerrar sem modificar nenhum arquivo
```

Regras de interpretação:
- Só `y`, `sim`, `yes` ou equivalente inequívoco autorizam a Fase 3.
- Recusas parciais (`exceto ...`) excluem os findings listados do plano.
- Qualquer resposta ambígua, pergunta ou pedido de ajuste: responda ou ajuste o relatório e **apresente o portão de novo**.
- `n`/`não`: encerre informando que nenhum arquivo foi modificado.

## 8. Regras de validação

- A refatoração **só é concluída** quando: (a) a aplicação inicia com o comando documentado, sem exceções; (b) todos os endpoints do baseline respondem; (c) as diferenças em relação ao baseline são apenas as previstas nas mudanças de contrato aprovadas ou correções de defeitos documentadas no relatório.
- **Nunca** marque um item de validação como aprovado sem tê-lo executado nesta sessão. Se não conseguir executar (dependência ausente, sem rede, porta ocupada), declare o item como **NÃO VALIDADO** com o motivo.
- Se houver falhas não resolvidas, o relatório final diz **"Refatoração incompleta"** e lista as falhas. Não declare sucesso parcial como sucesso.
- "Zero anti-patterns remaining" só pode ser afirmado após reaplicar os sinais de detecção dos findings aprovados e não encontrar ocorrências. Caso contrário, liste os remanescentes.

## 9. Princípios de adaptação

- **Monolito plano** (tudo em poucos arquivos): extraia as camadas a partir de módulos misturados.
- **God Class** (uma classe concentra tudo): decomponha por responsabilidade, com um composition root injetando as dependências.
- **Camadas parciais** (pastas existem, mas a lógica está no lugar errado ou há módulos sem uso): preserve a organização existente, reconecte as abstrações já escritas, mova a lógica para o lugar certo e só crie o que falta.
- **Camadas adequadas:** concentre-se nos findings de código. Não reestruture por estética.

Em todos os casos, siga as convenções idiomáticas da linguagem e do framework detectados.
