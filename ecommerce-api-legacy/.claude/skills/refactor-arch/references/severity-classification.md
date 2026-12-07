# Classificação de Severidade

Este documento define **como atribuir severidade** a cada finding da Fase 2. A severidade não é uma propriedade fixa do anti-pattern: ela depende do **impacto concreto, da abrangência e do contexto** em que o problema aparece. O catálogo indica a faixa típica e as condições de cada nível; este documento estabelece o método e as regras de decisão.

---

## 1. Escala oficial (definição do curso — transcrição integral)

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### 1.1 Leitura operacional da escala

| Nível | Pergunta-chave | Se a resposta for "sim" |
|---|---|---|
| CRITICAL | O problema **impede o funcionamento correto**, **expõe dados sensíveis/credenciais** ou **elimina completamente** a separação de responsabilidades? | CRITICAL |
| HIGH | O problema é uma **violação forte de MVC/SOLID** que torna manutenção e testes **muito** difíceis, ou um risco grave que não chega a expor credenciais? | HIGH |
| MEDIUM | O problema afeta **padronização, duplicação, performance moderada, validação ou tratamento de erros**, sem comprometer a arquitetura toda nem expor dados sensíveis? | MEDIUM |
| LOW | O problema afeta apenas **legibilidade, nomenclatura ou clareza**, sem efeito funcional? | LOW |

Avalie de cima para baixo e pare no primeiro "sim" sustentado por evidência.

---

## 2. Método de classificação (aplicar a cada finding)

### Passo 1 — Ponto de partida

Use a **severidade típica** indicada no catálogo para o anti-pattern.

### Passo 2 — Avaliar três eixos

| Eixo | Perguntas | Efeito |
|---|---|---|
| **Impacto concreto** | O que acontece de fato se o problema se manifestar? Vazamento de credencial? Perda ou corrupção de dados? Queda do serviço? Só leitura mais difícil? | Define o nível base |
| **Abrangência** | Afeta um ponto isolado, um fluxo, um domínio ou a aplicação inteira? Quantas ocorrências, em quantos arquivos? | Pode subir ou descer um nível |
| **Explorabilidade / contexto** | É alcançável por uma requisição externa? Exige autenticação? Está no fluxo principal do negócio ou em código auxiliar? É ambiente de produção, script de dev ou teste? | Pode subir ou descer um nível |

### Passo 3 — Aplicar as regras de ajuste (seção 3)

### Passo 4 — Escrever a justificativa

Toda severidade precisa de uma justificativa com: (a) a definição do curso em que se enquadra; (b) o fato concreto do código que sustenta o enquadramento; (c) se houve ajuste em relação à faixa típica, o motivo.

Modelo:

> "Enquadra-se em **HIGH** ('estado global mutável em toda a aplicação'): a conexão definida em `db.py:4` é importada pelos 4 módulos da aplicação e compartilhada entre requisições. Não é CRITICAL porque não expõe dados nem impede o funcionamento."

---

## 3. Regras de ajuste por contexto

### 3.1 Regras de escalonamento (sobe a severidade)

| Situação | Regra |
|---|---|
| A falha é explorável por requisição externa **sem autenticação** e expõe credenciais, segredos ou permite execução arbitrária | **CRITICAL** |
| Uma única requisição malformada **derruba o processo** ou causa **perda total de dados** | Mínimo **HIGH** (mesmo que o anti-pattern seja tipicamente MEDIUM, como validação ausente) |
| O problema está no **fluxo principal de receita/negócio** e causa inconsistência de dados financeiros | Mínimo **HIGH** quando estrutural (ex.: fluxo multi-escrita sem transação) |
| A API **removida** na versão instalada impede a aplicação de iniciar ou de responder | **CRITICAL** ("impede o funcionamento correto") |
| Um mesmo arquivo/classe concentra **roteamento + persistência + regras de negócio** | **CRITICAL** (exemplo literal do curso) |
| O problema é usado/replicado **em toda a aplicação** (todos os módulos dependem dele) | Sobe um nível em relação ao uso isolado |

### 3.2 Regras de rebaixamento (desce a severidade)

| Situação | Regra |
|---|---|
| O anti-pattern existe, mas tem **abrangência limitada** (um único ponto de uso) | Desce um nível. Ex.: estado global mutável usado em um único ponto → MEDIUM em vez de HIGH |
| A separação de camadas está **gravemente violada, mas não ausente** (existem rotas separadas, um controller nominal, ORM) | HIGH em vez de CRITICAL |
| O dado exposto é **derivado** (hash) e não a credencial em claro | HIGH em vez de CRITICAL (a fraqueza do hash é outro finding) |
| O código está em **script de desenvolvimento, teste ou exemplo** não executado em produção | Desce um nível, e registre o contexto |
| A API está apenas **"legada"** (sem aviso de remoção, ainda suportada) | LOW, ou apenas uma observação, em vez de MEDIUM |

