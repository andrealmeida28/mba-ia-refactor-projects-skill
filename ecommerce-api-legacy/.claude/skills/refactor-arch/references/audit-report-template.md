# Template do Relatório de Auditoria (Fase 2)

O relatório da Fase 2 **deve seguir exatamente esta estrutura**. Ele é revisado por um humano antes de qualquer modificação e, depois, serve de contrato para a Fase 3.

---

## 1. Regras obrigatórias

1. **Sem localização, não há finding.** Todo finding tem `arquivo:linha` ou `arquivo:linhaInicial-linhaFinal` relativo à raiz do projeto, conferido no arquivo atual.
2. **Evidência é código real.** O trecho de evidência é copiado do arquivo, com os números de linha à esquerda (`42 | código`). Use `...` para omitir linhas intermediárias. Nunca reescreva, "limpe" ou invente trechos.
3. **Ordenação:** findings em ordem CRITICAL → HIGH → MEDIUM → LOW. Dentro da mesma severidade, ordene por impacto (segurança e integridade de dados primeiro).
4. **Identificadores do relatório:** `F-01`, `F-02`, ... em sequência, na ordem final. Cada finding também cita o anti-pattern do catálogo (`AP-xx`) e o padrão de correção do playbook (`RP-xx`).
5. **Sem duplicidade:** ocorrências do mesmo problema formam um finding com várias localizações. Problemas distintos (correções diferentes) são findings separados, mesmo no mesmo trecho.
6. **Recomendações só no campo "Direcionamento de melhoria".** Não as apresente como problemas.
7. **Contrato:** todo finding cuja correção altera o comportamento observável da API (campos de resposta, autenticação exigida, rota removida, formato de erro, nomes de campos) é marcado com `Altera contrato: Sim` e listado no portão de autorização.
8. **APIs deprecated:** a seção 6 é obrigatória. Se nada foi encontrado, ela diz isso explicitamente, citando as versões verificadas.
9. **Quantidade honesta:** o total reflete o que foi encontrado. Nunca complete quotas.
10. **Linguagem:** técnica e objetiva, em português. Os cabeçalhos de bloco (`ARCHITECTURE AUDIT REPORT`, `Summary`, `Findings`) ficam em inglês, para manter compatibilidade com o formato de saída esperado.

---

## 2. Estrutura do relatório

O bloco abaixo é o modelo. Substitua os `<...>`, mantenha os títulos e a ordem.

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome do diretório>
Stack:   <linguagem versão> + <framework versão> + <banco / estilo de acesso>
Files:   <N> analyzed | ~<L> lines of code
Date:    <AAAA-MM-DD>
Skill:   refactor-arch

## 1. Caracterização do projeto

| Item | Valor |
|---|---|
| Linguagem | <...> |
| Framework | <...> |
| Dependências relevantes | <...> |
| Banco de dados | <...> |
| Ponto de entrada / comando | <arquivo> — `<comando>` |
| Domínio | <...> |
| Endpoints | <N> |
| Tabelas / entidades | <...> |

## 2. Visão geral da arquitetura

<2 a 6 frases: maturidade arquitetural, onde ficam as responsabilidades de fato, fluxo típico de uma requisição, ausências relevantes (autenticação, error handler, DI, camada de serviço).>

Fluxo típico: `<request → ... → banco>`

## 3. Summary

CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n> | Total: <n>

| ID | Severidade | Anti-pattern | Arquivo principal | Altera contrato |
|---|---|---|---|---|
| F-01 | CRITICAL | <nome> (AP-xx) | `<arquivo>` | Sim/Não |
| ... | | | | |

## 4. Problemas prioritários

<Os 3 a 5 findings que devem ser corrigidos primeiro, em uma linha cada, com o motivo da prioridade (exposição de dados, integridade, bloqueio para as demais correções).>

1. **F-01** — <motivo>
2. ...

## 5. Findings

### [CRITICAL] F-01 — <Nome do problema> (AP-xx)

- **Categoria:** <Segurança | Arquitetura | Dados | Qualidade>
- **Arquivo:** `<caminho/arquivo.ext>:<linhaInicial>-<linhaFinal>` (adicionais: `<arquivo>:<linhas>`, ...)
- **Localização:** <função, método, rota ou classe>
- **Evidência:**

  ```<linguagem>
  <linha> | <código copiado>
  ...
  <linha> | <código copiado>
  ```

