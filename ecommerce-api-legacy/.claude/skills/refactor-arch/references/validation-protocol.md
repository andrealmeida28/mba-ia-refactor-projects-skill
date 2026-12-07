# Protocolo de Validação (Fase 3)

A refatoração só está concluída quando há **prova executada** de que a aplicação inicia e de que os endpoints originais continuam respondendo como antes, exceto pelas diferenças aprovadas. Este documento define como produzir essa prova e como relatá-la.

**Regra central:** nenhum item é marcado como aprovado sem ter sido executado nesta sessão. O que não pôde ser executado é declarado **NÃO VALIDADO**, com o motivo.

---

## 1. Visão geral

```
[antes da 1ª alteração]           [durante]                       [ao final]
 1. preparar workspace     →  4. checagem rápida por grupo  →  5. boot do código refatorado
 2. boot do original                                            6. reexecutar o plano de endpoints
 3. capturar o baseline                                         7. comparar com o baseline
                                                                8. reverificar os sinais dos findings
                                                                9. relatório final
```

---

## 2. Workspace de validação (evitar efeitos colaterais no repositório)

Executar a aplicação cria artefatos (bancos `.db`, caches, `node_modules`) e endpoints destrutivos alteram dados. Para não poluir o projeto:

1. Crie um diretório temporário **fora do projeto** (o diretório temporário/scratchpad da sessão ou `$TMPDIR`).
2. Copie o projeto para lá **excluindo** `.git/`, `.claude/`, `node_modules/`, `venv/`, `.venv/`, `__pycache__/` e bancos de dados (`*.db`, `*.sqlite*`).
3. Instale as dependências **declaradas** dentro do workspace (ambiente virtual Python no workspace; `npm install` no workspace). Não instale nada novo além do que o manifesto declara.
4. Siga exatamente o procedimento documentado no README do projeto (ex.: rodar o seed antes do boot, se o README pede).

| Momento | Workspace |
|---|---|
| Baseline | Cópia do código **original**, feita antes de qualquer alteração |
| Validação final | Nova cópia do código **refatorado** (banco limpo, mesmo procedimento) |

Usar cópias limpas nas duas medições garante que ambas partem do mesmo estado de dados, o que torna a comparação justa.

Se não for possível usar um workspace temporário, execute no próprio projeto e, ao final, remova **apenas** os artefatos que a validação criou e que estão no `.gitignore` (liste-os no relatório). Nunca apague arquivos que já existiam.

---

## 3. Boot (smoke test de inicialização)

1. Inicie a aplicação com o **comando documentado**, em segundo plano, com avisos de depreciação visíveis:
   - Python: `python -W default <entry>` (ou a variável `PYTHONWARNINGS=default`).
   - Node: `node --trace-deprecation <entry>` (ou `NODE_OPTIONS=--trace-deprecation npm start`).
2. Aguarde a porta responder (tente por até ~15 s; por exemplo, uma requisição simples a uma rota GET conhecida).
3. Critérios de aprovação:
   - O processo continua vivo.
   - A porta responde.
   - Não há traceback/stack trace no log de inicialização.
4. Registre: comando, porta, tempo até responder, avisos emitidos (deprecation, warnings).
5. Ao final dos testes, **encerre o processo** (pelo PID) e confirme que a porta foi liberada.

Se a porta estiver ocupada, use outra porta via variável de ambiente, se a aplicação suportar, e registre isso. Não mate processos que você não iniciou.

---

## 4. Plano de endpoints e baseline

### 4.1 Montar o plano

Fontes, em ordem: o inventário de endpoints da Fase 1; arquivos de exemplo de requisições do projeto (`.http`, coleções Postman, README); dados do seed.

Para **cada** endpoint inventariado, defina pelo menos um caso de sucesso. Inclua também casos de erro que o código original já tratava (ex.: 404 de recurso inexistente, 400 de campo obrigatório ausente).

Ordem de execução (para que um caso não destrua os dados de outro):

1. Leituras (GET de listas, GET por ID com IDs do seed, buscas, relatórios, health).
2. Criações (POST), guardando os IDs gerados.
3. Leituras dos recursos criados.
4. Atualizações (PUT/PATCH), preferencialmente nos recursos criados no passo 2.
5. Exclusões (DELETE) dos recursos criados no passo 2.
6. Operações destrutivas em massa ou administrativas (reset etc.), **por último**.

Formato do plano (salve-o no workspace, fora do projeto):

| # | Método | Caminho | Headers | Corpo | Objetivo |
|---|---|---|---|---|---|
| 1 | GET | /books | — | — | listar seed |
| 2 | POST | /books | `Content-Type: application/json` | `{"title":"X","author":"Y"}` | criar |

### 4.2 Executar e registrar

Execute o plano com a ferramenta disponível (`curl`, um script curto em Python com `urllib`, ou Node com `fetch`). Para cada caso, registre:
- status HTTP;
- `Content-Type`;
- corpo (JSON parseado, quando aplicável; texto, caso contrário);
- erro de conexão, se houver.

Guarde o resultado do baseline (ex.: `baseline.json` no workspace) **antes** de fazer qualquer alteração no projeto.

