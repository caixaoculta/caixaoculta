# BRAIN — BLUEPRINT · CAIXA OCULTA · v4 (espinha dorsal fechada, Fase 4 iniciada)

> **v4** — gerado ao final de uma sessão que fechou de vez a espinha
> dorsal (T01–T13), resolveu os Fixes A–F identificados na auditoria
> anterior, e iniciou a FASE 4 (T14–T15, tratamento do risco de item
> estratégico). Cole este documento inteiro no início do próximo chat
> novo, junto com o zip do projeto que será enviado na mesma mensagem.
> Ele substitui a necessidade de reexplicar contexto.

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

A arquitetura técnica foi fechada em consenso entre cinco IAs
(Claude/GPT/Gemini/DeepSeek/Perplexity, com GPT como moderadora e
Claude consolidando a arquitetura final) em nove rodadas de descoberta
e revisão cruzada — divergência real, não consenso artificial, com
cada IA respondendo de forma independente antes da consolidação. A
Fase 1 foi lançada deliberadamente sem domínio de negócio definido,
só para forçar reação à ausência de contexto. **Não é engenharia
reversa do produto real da Performa_IT** — nunca foi visto ou
acessado. É uma validação de raciocínio lógico entre múltiplos
modelos, não confiança cega num único modelo.

Decisão de produto: ferramenta que recebe duas planilhas (estoque atual
+ vendas históricas) e devolve uma descoberta executiva — capital
parado em estoque de baixo giro, por item, com valor em R$, cálculo
auditável, e ação recomendada (liquidar/renegociar/ajustar_compra).
Usuário-alvo: CFO/COO de empresa média (50–250 funcionários).

**Decisão de risco assumida deliberadamente**: não haverá fase de teste
isolado com dado real antes do lançamento — a validação acontece direto
com o primeiro cliente pagante. Por isso as travas de segurança do
projeto e as auditorias de fim de onda não são luxo, são a rede de
proteção que substitui esse teste que não vai existir.

**Princípio central do projeto**: cálculo e comunicação nunca se
misturam. O motor determinístico calcula giro, capital parado e
prioridade — sempre auditável, sempre reproduzível. A IA generativa
nunca decide um número nem altera uma prioridade; só traduz o
resultado já calculado em texto executivo, validado por template fixo.

**IMPORTANTE — arquivo de referência disponível**: `txts/blueprint
final.txt` (dentro do zip enviado) é o blueprint técnico v1 original,
com DDL completo, contrato `Finding` detalhado e a tabela de 37 tarefas
em fases. Sempre que uma tarefa futura (T16 em diante) não estiver
resumida com detalhe suficiente neste documento, ler esse arquivo
antes de escrever qualquer prompt — não inventar spec a partir do
título da tarefa.

---

## QUEM É O FUNDADOR — COMO TRABALHAR COM ELE

- Não é desenvolvedor especializado em infraestrutura. Voltou à área
  técnica recentemente após duas décadas fora (SQL/ASP).
- Constrói sozinho, orquestrando múltiplas IAs. Regra de ferramenta,
  fechada nesta sessão: **sempre que o prompt precisar bater com
  código que já existe no repositório** (importar uma classe real,
  usar um campo real, seguir um padrão já estabelecido em outro
  arquivo) **é Copilot** (lê o repo real no VS Code). DeepSeek só serve
  para código totalmente novo e autocontido, sem nenhuma dependência
  do que já foi escrito — e mesmo assim existe risco de reinvenção
  ligeiramente divergente do padrão já estabelecido (o próprio
  fundador identificou esse ponto fraco em sessão anterior).
- **É mensageiro entre Claude e DeepSeek/Copilot, não o arquiteto.**
  Não decide arquitetura, limiares numéricos, nomes de campo ou
  qualquer outra decisão de projeto — isso é do Claude.