- **Descrição técnica:** <o que o código faz, por que é um problema, origem dos dados envolvidos>
- **Princípio violado:** <princípio ou boa prática, com referência (SOLID, OWASP, Twelve-Factor...)>
- **Impacto:** <consequência concreta: o que pode acontecer, com quem, em que escala>
- **Justificativa da severidade:** <definição do curso em que se enquadra + fato do código + ajuste aplicado, se houver>
- **Direcionamento de melhoria:** <ação recomendada> (RP-xx)
- **Altera contrato:** <Não | Sim — o que muda para o cliente>

---

### [HIGH] F-02 — ...

<repetir para cada finding, na ordem de severidade>

## 6. APIs deprecated

| Ocorrência | Arquivo:linhas | Status (legacy/deprecated/removed) | Desde a versão | Equivalente moderno |
|---|---|---|---|---|
| `<api>` | `<...>` | <...> | <...> | `<...>` |

<ou: "Nenhuma API deprecated identificada para <linguagem x.y>, <framework x.y>, <bibliotecas x.y>.">

## 7. Considerações finais

<Síntese: estado geral do projeto, riscos mais graves, padrões transversais, ponto de partida da refatoração (monolito / God Class / camadas parciais), dependências entre as correções e qualquer limitação da auditoria (arquivos não analisados, suposições).>

================================
Total: <n> findings
================================
````

---

## 3. Portão de autorização (sempre logo após o relatório)

Logo após o relatório, apresente o bloco definido na seção 7 do `SKILL.md`:

```
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
================================
Findings que ALTERAM o contrato da API (exigem aprovação explícita):
  - F-xx — <nome> — <o que muda para o cliente>

Responda:
  y / sim                     → refatorar todos os findings
  sim, exceto F-03, F-07      → refatorar todos, menos os listados
  n / não                     → encerrar sem modificar nenhum arquivo
```

Depois do portão, **encerre o turno**. Não inicie nenhuma ação da Fase 3.

---

## 4. Exemplo preenchido de um finding (domínio fictício)

```markdown
### [CRITICAL] F-02 — Injeção de SQL na busca de livros (AP-02)

- **Categoria:** Segurança
- **Arquivo:** `library/data.py:58-63` (adicionais: `library/data.py:91`, `library/data.py:120-122`)
- **Localização:** `buscar_livros()` — rota `GET /livros/busca`
- **Evidência:**

  ```python
  58 | def buscar_livros(termo, autor):
  59 |     sql = "SELECT * FROM livros WHERE 1=1"
  60 |     if termo:
  61 |         sql += " AND titulo LIKE '%" + termo + "%'"
  62 |     if autor:
  63 |         sql += " AND autor = '" + autor + "'"
  ```

- **Descrição técnica:** `termo` e `autor` vêm de `request.args` (`library/routes.py:34-35`) e são concatenados no SQL sem parametrização. O driver suporta placeholders `?`, já usados pelo projeto em `library/data.py:12`.
- **Princípio violado:** OWASP A03:2021 (Injection); queries parametrizadas.
- **Impacto:** Qualquer cliente lê ou altera tabelas arbitrárias, incluindo a de usuários.
- **Justificativa da severidade:** "SQL Injection" é exemplo literal de CRITICAL na escala do curso; entrada externa livre, rota pública.
- **Direcionamento de melhoria:** Parâmetros vinculados (`?`) e montagem de filtros por lista de cláusulas + lista de parâmetros (RP-02).
- **Altera contrato:** Não
```

---

## 5. Checklist antes de apresentar o relatório

- [ ] Todas as seções 1–7 presentes, na ordem
- [ ] Summary com contagens que batem com os findings
- [ ] Findings ordenados CRITICAL → LOW e numerados em sequência
- [ ] Todo finding com arquivo, linhas, localização e evidência copiada do código
- [ ] Linhas reconferidas no arquivo atual
- [ ] Cada finding com AP-xx e RP-xx
- [ ] Sem duplicidades; itens relacionados separados com motivo
- [ ] Mudanças de contrato marcadas e listadas no portão
- [ ] Seção de APIs deprecated preenchida (ou ausência declarada com versões)
- [ ] Nenhum finding inventado para completar quantidade
- [ ] Relatório gravado no caminho de `$ARGUMENTS`, se informado
- [ ] Portão de autorização apresentado e turno encerrado