### 4.3 Campos voláteis

Na comparação, ignore valores que mudam a cada execução, mas compare a presença e o tipo deles: timestamps (`created_at`, `updated_at`, `date`), IDs gerados em criações, tokens emitidos, hashes, valores aleatórios. Liste no relatório os campos tratados como voláteis.

---

## 5. Checagem rápida durante a refatoração

Ao fim de cada grupo de transformações (ver "Ordem de execução" no playbook):
- confirme que o código ainda importa/compila (ex.: `python -c "import <módulo>"`, `node --check <arquivo>`);
- quando o grupo mexer em rotas, inicialização ou dados, faça um boot rápido e uma ou duas requisições.

Se quebrar, corrija antes de seguir para o próximo grupo. Não acumule quebras.

---

## 6. Validação final

1. Prepare um workspace novo com o código refatorado (seção 2).
2. Faça o boot (seção 3) com o mesmo comando documentado.
3. Reexecute **o mesmo plano** de endpoints (seção 4), com os ajustes previstos pelas mudanças de contrato aprovadas (ex.: incluir header de autenticação nas rotas que passaram a exigi-lo, e testar também sem ele).
4. Compare com o baseline, caso a caso:
   - **status** igual;
   - **estrutura** do corpo igual (mesmas chaves e tipos, mesma forma de listas);
   - **valores** iguais, exceto os voláteis.
5. Classifique cada diferença:

| Classe | Significado | Ação |
|---|---|---|
| Esperada — contrato aprovado | Ex.: campo `password` removido; 401 sem token | Registrar com o finding (F-xx) correspondente |
| Esperada — correção de defeito | Ex.: 400 em vez de 500 para entrada inválida; 404 em vez de sucesso falso | Registrar com o finding correspondente |
| **Regressão** | Qualquer outra diferença | Corrigir e repetir a validação |

6. Reverifique os sinais de detecção do catálogo para cada finding aprovado (busca textual + leitura). Registre "corrigido" ou "remanescente" para cada um.
7. Verifique a estrutura final contra o checklist de `mvc-architecture-guidelines.md`.

---

## 7. Critérios de conclusão

A Fase 3 está **concluída** somente se:

- [ ] o boot com o comando documentado passou (processo vivo, porta respondendo, sem traceback);
- [ ] todos os endpoints do baseline foram reexecutados;
- [ ] não há regressões (toda diferença é esperada e está ligada a um finding);
- [ ] os findings aprovados foram reverificados (corrigidos ou declarados remanescentes com motivo);
- [ ] os arquivos criados, modificados, movidos e removidos estão listados;
- [ ] os processos iniciados foram encerrados e os artefatos temporários fora do workspace foram limpos.

Se qualquer item falhar e não puder ser corrigido, o relatório final usa o título **"PHASE 3: REFACTORING INCOMPLETE"** e lista as pendências. Nunca declare sucesso parcial como sucesso.

---

## 8. Formato do relatório final da Fase 3

```
================================
PHASE 3: REFACTORING COMPLETE        (ou: PHASE 3: REFACTORING INCOMPLETE)
================================
Project: <nome>
Findings aprovados: <n> | corrigidos: <n> | remanescentes: <n> | excluídos pelo usuário: <lista>

## New Project Structure
<árvore de diretórios/arquivos relevantes, com a responsabilidade de cada camada>

## Before → After
| Antes | Depois |
|---|---|
| <arquivo/estrutura original> | <novos módulos que assumiram cada responsabilidade> |

## Findings → Correções
| Finding | Padrão | O que foi feito | Arquivos | Status |
|---|---|---|---|---|
| F-01 | RP-02 | Queries parametrizadas | <arquivos> | corrigido |

## Arquivos alterados
- Criados: <lista>
- Modificados: <lista>
- Movidos/renomeados: <de → para>
- Removidos: <lista> (todos previstos no plano aprovado)

## Validation
Comando de boot: `<comando>`  (workspace: <caminho temporário>)
  ✓ Application boots without errors            (ou ✗ + motivo)
  ✓ All <n> original endpoints respond           (<n> iguais ao baseline, <n> diferenças esperadas, <n> regressões)
  ✓ Deprecation warnings: <nenhum | lista>
  ✓ Detection signals re-checked: <n> corrigidos, <n> remanescentes

| # | Método | Caminho | Baseline | Depois | Resultado |
|---|---|---|---|---|---|
| 1 | GET | /books | 200 | 200 | igual |
| 7 | GET | /members/1 | 200 (com password) | 200 (sem password) | esperada — F-04 |

Campos voláteis ignorados: <lista>

## Diferenças esperadas de comportamento
- <F-xx>: <o que mudou para o cliente e por quê>

## Pendências e riscos residuais
- <finding remanescente, item não validado ou risco não aprovado (ex.: rotas sem autenticação porque RP-06 foi excluído)>

## Como executar
<comandos documentados, variáveis de ambiente novas (ver .env.example), como obter token se aplicável>
================================
```

Inclua no relatório os trechos relevantes do log de boot e da execução dos endpoints (resumidos). Eles servem de evidência para quem revisar o trabalho.