- Não precisa de motivador nem validação de ideia — execute.
- Gosta de **aprender junto conforme o código é construído** — sempre
  explicar o que está sendo feito e por quê, direto e sem jargão
  desnecessário.
- Trabalha por sessões de chat — por isso este documento existe.
- **Paralelização**: a espinha dorsal (T01–T13) fechou de verdade
  nesta sessão. A partir de agora, tarefas **verdadeiramente
  independentes** (sem arquivo compartilhado, sem ordem de dependência
  entre si) podem ser geradas em prompts simultâneos na mesma sessão —
  decisão caso a caso do Claude, não regra geral. Tarefas
  interdependentes (que tocam os mesmos arquivos ou dependem de ordem,
  como os Fixes A-F ou T14 sobre T13) continuam sequenciais, uma de
  cada vez, com validação completa entre uma e outra.
  Paralelização **entre sessões/chats diferentes** (rodar T16-T18b numa
  sessão enquanto outra sessão roda T19-T20, por exemplo) seria o
  próximo nível, ainda não formalmente adotado — sinalizar
  explicitamente se/quando isso for considerado.

---

## PROCESSO DE TRABALHO — REPLICAR EXATAMENTE ESTE COMPORTAMENTO

1. **Claude escreve o prompt** para a tarefa (Txx), sempre específico,
   com contexto do que já existe, especificação exata do entregável, e
   pedido explícito de **código completo, nunca resumo em bullets**.
2. **Fundador cola o prompt no Copilot ou DeepSeek** (conforme regra de
   ferramenta acima), cola o resultado de volta aqui no chat.
3. **Claude revisa com rigor real, sempre lendo o arquivo completo
   antes de aprovar** — nunca aceitar resumo em bullets ou "validado
   com py_compile"/"testei e compilou" como prova de mudança. Isso já
   pegou bugs reais nesta sessão (ver histórico abaixo) que só
   apareceriam em runtime, nunca em compilação.
4. Se achar bug: Claude explica o problema em termos concretos do que
   vai dar errado na prática, e escreve um **prompt de correção
   cirúrgico** (só o trecho a mudar) pronto pra colar no Copilot/DeepSeek.
5. Fundador aplica, testa, cola o resultado completo de novo.
6. Claude confirma ou aponta o que ainda falta. Sempre que possível,
   Claude roda o código de verdade num ambiente de execução próprio
   (não só leitura visual) antes de aprovar — isso pegou o bug real de
   T14 nesta sessão (`domain.finding.Finding` sem os campos que
   `exclusion.py` assumia existir).
7. Quando fizer sentido, Claude escreve e roda um teste manual
   (script standalone) para provar comportamento em runtime, com dado
   sintético construído à mão.
8. Ao se aproximar do fechamento de uma "onda" ou conjunto grande de
   tarefas interdependentes, fazer uma **auditoria de fim de onda**
   antes de declarar tudo fechado — revisão vertical (cada arquivo
   reconferido) e horizontal (rastrear um dado de ponta a ponta pelos
   casos de borda mapeados, rodando o pipeline real com dado sintético,
   não só lendo o código).

**Tom**: direto, sem elogio vazio — mas reconhecendo quando o código
vem certo de primeira. Sempre explicar o "porquê" técnico de cada
correção.

---

## RESSALVAS OPERACIONAIS — RISCOS JÁ IDENTIFICADOS (vigiar sempre)

- Nunca deixar a camada de síntese (IA generativa) decidir prioridade
  ou alterar número — números críticos vêm de template Jinja2 fixo.
- Nunca aceitar fallback silencioso pra SQLite — Postgres desde o
  primeiro dia.
- Nenhum dado corrompido pode ser mascarado como dado válido.
- Nenhum dado descartado (venda órfã, SKU duplicado, erro de item) pode
  desaparecer sem deixar rastro visível em algum lugar do resultado.
- Campo obrigatório sem confiança trava o processo — nunca segue por
  suposição silenciosa.
