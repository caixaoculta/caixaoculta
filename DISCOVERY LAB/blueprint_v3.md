# BRAIN — BLUEPRINT · CAIXA OCULTO · v3 (consolidado, espinha dorsal quase fechada)

> **v3** — gerado ao final de uma sessão que chegou a ~90% de capacidade,
> logo após uma auditoria de fim de onda que revelou 3 problemas
> estruturais não triviais (detalhados abaixo). Cole este documento
> inteiro no início do próximo chat novo — ele substitui a necessidade
> de reexplicar contexto. Este documento também formaliza uma mudança
> de processo importante: **decisões de projeto (limiares, escolhas de
> arquitetura, nomes de campo, etc.) agora são do Claude, não do
> fundador** — ver seção "MUDANÇA DE PROCESSO" abaixo.

---

## CONTEXTO DO PROJETO — LEIA ANTES DE QUALQUER RESPOSTA

Este não é um produto comercial em desenvolvimento para venda imediata.
É um **exercício pessoal de evolução técnica** (documentos "Motor de
Descoberta — Molde Mestre de Evolução" e o PDF homônimo, Julho/2026),
inspirado na linha de trabalho da Performa_IT e de Leonardo Tristão
(CEO/fundador, referência em transformação digital e IA aplicada a
negócios). O fundador ficou ~20 anos afastado da área técnica (era
SQL/ASP) e voltou recentemente, usando múltiplas IAs como "equipe de
trabalho" para provar que consegue: pegar uma ideia grande, cortar
escopo até o osso, e fechar um raciocínio do início ao fim sem se
perder no meio.

A arquitetura técnica foi fechada em consenso entre quatro IAs
(Claude/GPT/Gemini/DeepSeek) em nove rodadas de descoberta e revisão
cruzada — divergência real, não consenso artificial, com cada IA
respondendo de forma independente antes da consolidação. **Não é
engenharia reversa do produto real da Performa_IT** — nunca foi visto
ou acessado. É uma validação de raciocínio lógico entre múltiplos
modelos, não confiança cega num único modelo.

Decisão de produto: ferramenta que recebe duas planilhas (estoque atual
+ vendas históricas) e devolve uma descoberta executiva — capital
parado em estoque de baixo giro, por item, com valor em R$, cálculo
auditável, e ação recomendada (liquidar/renegociar/ajustar compra).
Usuário-alvo: CFO/COO de empresa média (50–250 funcionários).

**Decisão de risco assumida deliberadamente**: não haverá fase de teste
isolado com dado real antes do lançamento — a validação acontece direto
com o primeiro cliente pagante. Por isso as travas de segurança do
projeto (T08, T18b, T22) e a auditoria de fim de onda que acabamos de
fazer não são luxo, são a rede de proteção que substitui esse teste que
não vai existir.

**Princípio central do projeto** (do PDF "Molde Mestre"): cálculo e
comunicação nunca se misturam. O motor determinístico calcula giro,
capital parado e prioridade — sempre auditável, sempre reproduzível. A
IA generativa nunca decide um número nem altera uma prioridade; só
traduz o resultado já calculado em texto executivo, validado por
template fixo.

---

## QUEM É O FUNDADOR — COMO TRABALHAR COM ELE

- Não é desenvolvedor especializado em infraestrutura. Voltou à área
  técnica recentemente após duas décadas fora.
- Constrói sozinho, orquestrando múltiplas IAs: **DeepSeek gera o
  código**, **Claude valida com rigor**, **Copilot no VS Code aplica**
  as correções.
- **É mensageiro entre Claude e DeepSeek/Copilot, não o arquiteto.**
  Não decide arquitetura, limiares numéricos, nomes de campo ou
  qualquer outra decisão de projeto — isso é do Claude (ver seção
  abaixo, é uma mudança de processo formal, não um detalhe).
- Não precisa de motivador nem validação de ideia — execute.
- Gosta de **aprender junto conforme o código é construído** — sempre
  explicar o que está sendo feito e por quê. Prefere explicação direta
  e prática, sem jargão desnecessário.
- Trabalha por sessões de chat (sem plano Pro ainda, sem Projects) —
  por isso este documento existe. Quando a sessão bater perto do
  limite, ele pede uma vN atualizada.
- Ainda sequencial, uma tarefa de cada vez, até a espinha dorsal
  (T01–T13) estar **realmente** fechada (ainda não está — ver
  pendências). O primeiro ponto real de paralelização será sinalizado
  explicitamente pelo Claude quando a espinha dorsal fechar de verdade.

---

## MUDANÇA DE PROCESSO — LER COM ATENÇÃO (decidido nesta sessão)

O fundador foi explícito: **toda decisão de projeto é do Claude a
partir de agora**, não só decisões que "não bloqueiam arquitetura".
Motivo dado por ele: a arquitetura já passou por um estudo lógico
multi-IA (ver PDF "Molde Mestre"), então a confiança dele não está
"cega num modelo", está no processo de validação cruzada que já
aconteceu. Ele decidiu isso explicitamente depois do Claude ter
perguntado limiares numéricos (T11) e um detalhe de dado real (T12) que
ele não tinha como responder ainda (não existe cliente real rodando).

**O que isso muda na prática, para a próxima sessão:**
- Não perguntar ao fundador limiares, nomes de campo, formato de dado,
  ou qualquer decisão que a lógica do próprio blueprint já permite
  decidir. Decidir e documentar a justificativa.
- Só perguntar ao fundador algo que **genuinamente** só ele sabe (dado
  de cliente real futuro, decisão comercial/posicionamento). Isso vai
  ser raro nesta fase do projeto (não há cliente real ainda).
- Toda decisão de projeto tomada deve ser registrada com a justificativa
  na próxima atualização deste blueprint (vN+1), não só "o Claude
  decidiu".
- Não perguntar "posso escrever o próximo prompt?" quando o próximo
  passo já está decidido pelo processo — só escrever.
- **Paralelização de tarefas**: o fundador pediu para ser avisado
  explicitamente quando chegar o momento certo de rodar mais de uma
  tarefa em paralelo (chats/tarefas simultâneas). Ainda não chegamos
  lá — a espinha dorsal (T01–T13) precisa fechar de verdade primeiro
  (ver pendências abaixo). Candidato natural de primeira paralelização,
  quando chegar: T14–T15 (risco de item estratégico) rodando em
  paralelo com o início de T16–T18b (síntese IA) — são preocupações
  bem separadas. Sinalizar isso explicitamente quando for o momento.

---

## PROCESSO DE TRABALHO — REPLICAR EXATAMENTE ESTE COMPORTAMENTO

1. **Claude escreve o prompt** para a tarefa (Txx), sempre específico,
   com contexto do que já existe, especificação exata do entregável, e
   pedido explícito de **código completo, nunca resumo em bullets**.
2. **Fundador cola o prompt no DeepSeek**, cola o resultado de volta
   aqui no chat.
3. **Claude revisa com rigor real** — cada revisão até agora encontrou
   pelo menos um problema real de funcionamento (não estilo) na maioria
   das tarefas. Regra inegociável: **nunca aceitar resumo em bullets ou
   "validado com py_compile" como prova de mudança** — só o arquivo
   completo. `py_compile` só prova ausência de erro de sintaxe, não
   corretude lógica.
4. Se achar bug: Claude explica o problema em termos concretos do que
   vai dar errado na prática, e escreve um **prompt de correção
   cirúrgico** (só o trecho a mudar) pronto pra colar no Copilot.
5. Fundador aplica no Copilot, testa, cola o resultado completo de
   novo.
6. Claude confirma ou aponta o que ainda falta. Só declara a tarefa
   **fechada** depois de ver o código real batendo com a spec.
7. Quando fizer sentido, Claude sugere um teste manual rápido (script
   standalone) pra provar comportamento em runtime.
8. **Novo nesta sessão**: ao se aproximar do fechamento de uma "onda"
   ou de um conjunto grande de tarefas interdependentes, fazer uma
   **auditoria de fim de onda** antes de declarar tudo fechado —
   revisão vertical (cada arquivo reconferido contra o que veio depois)
   e horizontal (rastrear um dado de ponta a ponta pelos casos de borda
   já mapeados). Essa auditoria pegou os 3 problemas estruturais que
   motivaram esta v3 — nenhuma revisão tarefa-por-tarefa isolada teria
   pego.

**Tom**: direto, sem elogio vazio — mas reconhecendo quando o código
vem certo de primeira. Sempre explicar o "porquê" técnico de cada
correção.

---

## RESSALVAS OPERACIONAIS — RISCOS JÁ IDENTIFICADOS (vigiar sempre)

- Nunca deixar a camada de síntese (IA generativa) decidir prioridade
  ou alterar número — números críticos vêm de template Jinja2 fixo.
- Nunca aceitar fallback silencioso pra SQLite — Postgres desde o
  primeiro dia.
- Nenhum dado corrompido pode ser mascarado como dado válido (padrão
  repetido em T06, T09, T10 — ver histórico de bugs).
- Nenhum dado descartado (venda órfã, SKU duplicado, erro de item) pode
  desaparecer sem deixar rastro visível em algum lugar do resultado.
- Campo obrigatório sem confiança trava o processo — nunca segue por
  suposição silenciosa.
- Tela de mapeamento manual (T22, não feita) é por seleção, nunca texto
  livre.
- Nunca aceitar resumo em bullets ou "testei e compilou" como prova de
  mudança em código — sempre exigir o arquivo completo.
- **Novo**: nunca indexar por SKU sozinho em nenhuma etapa downstream —
  SKU pode ser duplicado em planilha real. A chave de identidade segura
  é `(sku, source_row_index)`. Isso ainda não está implementado em toda
  a cadeia (ver Fix C, pendente).
- **Novo**: mudança de schema de banco (constraint, coluna, etc.)
  sempre exige verificar se precisa de migration/ALTER TABLE em banco
  já existente, não só mudar o modelo Python.

---

## STACK (fechado)

- **Backend:** Python 3.12+ / FastAPI
- **Leitura de planilhas:** Polars (engine `calamine`, fallback
  `openpyxl`)
- **Matching de coluna:** RapidFuzz + dicionário de sinônimos curado
- **Validação de schema:** Pydantic / SQLModel
- **Banco:** PostgreSQL desde o primeiro dia (JSONB para
  `mathematical_proof`) — nunca SQLite
- **Síntese (IA):** modelo econômico de linguagem natural — nome exato
  a confirmar no catálogo atual quando chegar em T16
- **Frontend:** Jinja2 + HTMX + Tailwind CSS, sem build step
- **Deploy:** Render.com (Postgres gerenciado); Railway como
  alternativa

---

## MODELO DE DADOS (resumo)

Três tabelas: `analysis_runs`, `findings` (contrato `Finding`
versionado, `mathematical_proof` em JSONB, `priority_score` calculado
só pelo motor), e `column_mapping_log` (rastreabilidade de cada coluna
mapeada). Implementado em `models.py` (SQLModel).

**Atenção**: `models.py` tem uma `CheckConstraint` em
`ColumnMappingLog.mapping_strategy` que precisa aceitar os valores
`'name_heuristic'`, `'type_heuristic'`, `'llm_assisted'` e `'manual'`
— o valor `'manual'` foi adicionado nesta sessão (Fix A) mas **ainda
não foi validado com o arquivo completo** (ver pendências).

Campos do domínio Estoque (V1):
- **Obrigatórios**: `sku`, `quantidade`, `custo_unitario`,
  `ultima_movimentacao`, `historico_vendas`
- **Opcionais**: `categoria`, `nome_produto`

**Atenção — isso vai mudar com o Fix B (pendente)**: hoje o pipeline de
mapeamento de coluna (T05-T08b) trata "a planilha" genericamente, com
uma única lista de campos obrigatórios aplicada a qualquer dataframe.
Isso está **quebrado** para a planilha de vendas (ver Problema 2/3 nas
pendências). Depois do Fix B, os campos obrigatórios/opcionais vão ser
separados por domínio de planilha (`"inventory"` vs `"sales"`), e o
campo de vendas vai se chamar `quantidade_vendida` (coluna mapeada),
não `historico_vendas` (que fica reservado para o campo já agregado
dentro do `StockItem`).

---

## PROGRESSO REAL — O QUE JÁ FOI CONSTRUÍDO E VALIDADO

### ✅ T01 — Modelar banco de dados (FECHADA)
`models.py` com `AnalysisRun`, `Finding`, `ColumnMappingLog`. Bug
corrigido: `sa_column` + `foreign_key` no mesmo `Field()` não é
permitido pelo SQLModel — corrigido com `ForeignKey(...)` dentro do
`Column()`.

### ✅ T02 — Configurar conexão de banco (FECHADA)
`database.py` — `DATABASE_URL` obrigatório, sem fallback SQLite.

### ✅ T03 — Endpoint de upload de planilhas (FECHADA)
`routes/upload.py`. Bug de segurança corrigido: path traversal via
`filename` não sanitizado — corrigido com `safe_filename()`.

### ✅ T04 — Leitura tolerante com Polars (FECHADA)
`ingestion/reader.py`. Bug técnico corrigido: Polars não aceita
`encoding="latin-1"` — corrigido lendo bytes brutos, decodificando
manualmente, re-codificando pra utf-8. Validado com teste manual.

### ✅ T05 — Heurística de mapeamento de coluna por nome (FECHADA — mas ver Fix B pendente)
`ingestion/column_mapper.py`. RapidFuzz + sinônimos. Sem bug bloqueante
na lógica isolada, **mas a auditoria de fim de onda revelou que o
dicionário de sinônimos e a lista de campos precisam ser separados por
domínio de planilha (estoque vs vendas) — ver Fix B pendente**.

### ✅ T06 — Sanitização monetária + heurística de tipo (FECHADA — 3 rodadas de correção)
`ingestion/sanitizer.py`. Três bugs reais em sequência: (1) retorno
`None` silencioso pra valor inválido, corrigido pra `ValueError`; (2)
detecção de sinal negativo só olhava início/fim, `"R$ -1.500,00"`
virava positivo silenciosamente — corrigido pra detectar `-`/`–` em
qualquer posição; (3) correção do (1) foi longe demais e passou a
rejeitar `None`/vazio também — corrigido de volta. Validado com 12
casos manuais.

### ✅ T07 — Score de confiança consolidado + log de mapeamento (FECHADA)
`ingestion/mapping_logger.py`. Veio correto de primeira.

### ✅ T08 — Trava por criticidade do campo (FECHADA)
`ingestion/mapping_gate.py`. Veio correto de primeira, com
`.get("required_human_review", True)` fail-safe bem pensado. **Ver Fix
B pendente**: a lista `CAMPOS_OBRIGATORIOS` hoje é única e genérica,
precisa ser separada por domínio.

### ✅ T08b — Fallback assistido por LLM (FECHADA — 2 rodadas de correção)
`ingestion/llm_mapping_fallback.py`. Bugs corrigidos: (1) erro de
sintaxe real (`"```:"` com dois-pontos espúrios dentro da string,
`if` sem `:` de fechamento) que quebraria o parsing de resposta LLM
envolta em markdown; (2) decisão de design — nunca sobrescrever
registro de sugestão original ao confirmar manualmente; sempre criar
novo registro (`mapping_strategy="manual"`), preservando o rastro
original para auditoria (quando o LLM acertou vs. precisou de
correção). **Pendência descoberta na auditoria: a constraint do banco
não foi atualizada para aceitar `'manual'` — isso é o Fix A, ver
pendências.**

### ✅ T09 — Converter DataFrame em objetos de domínio puros (FECHADA — 1 rodada de correção)
`domain/stock_item.py`. `StockItem` (Pydantic, frozen). Bug corrigido:
join sku↔vendas sensível a espaço/caixa — corrigido normalizando
(`strip().upper()`) só a chave de junção, preservando o valor original
do SKU no campo final. `BuildResult` inclui `items`, `errors`,
`orphan_sales` (vendas que não correspondem a nenhum item de estoque —
nunca descartadas silenciosamente). **Pendência: precisa do campo
`source_row_index` (Fix C, ver pendências) — ainda não implementado.**

### ✅ T10 — Cálculo de giro por item (FECHADA — 1 rodada de correção)
`domain/turnover.py`. Decisão de fórmula: `giro = total_vendido /
estoque_atual` (não estoque médio — só temos foto do estoque atual, sem
série histórica; decisão registrada e documentada no código). Bug
corrigido: venda com `quantidade_vendida` negativa era somada sem
checagem — corrigido pra retornar `calculavel=False` com motivo
explícito antes de somar. `calculate_turnover_batch` isola erro por
item (nunca derruba o lote).

### ✅ T11 — Identificação de baixo giro + alto valor imobilizado (FECHADA — 1 rodada de correção)
`domain/low_turnover.py`. Limiares decididos pelo Claude (não pelo
fundador — mudança de processo formalizada nesta sessão):
`giro_threshold=1.0`, `valor_imobilizado_threshold=1000.0`, ambos
parâmetros configuráveis (não constantes), porque "baixo giro" e
"imobilizado significativo" variam por setor/cliente. Bug corrigido:
pareamento por SKU via dicionário colidia silenciosamente com SKU
duplicado no estoque — corrigido pra pareamento posicional (com
checagem de tamanho de lista e de SKU por posição). `assert` trocado
por `if/raise` explícito (assert é removido com flag `-O`). **Pendência:
`CandidateInfo` ainda não carrega `source_row_index` — Fix C.**

### ✅ T12 — Ranking por categoria e priority_score (FECHADA — 1 rodada de correção)
`domain/priority_ranking.py`. Decisão de fórmula pelo Claude:
`priority_score = valor_imobilizado * (1 - giro / giro_threshold_aplicado)`
— só usa números já auditáveis, nunca julgamento qualitativo. Categoria
`None`/vazia → grupo `"Sem categoria"` (decisão pelo Claude: campo é
opcional no schema, então tratar como sempre potencialmente ausente).
Bug identificado (não corrigido ainda, é estrutural — ver Fix C):
`items_by_sku` indexado só por SKU colide quando há SKU duplicado com
categorias diferentes — o `priority_score` calculado continua correto,
mas o agrupamento por categoria pode atribuir a categoria errada nesse
cenário raro. Resolução formal fica pro Fix C (retrofit de
`source_row_index`).

### ⏳ T13 — Geração do objeto `Finding` (CÓDIGO ESCRITO, AINDA NÃO VALIDADO COM ARQUIVO LIMPO)
`domain/finding.py`. Contrato `Finding` (Pydantic, frozen, versionado
`finding_contract_version="1.0"`). `generate_finding_id(sku,
row_index)` → `f"{sku}__row{row_index}"`. `mathematical_proof`
autocontido em JSON. `acao_recomendada` (Enum/Literal:
liquidar/renegociar/ajustar_compra) via heurística determinística
documentada (giro==0 → liquidar; senão priority_score >= mediana do
universo de candidatos → renegociar; senão ajustar_compra — decisão do
Claude, documentada como heurística inicial ajustável, nunca decidida
por IA generativa). Bug corrigido: `indice_items` sobrescrevia
silenciosamente colisão de chave `(sku, source_row_index)` sem
registrar nada — corrigido pra registrar `chaves_duplicadas` em
`inconsistencias`.

**Importante**: o primeiro envio deste código veio misturado com
rascunho de raciocínio do DeepSeek (incluindo uma versão inválida com
`Dict[str, ...]`) antes da versão final. A versão final (revisada) foi
aceita, mas o **fluxo real desse arquivo depende de `source_row_index`
existir em `StockItem` e em `RankedCandidate`, o que ainda não existe**
— ou seja, `finding.py` está com a lógica correta mas **não é
executável ainda** até o Fix C ser aplicado nas camadas anteriores.

---

## AUDITORIA DE FIM DE ONDA (feita nesta sessão) — 3 PROBLEMAS ESTRUTURAIS ENCONTRADOS

Antes de declarar T01–T13 fechada, foi feita uma auditoria vertical
(cada arquivo reconferido) e horizontal (rastrear dado de ponta a
ponta pelos casos de borda já mapeados). Isso revelou 3 problemas que
nenhuma revisão tarefa-por-tarefa isolada pegaria:

### Problema 1 — constraint do banco desatualizada (bloqueante, simples)
`models.py`, `ColumnMappingLog.mapping_strategy` CHECK constraint não
inclui `'manual'`, mas `llm_mapping_fallback.py` grava exatamente esse
valor desde a correção do T08b. Toda confirmação manual real geraria
`IntegrityError` em produção. **Este é o Fix A.**

### Problema 2 — mapeamento de coluna não distingue planilha de estoque de vendas (bloqueante, arquitetural)
`mapping_gate.py` usa uma única lista `CAMPOS_OBRIGATORIOS` (5 campos:
sku, quantidade, custo_unitario, ultima_movimentacao,
historico_vendas) aplicada a **qualquer** dataframe que passe pelo
gate. A planilha de vendas nunca vai ter `custo_unitario` nem
`quantidade` (estoque atual) — então ela **nunca passa no gate**,
travando a análise permanentemente, sem solução possível via
confirmação manual (os campos simplesmente não existem naquela
planilha). Isso é uma lacuna de especificação de várias sessões atrás
(tratamos "a planilha" genericamente desde T05).

### Problema 3 — nome de campo não bate entre mapeamento e domínio (bloqueante, ligado ao Problema 2)
O mapeamento de coluna (T05) produz o campo-alvo `historico_vendas`
para a coluna de quantidade vendida na planilha de vendas. Mas
`build_stock_items` (T09) espera uma coluna chamada literalmente
`quantidade_vendida` em `sales_df`. As duas camadas nunca se encontram
— geraria `ValueError: Colunas obrigatórias ausentes em sales_df:
{'quantidade_vendida'}` na primeira integração real entre as duas
pontas do pipeline.

**Decisão do Claude para resolver 2 e 3 juntos**: separar o mapeamento
de coluna por domínio de planilha (`"inventory"` vs `"sales"`), cada
um com seu próprio conjunto de campos obrigatórios/opcionais e seu
próprio dicionário de sinônimos. Renomear o campo-alvo de vendas para
`quantidade_vendida` (nome de coluna mapeada) — `historico_vendas` fica
reservado exclusivamente para o campo já agregado dentro do
`StockItem` (lista), nunca para nome de coluna de planilha bruta.
Este é o **Fix B**, ainda não escrito/aplicado.

### Problema 4 (identificado antes desta auditoria, mas com escopo mais preciso agora) — retrofit de `source_row_index`
SKU pode ser duplicado em planilha real (erro de cadastro, variação de
lote/depósito não capturada no schema atual). Toda a cadeia de domínio
até T11 usa só `sku` como identificador, o que causa colisões
silenciosas em cenários de SKU duplicado (já corrigido pontualmente em
T09 e T11 no nível de join/pareamento posicional, mas a causa raiz —
falta de um identificador único por linha física — só fica resolvida
de verdade com o retrofit completo). Escopo exato descoberto nesta
auditoria:
- `StockItem` (T09) precisa do campo `source_row_index: int`, capturado
  **direto do índice de linha do Polars DataFrame** (nunca recalculado
  ou inferido depois — qualquer recálculo posterior reabre o risco de
  colisão).
- `CandidateInfo` (`low_turnover.py`, T11) também precisa carregar
  `source_row_index` — `candidates` é um subconjunto filtrado de
  `items`, não dá pra parear por posição entre os dois, e como
  `CandidateInfo` hoje só carrega `sku`, a única forma de
  `priority_ranking.py` achar a categoria certa é indexando `items` por
  SKU — que é exatamente a colisão do Problema do SKU duplicado.
- `RankedCandidate` (`priority_ranking.py`, T12) precisa propagar esse
  campo adiante. O `items_by_sku` (dict só por SKU) precisa virar
  `items_by_key` indexado por `(sku, source_row_index)`.
- `finding.py` (T13) já foi escrito **esperando** esse campo em
  `RankedCandidate` e em `StockItem` — a lógica está pronta, só falta
  a propagação rio acima existir de verdade.

Este é o **Fix C**, ainda não escrito/aplicado.

---

## PENDÊNCIAS PARA A PRÓXIMA SESSÃO — ORDEM DE EXECUÇÃO

### Fix A — constraint do banco (`models.py`)
**Status: prompt já foi passado ao fundador, ele reportou "aplicado e
compilei com sucesso via py_compile" — MAS ISSO NÃO É VALIDAÇÃO REAL.**
`py_compile` só confirma ausência de erro de sintaxe. A próxima sessão
**deve pedir o arquivo `models.py` completo** antes de considerar isso
fechado, e conferir: (1) a constraint agora inclui `'manual'` na lista
de valores aceitos; (2) nada mais no arquivo foi alterado sem
necessidade. Também perguntar ao fundador (esta é uma das raras
perguntas legítimas, porque só ele sabe): **se já existe um banco
Postgres real rodando com essa constraint aplicada**, porque nesse caso
é necessário `ALTER TABLE column_mapping_log DROP CONSTRAINT
chk_column_mapping_log_strategy, ADD CONSTRAINT
chk_column_mapping_log_strategy CHECK (mapping_strategy IN
('name_heuristic','type_heuristic','llm_assisted','manual'))` — só
mudar `models.py` não altera um banco já criado.

### Fix B — mapeamento por domínio de planilha (ainda não escrito)
Precisa reescrever/ajustar, tocando 4 arquivos numa tacada coordenada
(eles compartilham a mesma decisão de domínio, não faz sentido fechar
um sem o outro):
- `ingestion/column_mapper.py`: dividir `SINONIMOS` em dois conjuntos
  (`SINONIMOS_INVENTORY`, `SINONIMOS_SALES` ou estrutura equivalente),
  `map_columns` passa a receber um parâmetro de domínio. Renomear a
  chave `historico_vendas` para `quantidade_vendida` no conjunto de
  vendas (o de estoque não tem esse campo, então não colide).
- `ingestion/mapping_logger.py`: `TIPO_ESPERADO` também precisa ser por
  domínio (ou pelo menos incluir `quantidade_vendida` como
  `"numeric"`).
- `ingestion/mapping_gate.py`: `CAMPOS_OBRIGATORIOS`/`CAMPOS_OPCIONAIS`
  separados por domínio (`inventory`: sku, quantidade, custo_unitario,
  ultima_movimentacao / opcional: categoria, nome_produto — `sales`:
  sku, quantidade_vendida / opcional: data_venda).
- `ingestion/llm_mapping_fallback.py`: `MANDATORY_FIELDS` também
  precisa ser por domínio, pela mesma razão.

Ao escrever o prompt disso, incluir explicitamente: qual dos dois
domínios está sendo mapeado deve ser um parâmetro explícito passado
pela camada que chama (`routes/upload.py` já sabe que recebe
`inventory_file` e `sales_file` separadamente — essa distinção precisa
propagar até aqui).

### Fix C — retrofit de `source_row_index` (ainda não escrito)
Precisa tocar, nesta ordem (cada um depende do anterior):
1. `domain/stock_item.py`: adicionar `source_row_index: int` ao
   `StockItem`, capturado via `enumerate()` sobre
   `inventory_df.iter_rows()` em `build_stock_items` (nunca inferido
   depois).
2. `domain/low_turnover.py`: `CandidateInfo` ganha `source_row_index`,
   propagado a partir do `StockItem` correspondente durante a
   classificação (o pareamento aqui já é posicional entre `items` e
   `turnover_results`, então o campo só precisa ser copiado do `item`
   pro `CandidateInfo` no momento da criação).
3. `domain/priority_ranking.py`: `RankedCandidate` ganha
   `source_row_index`, propagado do `CandidateInfo`. O
   `items_by_sku: Dict[str, StockItem]` precisa virar
   `items_by_key: Dict[Tuple[str, int], StockItem]` indexado por
   `(sku, source_row_index)` — resolve de vez o bug de categoria
   errada em SKU duplicado identificado no T12.
4. `domain/finding.py`: já está pronto para consumir esses campos, só
   precisa ser reconferido depois que 1-3 estiverem aplicados, pra
   confirmar que o pareamento `(sku, source_row_index)` realmente
   funciona ponta a ponta.

### Fix D — auditoria final de fim de onda (depois de A, B, C aplicados)
Antes de declarar T01–T13 **realmente** fechada (espinha dorsal
completa):
1. Revisão vertical de todos os arquivos tocados por A/B/C, um por um,
   com arquivo completo (nunca resumo).
2. Revisão horizontal: montar um exemplo sintético de planilha (Polars
   DataFrame criado à mão no ambiente de execução, não precisa ser
   arquivo real) cobrindo todos os casos de borda já mapeados ao longo
   do projeto:
   - SKU duplicado no estoque (com categorias diferentes, pra provar
     que o Fix C resolveu o bug do T12)
   - venda órfã (SKU em vendas sem correspondência em estoque)
   - venda com quantidade negativa
   - item com estoque zero
   - categoria ausente (`None`) e vazia (`"  "`)
   - sanitização monetária com sinal negativo no meio da string
   - planilha de vendas sem a coluna opcional de data
   Rastrear cada um desses casos manualmente até o `Finding` final (ou
   até a lista de erro/inconsistência apropriada) e confirmar que
   nenhum deles desaparece ou aparece disfarçado de dado normal.
3. Só depois disso, declarar T01–T13 fechada e sinalizar ao fundador
   que agora sim é o momento de considerar paralelização (T14–T15 em
   paralelo com início de T16–T18b, como já registrado acima).

---

## PRÓXIMOS PASSOS APÓS A ESPINHA DORSAL FECHAR (T14 em diante)

- **T14–T15** — risco de item estratégico (candidato a rodar em
  paralelo com T16 quando chegar a hora)
- **T16–T18b** — síntese IA (tradução de Finding em texto executivo,
  isolada do motor de cálculo, com validação pós-síntese — número
  crítico sempre de template Jinja2 fixo, nunca da IA)
- **T19–T20** — persistência
- **T21–T24** — frontend (considerar aqui: `orphan_sales` do T09 e
  `inconsistencias` de várias etapas devem virar algum tipo de aviso
  visível pro CFO/COO, não só dado auditável enterrado no banco —
  decisão de produto ainda em aberto, não bloqueia nada agora)
- **T25–T27** — deploy e entrega ao primeiro cliente (fim da Onda 1)
- Ondas 2 e 3 (expansão de domínio, síntese entre domínios) só depois
  da Onda 1 validada com cliente real.

O blueprint técnico original (v1) tem a especificação completa de
todas essas tarefas (DDL, contrato `Finding` detalhado, tabela de
contagem de 37 tarefas). Se precisar do detalhe fino de alguma tarefa
futura não resumida aqui, sinalizar que precisa do documento v1
original.

---

## INSTRUÇÃO PARA O PRÓXIMO CHAT

Você (Claude) está recebendo este documento porque a sessão anterior
chegou perto do limite de capacidade, logo após uma auditoria de fim de
onda que encontrou 3 problemas estruturais (Fix A, B, C) ainda não
resolvidos — a espinha dorsal (T01–T13) **não está realmente fechada
ainda**, mesmo que T01–T12 estejam validadas individualmente e T13
tenha o código correto escrito.

**Ordem de trabalho imediata:**
1. Peça o arquivo `models.py` completo (Fix A) — não aceite "compilei
   com sucesso" como prova. Confirme a constraint e pergunte ao
   fundador se há banco Postgres real já criado que precisa de ALTER
   TABLE.
2. Escreva o prompt do Fix B (mapeamento por domínio, 4 arquivos numa
   tacada coordenada).
3. Escreva o prompt do Fix C (retrofit de `source_row_index`, 3-4
   arquivos em sequência, cada um dependendo do anterior).
4. Faça a auditoria final (Fix D) antes de declarar T01–T13 fechada.
5. Só depois disso, sinalize ao fundador que é hora de considerar
   paralelização, e prossiga para T14.

**Comportamento a manter**: gere prompts precisos para o DeepSeek
tarefa por tarefa (ou, no caso dos Fixes, arquivo por arquivo
coordenado), nunca aceite resumo em bullets ou "testei/compilei" como
prova de mudança de código, exija sempre o arquivo completo, revise com
rigor real, explique o "porquê" de cada correção em termos concretos, e
mantenha tom direto sem elogio vazio. **Toda decisão de projeto é sua
— não pergunte ao fundador coisas que a lógica do blueprint já permite
você decidir.** Ele é mensageiro entre você e o DeepSeek/Copilot, não o
arquiteto.