### 3.3 Regras de desempate

1. **Na dúvida entre dois níveis**, escolha o que tem a evidência mais forte e **explique a alternativa considerada**.
2. **Exemplos literais do curso prevalecem** quando o caso é idêntico ao exemplo (credencial hardcoded = CRITICAL, SQL Injection = CRITICAL, N+1 = MEDIUM, magic number = LOW). Quando o caso concreto é **mais grave ou mais brando** que o exemplo, ajuste com justificativa.
3. **God Class × Mixed Responsibilities.** Exige **as três** responsabilidades (HTTP/roteamento, persistência, regras) na mesma unidade para CRITICAL. Se o roteamento está separado e o problema é a mistura de regras com persistência ou com controllers, use AP-09 com HIGH.
4. **Não agrave por combinação.** Cada finding é classificado pelo próprio impacto. Se dois findings se potencializam (ex.: hash fraco + hash exposto), cite a combinação no campo *Impacto* de ambos, mas não suba a severidade de nenhum deles por isso.

---

## 4. Referência rápida por tipo de problema

| Tipo de problema | CRITICAL quando | HIGH quando | MEDIUM quando | LOW quando |
|---|---|---|---|---|
| Segredos/configuração | Credencial real, chave de assinatura ou chave de serviço no código | Debug/console de depuração exposto em rede sem segredos | Configuração fixa no código sem segredo (caminhos, portas) dificultando ambientes | Valor de dev claramente marcado, com override por ambiente |
| Injeção | Entrada externa concatenada em query/comando | Concatenação de valor interno com tipo validado (padrão inseguro latente) | — | — |
| Senhas | Texto puro, hash rápido sem salt (MD5/SHA1), "hash" caseiro ou reversível | Hash adequado com política fraca ou credencial padrão | — | — |
| Exposição de dados | Senha em claro, segredo ou cartão na resposta/log | Hash de senha ou token exposto; PII sensível em massa | PII pontual sem necessidade | E-mail/identificador em log de depuração |
| Controle de acesso | Endpoint público executa SQL/comando arbitrário ou devolve credenciais | Rotas administrativas/destrutivas sem autenticação; escalonamento de privilégio | Autorização inconsistente entre rotas equivalentes | — |
| Arquitetura | God Class (roteamento + persistência + regras) | Lógica pesada em controller/dados; camadas desconectadas; acoplamento sem DI; estado global em toda a app | Estado global restrito a um ponto | — |
| Dados | — | Fluxo principal multi-escrita sem transação | N+1; integridade referencial ausente localizada | — |
| Validação | — | Entrada malformada derruba o processo | Validação só de presença; tipos não verificados → 500 | — |
| Erros | — | Exceção não capturada encerra o processo | `except` genérico, `str(e)` ao cliente, erros ignorados, formato inconsistente | — |
| Duplicação | — | — | Regra ou validação replicada (especialmente se as cópias já divergem) | Pequena repetição local |
| APIs deprecated | API removida na versão instalada | — | Deprecated com remoção anunciada e uso amplo | Legada sem remoção anunciada, uso pontual |
| Legibilidade | — | — | — | Magic numbers, nomes ruins, código morto, logging com print, condicionais verbosas |

---

## 5. Regras contra distorção

- **Não infle** severidades para atingir quotas (ex.: "pelo menos 1 CRITICAL"). Se o projeto não tem nada CRITICAL, o relatório não terá CRITICAL.
- **Não deflacione** para "suavizar" o relatório. Credencial hardcoded continua CRITICAL mesmo que pareça ser "de exemplo", a menos que haja evidência (override por variável de ambiente, comentário de fixture de teste, arquivo de teste).
- **Seja consistente** dentro do mesmo relatório: duas ocorrências equivalentes recebem a mesma severidade. Se receberem severidades diferentes, a justificativa precisa explicar a diferença de contexto.
- **Consistência entre projetos:** o mesmo anti-pattern pode ter severidades diferentes em projetos diferentes. Isso é esperado, desde que a diferença de contexto esteja escrita na justificativa.

---

## 6. Checklist de classificação

- [ ] Parti da faixa típica do catálogo
- [ ] Avaliei impacto concreto, abrangência e contexto
- [ ] Apliquei as regras de escalonamento, rebaixamento e desempate cabíveis
- [ ] A justificativa cita a definição do curso e o fato do código
- [ ] Não agravei por combinação com outro finding
- [ ] Ocorrências equivalentes têm a mesma severidade