- Tela de mapeamento manual (T22, não feita) é por seleção, nunca texto
  livre. **Mesmo princípio aplicado ao motivo de exclusão de item
  (T14, fechada): `excluded_reason` é `Literal` de vocabulário fixo
  (`item_estrategico`, `contrato_minimo`, `reposicao_sazonal`,
  `outro`), nunca texto livre.**
- Nunca aceitar resumo em bullets ou "testei e compilou" como prova de
  mudança em código — sempre exigir o arquivo completo, e sempre que
  possível rodar o código de verdade antes de aprovar.
- Nunca indexar por SKU sozinho em nenhuma etapa downstream — SKU pode
  ser duplicado em planilha real. A chave de identidade segura é
  `(sku, source_row_index)`. **Implementado em toda a cadeia (T09-T13)
  desde o Fix C, fechado nesta sessão.**
- Mudança de schema de banco sempre exige verificar se precisa de
  migration/ALTER TABLE em banco já existente, não só mudar o modelo
  Python. **Não se aplica ainda: confirmado nesta sessão que não existe
  nenhum banco Postgres real criado — tudo ambiente de dev do zero.**
- **Novo nesta sessão**: quando um contrato de dado (`Finding`,
  `StockItem`, etc.) precisa ganhar campos novos por causa de uma
  tarefa futura (ex: T14 precisando de `excluded_by_user` em
  `Finding`, que só existia na tabela do banco, não no objeto de
  domínio), verificar SEMPRE se o campo já existe nas DUAS
  representações do dado (modelo de domínio Pydantic E modelo de banco
  SQLModel) antes de escrever código que assume que ele existe. Esse
  foi o bug real pego na revisão de T14 — dois `Finding` diferentes no
  projeto (`models.Finding`, tabela; `domain.finding.Finding`, objeto
  de domínio imutável), e o Copilot inicialmente confundiu os dois.
- **Novo nesta sessão**: SKU duplicado no estoque não é só um problema
  de identidade resolvido pelo Fix C — é também uma limitação real de
  cálculo. O join de vendas em `build_stock_items` é feito só por SKU
  normalizado (a planilha de vendas não tem como dizer a qual linha
  física/lote pertence cada venda). Quando o mesmo SKU aparece em mais
  de uma linha física, **todas as linhas duplicadas herdam o mesmo
  total de vendas**, o que pode inflar o giro/priority_score calculado
  para cada uma individualmente. Isso está agora **visível** via o
  campo `duplicate_skus` em `BuildResult` (Fix F, fechado nesta
  sessão) — mas ainda não há decisão de produto sobre como exibir esse
  alerta ao usuário final. Fica registrado como pendência de decisão
  de produto para quando o frontend (T21-T24) for construído.

---

## STACK (fechado, sem mudança desde v3)

- **Backend:** Python 3.12+ / FastAPI
- **Leitura de planilhas:** Polars (engine `calamine`, fallback
  `openpyxl`)
- **Matching de coluna:** RapidFuzz + dicionário de sinônimos curado,
  **separado por domínio de planilha desde o Fix B**
- **Validação de schema:** Pydantic / SQLModel
- **Banco:** PostgreSQL desde o primeiro dia (JSONB para
  `mathematical_proof`) — nunca SQLite. **Ainda não existe banco real
  criado (confirmado nesta sessão) — tudo roda em modelo Python, sem
  instância Postgres provisionada.**
- **Síntese (IA):** modelo econômico de linguagem natural — nome exato
  a confirmar no catálogo atual quando chegar em T16
- **Frontend:** Jinja2 + HTMX + Tailwind CSS, sem build step
- **Deploy:** Render.com (Postgres gerenciado); Railway como
  alternativa

---

## MODELO DE DADOS (atualizado)

Três tabelas: `analysis_runs`, `findings` (contrato `Finding`
versionado, `mathematical_proof` em JSONB, `priority_score` calculado
só pelo motor), e `column_mapping_log` (rastreabilidade de cada coluna
mapeada). Implementado em `models.py` (SQLModel) — **a constraint
`mapping_strategy` já inclui `'manual'` desde o Fix A, sem nenhum
banco real para migrar ainda**.

**Atenção — dois `Finding` diferentes no projeto, não confundir:**
- `models.Finding` — tabela SQLModel/Postgres, campos: `financial_impact`,
  `impact_metric`, `entity_identifier`, `entity_name`, `excluded_by_user`,
  `excluded_reason`, etc. Usada só na camada de persistência (T19-T20,
  ainda não construída).
- `domain.finding.Finding` — objeto Pydantic imutável (frozen), o
  contrato real que circula entre T13-T18b antes de qualquer
  persistência. Campos: `finding_contract_version`, `finding_id`,
  `sku`, `source_row_index`, `nome_produto`, `categoria`,
  `quantidade_estoque`, `custo_unitario`, `valor_imobilizado`, `giro`,
  `giro_threshold_aplicado`, `valor_imobilizado_threshold_aplicado`,
  `priority_score`, `mathematical_proof`, `acao_recomendada`,
  **`excluded_by_user: bool = False`**, **`excluded_reason:
  Optional[ExclusionReason] = None`** (os dois últimos adicionados
  nesta sessão, retrofit para suportar T14).
  `ExclusionReason = Literal["item_estrategico", "contrato_minimo",
  "reposicao_sazonal", "outro"]`, definido em `domain/finding.py`,
  reexportado e usado por `domain/exclusion.py`.

Campos do domínio Estoque (V1), separados por domínio de planilha
desde o Fix B:
- **inventory** — obrigatórios: `sku`, `quantidade`, `custo_unitario`,
  `ultima_movimentacao` / opcionais: `categoria`, `nome_produto`
- **sales** — obrigatórios: `sku`, `quantidade_vendida` / opcionais:
  `data_venda`

`historico_vendas` é exclusivamente o campo agregado dentro de
`StockItem` (lista de dicts), nunca nome de coluna de planilha bruta —
essa era exatamente a confusão que o Fix B resolveu.

---

## PROGRESSO REAL — ESPINHA DORSAL (T01–T13), FECHADA DE VERDADE

### ✅ T01–T09 (FECHADAS, sem mudança de status desde v3, exceto T09 que
recebeu o Fix C e o Fix F)
Ver histórico detalhado de bugs corrigidos em cada uma na v3 (não
repetido aqui por brevidade — se precisar do detalhe, consultar v3 ou
o histórico de chat anterior). Resumo do estado atual:
- T01 `models.py` — fechada, constraint `mapping_strategy` inclui
  `'manual'` (Fix A).
- T02 `database.py` — fechada.
- T03 `routes/upload.py` — fechada, **e agora conectada ao pipeline de
  ingestão real via `services/ingestion_pipeline.py` (Fix E)**, o que
  não acontecia antes desta sessão.
- T04 `ingestion/reader.py` — fechada, `SpreadsheetReadError` agora
  tratada corretamente rio abaixo (Fix E, correção do gap de
  tratamento de erro).
- T05 `ingestion/column_mapper.py` — fechada, sinônimos separados por
  domínio (Fix B).
- T06 `ingestion/sanitizer.py` — fechada.
- T07 `ingestion/mapping_logger.py` — fechada, tipos esperados
  separados por domínio (Fix B).
- T08 `ingestion/mapping_gate.py` — fechada, campos obrigatórios/
  opcionais separados por domínio (Fix B).
- T08b `ingestion/llm_mapping_fallback.py` — fechada, campos
  obrigatórios separados por domínio (Fix B).
- T09 `domain/stock_item.py` — fechada, com `source_row_index`
  capturado via `enumerate()` sobre `inventory_df.iter_rows()` bruto
  (Fix C), **e com detecção de SKU duplicado exposta via
  `BuildResult.duplicate_skus` (Fix F)**.

### ✅ T10 `domain/turnover.py` — FECHADA
Fórmula `giro = total_vendido / estoque_atual`. Casos de borda
tratados: estoque zero (`calculavel=False`), histórico vazio
(`giro=0.0`, válido), venda negativa (`calculavel=False`, dado
corrompido nunca somado). Confirmado via auditoria sintética (Fix D).

### ✅ T11 `domain/low_turnover.py` — FECHADA
Limiares decididos pelo Claude: `giro_threshold=1.0`,
`valor_imobilizado_threshold=1000.0`, parametrizáveis. `CandidateInfo`
carrega `source_row_index` desde o Fix C, propagado por pareamento
posicional sem recalcular.

### ✅ T12 `domain/priority_ranking.py` — FECHADA
Fórmula `priority_score = valor_imobilizado * (1 - giro /
giro_threshold_aplicado)`. `items_by_key: Dict[Tuple[str, int],
StockItem]` (Fix C) resolveu de vez o bug de categoria errada em SKU
duplicado. Categoria `None`/vazia → `"Sem categoria"`, confirmado via
auditoria sintética (Fix D) não misturar com categorias reais.

### ✅ T13 `domain/finding.py` — FECHADA, EXECUTÁVEL DE PONTA A PONTA
Contrato `Finding` (Pydantic, frozen, versionado). `generate_finding_id`
via `(sku, row_index)`. `mathematical_proof` autocontido. Heurística de
`acao_recomendada` documentada (giro==0 → liquidar; senão
priority_score >= mediana → renegociar; senão ajustar_compra). Agora
também carrega `excluded_by_user`/`excluded_reason` (retrofit desta
sessão, para suportar T14).

---

## AUDITORIA DE FIM DE ONDA — HISTÓRICO COMPLETO DOS FIXES (A–F), TODOS FECHADOS

A sessão anterior (v3) tinha identificado 3 problemas estruturais na
espinha dorsal. Esta sessão descobriu e fechou mais 3, num total de 6
fixes:

- **Fix A** — `models.py`, constraint `mapping_strategy` não incluía
  `'manual'`. Corrigido. Confirmado nesta sessão que não há banco
  Postgres real ainda, então nenhum `ALTER TABLE` foi necessário.
- **Fix B** — mapeamento de coluna não distinguia planilha de estoque
  de vendas (`CAMPOS_OBRIGATORIOS` genérico, planilha de vendas nunca
  passava no gate). Corrigido: sinônimos, tipos esperados e campos
  obrigatórios/opcionais separados por domínio (`inventory`/`sales`)
  em 4 arquivos coordenados.
- **Fix C** — falta de `source_row_index` causava colisão silenciosa
  em SKU duplicado (bug real de categoria errada, identificado no
  T12). Corrigido com retrofit em 3 arquivos em sequência
  (`stock_item.py` → `low_turnover.py` → `priority_ranking.py`),
  `finding.py` confirmado compatível sem precisar de mudança.
- **Fix D** — auditoria final horizontal. Rodado um DataFrame sintético
  real através do pipeline completo (T09→T13), cobrindo 8 casos de
  borda (SKU duplicado, venda órfã, venda negativa, estoque zero,
  categoria `None`/vazia, sinal negativo no meio da string monetária,
  planilha de vendas sem coluna opcional de data). Todos passaram.
  **Achado real da auditoria**: SKU duplicado faz o total de vendas
  ser contado integralmente em cada linha física (limitação estrutural
  do dado de entrada, não bug de código) — isso motivou o Fix F.
- **Fix E** — não existia nenhum orquestrador conectando o upload
  (`routes/upload.py`) ao pipeline de ingestão (`reader.py` →
  `mapping_logger.py`/`mapping_gate.py` → `build_stock_items`).
  `upload.py` só salvava arquivos e criava `AnalysisRun`, nunca
  chamava nada do pipeline. Corrigido com um novo arquivo,
  `services/ingestion_pipeline.py`, que orquestra a leitura, o
  mapeamento, o gate, a renomeação de colunas (`source_column` →
  `target_field`, também ausente até então) e a chamada a
  `build_stock_items`. `routes/upload.py` atualizado para chamar esse
  pipeline. Bug real pego na primeira revisão: `SpreadsheetReadError`
  não estava sendo capturada, o que deixaria `AnalysisRun` travado em
  `status="processing"` para sempre em caso de arquivo corrompido —
  corrigido com try/except e `status="failed"` explícito.
- **Fix F** — SKU duplicado (achado do Fix D) agora é detectado e
  exposto: `BuildResult.duplicate_skus`, lista de
  `{"sku": ..., "source_row_indices": [...]}`, montada dentro do mesmo
  loop de `enumerate()` já existente em `build_stock_items` (sem
  segundo loop). Confirmado via execução real: SKU único não aparece
  na lista, SKU duplicado aparece com os índices corretos.
  **Nota de rodapé, não bloqueante**: se o SKU vier `None` em mais de
  uma linha (já inválido por outro motivo, vai para `errors`), essas
  linhas também aparecem em `duplicate_skus` com `sku=None` — efeito
  colateral menor, não é o alerta que o campo foi desenhado para dar,
  mas não quebra nada. Não corrigido, registrado para referência
  futura caso vire relevante.

---

## FASE 4 — TRATAMENTO DO RISCO DE ITEM ESTRATÉGICO (iniciada e fechada nesta sessão)

> Fase vem, no fluxo de fases do v1, **antes** da persistência
> (T19-T20) — por isso T14 é função pura em memória, operando sobre a
> lista de `Finding` que T13 produz, sem tocar em banco.

### ✅ T15 `domain/disclaimer.py` — FECHADA
`STANDARD_DISCLAIMER` (constante) + `get_disclaimer() -> str` (função
trivial, ponto de extensão futuro). Texto cobre: análise só considera
giro/valor imobilizado calculados a partir dos dados enviados, não
considera contexto estratégico (contratos, sazonalidade, fornecedor,
posicionamento), e menciona a opção de exclusão manual. Sem dependência
de outro módulo. Veio correto de primeira, sem correção necessária.

### ✅ T14 `domain/exclusion.py` — FECHADA (1 rodada de correção real)
`ExclusionReason` (Literal de vocabulário fixo, movido para
`domain/finding.py` como fonte única). `apply_exclusions(findings,
exclusion_requests) -> ExclusionResult` — recalcula
`total_financial_impact` (soma de `valor_imobilizado` dos não
excluídos) sem persistência. `finding_id` inexistente vai para
`invalid_finding_ids`, nunca falha silenciosamente. Exclusão é
idempotente (reason igual não gera nova cópia). Usa
`existing_finding.model_copy(update={...})` porque `Finding` é frozen.

**Bug real encontrado e corrigido**: a primeira versão do Copilot
importou `domain.finding.Finding` corretamente, mas escreveu a lógica
como se fosse `models.Finding` (a tabela do banco) — usou
`finding.financial_impact` (campo que só existe na tabela) em vez de
`finding.valor_imobilizado` (campo real do objeto de domínio), e leu
`existing_finding.excluded_by_user` antes desse campo existir no
objeto de domínio. Corrigido em duas frentes: (1) retrofit de
`excluded_by_user`/`excluded_reason` em `domain.finding.Finding`, com
default, para não quebrar `build_findings`; (2) troca de
`financial_impact` por `valor_imobilizado` em `exclusion.py`.
Confirmado com execução real (não só leitura): `Finding` sintético
excluído corretamente, total recalculado certo, `finding_id` inválido
capturado.

---

## PRÓXIMOS PASSOS (T16 em diante)

- **T16–T18b** — síntese IA (tradução de `Finding` em texto executivo,
  isolada do motor de cálculo). Detalhe completo em `txts/blueprint
  final.txt` (Fase 5): T16 = função pura
  `generate_executive_summary(findings)` recebendo só o array de
  `Finding` já calculado; T17 = prompt de tradução com restrição
  explícita (proibir a IA de alterar valores em R$, reordenar ranking
  ou sugerir ação diferente de `recommended_action`); T18 = geração via
  template Jinja2 determinístico para números críticos, IA só escreve
  parágrafo de contexto ao redor; T18b = validador pós-síntese
  (parseia o texto gerado, confere contra o array de `Finding`, se
  divergir descarta e usa versão padrão neutra).
- **T19–T20** — persistência (`analysis_runs` + `findings` +
  `column_mapping_log`; endpoint `GET /analysis/{id}` para reabrir
  análise sem reprocessar).
- **T21–T24** — frontend (considerar aqui: `orphan_sales` e
  `duplicate_skus` do T09, e `inconsistencias` de várias etapas, devem
  virar algum tipo de aviso visível pro CFO/COO, não só dado auditável
  enterrado no banco — decisão de produto ainda em aberto, não bloqueia
  nada agora. T15's `get_disclaimer()` também precisa aparecer na tela
  de resultado.)
- **T25–T27** — deploy e entrega ao primeiro cliente (fim da Onda 1).
- Ondas 2 e 3 só depois da Onda 1 validada com cliente real.

Candidato de paralelização (dentro da mesma sessão ou entre sessões,
avaliar quando chegar): **T19–T20 (persistência) pode começar em
paralelo com o início de T16-T18b (síntese)**, já que ambas dependem
só de T13/T14 estarem prontas (estão) e não têm dependência forte
entre si — mas T16-T18b tem menos detalhe de spec ainda lido a fundo
(ver `txts/blueprint final.txt`), então recomenda-se começar por elas
sequencialmente antes de considerar rodar em paralelo com T19-T20.

---

## INSTRUÇÃO PARA O PRÓXIMO CHAT

Você (Claude) está recebendo este documento porque a sessão anterior
chegou perto do limite de capacidade logo depois de fechar a espinha
dorsal (T01–T13) de verdade — 6 fixes estruturais resolvidos e
validados (A-F) — e de completar a Fase 4 inteira (T14-T15).

**O fundador vai enviar o projeto inteiro em .zip nesta próxima
mensagem.** Ao receber:
1. Extrair e ler `txts/blueprint final.txt` primeiro se qualquer
   detalhe de tarefa futura (T16+) não estiver claro neste documento —
   não inventar spec a partir de título de tarefa.
2. Conferir os arquivos reais do projeto contra o que este documento
   descreve como "fechado", antes de assumir que nada mudou entre
   sessões.
3. Perguntar ao fundador só o que **genuinamente** só ele sabe (dado de
   cliente real futuro, decisão comercial/posicionamento) — segue
   raro nesta fase. Toda decisão técnica de projeto continua sendo do
   Claude.
4. Escrever o prompt de T16 (síntese IA, isolamento da chamada), usando
   a regra de ferramenta: se depender de código real do projeto
   (`Finding`, etc.), é Copilot; se for função nova sem dependência
   forte de arquivo existente, pode ser DeepSeek, mas avaliar caso a
   caso.
5. Manter o comportamento: nunca aceitar resumo em bullets ou
   "testei/compilei" como prova de mudança de código, sempre exigir o
   arquivo completo, rodar código real em ambiente de execução sempre
   que possível (não só ler), revisar com rigor real, explicar o
   "porquê" de cada correção em termos concretos, manter tom direto sem
   elogio vazio. **Toda decisão de projeto é sua** — não perguntar ao
   fundador coisas que a lógica do blueprint já permite decidir.
   Tarefas verdadeiramente independentes podem ser geradas em paralelo
   na mesma sessão (decisão caso a caso); tarefas interdependentes
   continuam sequenciais com validação completa entre uma e outra.
