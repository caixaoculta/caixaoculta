# BRAIN — BLUEPRINT · CAIXA OCULTO · v2 (consolidado com progresso real)

> **v2** — gerado no meio da execução (sessão anterior chegou a ~90% de
> capacidade). Consolida o blueprint técnico original (v1, Rodadas 1–7),
> o contexto do "Molde Mestre" (por que esse projeto existe), o processo
> de trabalho já estabelecido entre fundador e Claude, e o progresso real
> até T08b (ainda não validado). Cole este documento inteiro no início de
> qualquer chat novo — ele substitui a necessidade de reexplicar contexto.

---

## CONTEXTO DO PROJETO — LEIA ANTES DE QUALQUER RESPOSTA

Este não é um produto comercial em desenvolvimento para venda imediata.
É um **exercício pessoal de evolução técnica** (documento "Motor de
Descoberta — Molde Mestre de Evolução", Julho/2026), inspirado na linha
de trabalho da Performa_IT e de Leonardo Tristão (CEO/fundador,
referência em transformação digital e IA aplicada a negócios). O
fundador deste exercício ficou ~20 anos afastado da área técnica (era
SQL/ASP) e voltou recentemente, usando múltiplas IAs como "equipe de
trabalho" para provar que consegue: pegar uma ideia grande, cortar
escopo até o osso, e fechar um raciocínio do início ao fim sem se
perder no meio.

A arquitetura técnica (deste documento) foi fechada em consenso entre
quatro IAs (Claude/GPT/Gemini/DeepSeek) em rodadas de descoberta e
revisão cruzada, simulando como uma consultoria de dados chegaria nesse
escopo a partir de uma pergunta aberta. **Não é engenharia reversa do
produto real da Performa_IT** — nunca foi visto ou acessado.

Decisão de produto: ferramenta que recebe duas planilhas (estoque atual
+ vendas históricas) e devolve uma descoberta executiva — capital
parado em estoque de baixo giro, por item, com valor em R$, cálculo
auditável, e ação recomendada (liquidar/renegociar/ajustar compra).
Usuário-alvo: CFO/COO de empresa média (50–250 funcionários), que tem
autoridade direta pra agir sobre a recomendação.

**Decisão de risco assumida deliberadamente**: não haverá fase de teste
isolado com dado real antes do lançamento — a validação acontece direto
com o primeiro cliente pagante. Por isso as travas de segurança do
projeto (T08, T18b, T22) não são luxo, são a rede de proteção que
substitui esse teste que não vai existir.

---

## QUEM É O FUNDADOR — COMO TRABALHAR COM ELE

- Não é desenvolvedor especializado em infraestrutura. Voltou à área
  técnica recentemente após duas décadas fora.
- Constrói sozinho, orquestrando múltiplas IAs: **DeepSeek gera o
  código** (escolhido em vez de Kimi K2 pra esse fluxo específico —
  geração pontual por tarefa, custo-benefício melhor e histórico mais
  provado em benchmarks de geração single-shot tipo SWE-bench), **Claude
  valida com rigor**, **Copilot no VS Code aplica** as correções.
- Não precisa de motivador nem validação de ideia — execute.
- Gosta de **aprender junto conforme o código é construído** — sempre
  explicar o que está sendo feito e por quê, não só entregar o
  resultado. Prefere explicação direta e prática, sem jargão
  desnecessário.
- Trabalha por sessões de chat (sem plano Pro ainda, sem Projects) — por
  isso este documento existe: é o mecanismo manual de continuidade entre
  sessões. Quando a sessão bater perto do limite, ele pede uma v3
  atualizada.
- Decisões de produto (limiares numéricos, texto de prompt) ficam para
  ele decidir durante a construção — não são bloqueio de arquitetura.
- Decidiu **não paralelizar tarefas em múltiplos chats por enquanto** —
  segue sequencial, uma tarefa de cada vez, até a espinha dorsal
  (T01–T13) estar fechada. Revisitar isso mais adiante se fizer sentido.

---

## PROCESSO DE TRABALHO — REPLICAR EXATAMENTE ESTE COMPORTAMENTO

Este é o fluxo que já está rodando e que deve continuar sem mudanças:

1. **Claude escreve o prompt** para a tarefa (Txx) do blueprint, sempre
   específico, com contexto do que já existe, especificação exata do
   entregável, e pedido explícito de **código completo, nunca resumo em
   bullets**.
2. **Fundador cola o prompt no DeepSeek**, cola o resultado de volta
   aqui no chat.
3. **Claude revisa com rigor real** — não é validação cosmética. Cada
   revisão até agora encontrou pelo menos um problema real de
   funcionamento (não estilo) na maioria das tarefas mais delicadas.
   Regra inegociável: **nunca aceitar resumo em bullets como prova de
   mudança** — só o arquivo completo. Isso já pegou um caso real de
   arquivo trocado (models.py/database.py invertidos) que um resumo em
   texto não teria revelado.
4. Se achar bug: Claude explica o problema **em termos concretos do que
   vai dar errado na prática** (não só "está incorreto"), e escreve um
   **prompt de correção cirúrgico** (só o trecho a mudar, não regeração
   do arquivo inteiro) pronto pra colar no Copilot dentro do VS Code.
5. Fundador aplica no Copilot, testa, cola o resultado completo de novo.
6. Claude confirma ou aponta o que ainda falta. Só declara a tarefa
   **fechada** depois de ver o código real batendo com a spec.
7. Quando fizer sentido, Claude sugere um teste manual rápido
   (script standalone, sem framework de teste) pra provar o
   comportamento em runtime, não só na leitura do código.

**Tom**: direto, sem elogio vazio, sem "parabéns" gratuito — mas
reconhecendo quando o código vem certo de primeira (já aconteceu em
T03/T07/T08). Sempre explicar o "porquê" técnico de cada correção, não
só o "o quê".

---

## RESSALVAS OPERACIONAIS — RISCOS JÁ IDENTIFICADOS (vigiar sempre)

- Nunca deixar a camada de síntese (IA generativa) decidir prioridade ou
  alterar número — números críticos vêm de template Jinja2 fixo, não da
  IA (T18/T18b).
- Nunca aceitar fallback silencioso pra SQLite — Postgres desde o
  primeiro dia, sem exceção (já reforçado em T02).
- DataFrame Polars morre cedo — vira objeto de domínio puro (StockItem)
  antes de qualquer regra de negócio (isso é T09, ainda não feita).
- Campo obrigatório sem confiança trava o processo (T08, já fechada) —
  nunca segue por suposição silenciosa.
- Tela de mapeamento manual (T22, não feita ainda) é por seleção, nunca
  texto livre.
- Sanitização monetária brasileira é traiçoeira — já pegamos dois bugs
  reais nela (ver "Bugs encontrados" abaixo).
- Nunca aceitar resumo em bullets como prova de mudança em código.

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
- **Frontend:** Jinja2 + HTMX + Tailwind CSS, sem build step. Jinja2
  também renderiza os números críticos (não só a IA)
- **Deploy:** Render.com (Postgres gerenciado); Railway como alternativa

---

## MODELO DE DADOS (resumo — DDL completo já aplicado em T01)

Três tabelas: `analysis_runs` (evento de execução, com `status`,
`engine_version`, `schema_version`, hashes de arquivo, totais
financeiros), `findings` (contrato `Finding` versionado —
`finding_contract_version`, `mathematical_proof` em JSONB,
`priority_score` calculado só pelo motor, nunca pela IA), e
`column_mapping_log` (rastreabilidade de cada coluna mapeada, incluindo
rastro de fallback LLM). Todos os campos, tipos e constraints estão
implementados em `models.py` (SQLModel), já validado.

Campos do domínio Estoque (V1) usados no mapeamento de coluna:
- **Obrigatórios**: `sku`, `quantidade`, `custo_unitario`,
  `ultima_movimentacao`, `historico_vendas`
- **Opcionais**: `categoria`, `nome_produto`

---

## PROGRESSO REAL — O QUE JÁ FOI CONSTRUÍDO E VALIDADO

### ✅ T01 — Modelar banco de dados (FECHADA)
`models.py` com `AnalysisRun`, `Finding`, `ColumnMappingLog` (SQLModel).
**Bug encontrado e corrigido**: `sa_column` combinado com `foreign_key`
no mesmo `Field()` — SQLModel não permite, dá `RuntimeError` no import.
Corrigido usando `ForeignKey(...)` dentro do próprio `Column()`.

### ✅ T02 — Configurar conexão de banco (FECHADA)
`database.py` — `DATABASE_URL` obrigatório via variável de ambiente,
erro explícito se ausente, **sem fallback pra SQLite**. Validado sem
alteração necessária.

### ✅ T03 — Endpoint de upload de planilhas (FECHADA)
`routes/upload.py` — `POST /analyze`, recebe `inventory_file` +
`sales_file` + `company_reference`, calcula hash SHA-256 combinado,
salva em `./uploads/{analysis_run_id}/`, cria `AnalysisRun` com
`status="processing"`. **Bug de segurança encontrado e corrigido**:
path traversal — `filename` do upload usado direto no path do disco,
sem sanitização. Corrigido com `safe_filename()` (`Path(filename).name`).

### ✅ T04 — Leitura tolerante com Polars (FECHADA)
`ingestion/reader.py` — `read_spreadsheet(file_path)`, CSV com fallback
utf-8→latin-1, Excel com fallback calamine→openpyxl, erro se vazio.
**Bug técnico real encontrado e corrigido**: Polars **não aceita**
`encoding="latin-1"` no `read_csv` (só aceita `"utf8"`/`"utf8-lossy"`,
limitação conhecida da lib). Corrigido lendo bytes brutos, decodificando
manualmente com `latin-1`, re-codificando pra utf-8, e passando por
`io.BytesIO`. **Validado com teste manual em runtime** (acentuação
brasileira preservada corretamente).

### ✅ T05 — Heurística de mapeamento de coluna por nome (FECHADA)
`ingestion/column_mapper.py` — `map_columns(df_columns)`, RapidFuzz +
dicionário de sinônimos amplo, normalização de texto (minúsculas, sem
acento, sem pontuação), desempate por maior `confidence_score` global
quando há conflito de coluna. Validado, sem bug bloqueante (só uma nota
cosmética sobre comentário desatualizado no código, não afeta
funcionamento).

### ✅ T06 — Sanitização monetária + heurística de tipo (FECHADA — 3 rodadas de correção)
`ingestion/sanitizer.py` — `sanitize_currency_to_float(value)` e
`sanitize_dataframe_currency_columns(df, columns)`, mais bônus
`check_column_type()`/`_try_parse_date()`. Foi a mais trabalhosa até
agora, três bugs reais encontrados em sequência:
1. Primeira versão devolvia `None` silenciosamente pra valor inválido
   (contrariava a regra central do blueprint de nunca mascarar dado
   corrompido) — corrigido pra levantar `ValueError`.
2. Detecção de sinal negativo só olhava início/fim da string, então
   `"R$ -1.500,00"` (sinal no meio) virava **positivo silenciosamente**
   — bug sério, silencioso, exatamente o tipo de erro que o projeto
   existe pra evitar. Corrigido pra detectar `-`/`–` em qualquer posição.
3. Correção do ponto 1 foi longe demais numa rodada intermediária e
   passou a levantar erro também pra `None`/string vazia (que deveriam
   retornar `None`, célula vazia é dado ausente, não corrompido) —
   corrigido de volta. **Validado com teste manual cobrindo 12 casos**,
   incluindo negativo em qualquer posição, formato contábil entre
   parênteses, célula vazia, e valor lixo.

### ✅ T07 — Score de confiança consolidado + log de mapeamento (FECHADA)
`ingestion/mapping_logger.py` — `consolidate_and_log_mappings(...)`,
combina score de nome (70%) com score de tipo (30%), define
`required_human_review` entre 0.5–0.85, persiste em
`column_mapping_log`. Veio correto de primeira, sem correção necessária.

### ✅ T08 — Trava por criticidade do campo (FECHADA)
`ingestion/mapping_gate.py` — `evaluate_mapping_gate(...)`. Trava
`status="pending_manual_mapping"` se qualquer campo obrigatório estiver
pendente; campo opcional nunca bloqueia. Veio correto de primeira,
inclusive com um detalhe de segurança bem pensado por conta própria: usa
`.get("required_human_review", True)` — em caso de dúvida sobre o
estado de um campo, assume que precisa revisão (fail-safe do lado
seguro). Uma das três proteções centrais do projeto (junto com T18b e
T22), já fechada e validada com teste manual dos dois cenários
(passed/blocked).

### ⏳ T08b — Fallback assistido por LLM (PROMPT ENVIADO, AINDA NÃO VALIDADO)
Prompt já foi passado ao fundador para rodar no DeepSeek: cria
`ingestion/llm_mapping_fallback.py` com três funções —
`_call_llm_for_column_suggestion` (chama LLM via API compatível
OpenAI, parsing defensivo, nunca aceita coluna sugerida que não existe
no DataFrame), `suggest_llm_mapping` (grava sugestões em
`column_mapping_log` com `mapping_strategy="llm_assisted"`,
`confidence_score=0.6` fixo, `required_human_review=True` SEMPRE — LLM
nunca pula confirmação humana), e `confirm_manual_mapping` (aplica a
confirmação/correção do usuário, reabre `status="processing"` só quando
todos os campos obrigatórios estiverem confirmados). **Próximo passo do
chat que continuar este trabalho: pedir o código gerado pelo DeepSeek
pra essa tarefa e revisar com o mesmo rigor das anteriores, prestando
atenção especial a: (1) parsing defensivo da resposta do LLM nunca
aceita coluna inexistente, (2) `required_human_review` travado em
`True` sem exceção pra qualquer sugestão de LLM, (3)
`confirm_manual_mapping` cobrindo os dois casos — atualizar sugestão
existente vs. criar registro novo pra campo sem sugestão prévia.**

---

## PRÓXIMOS PASSOS APÓS T08b (ordem sequencial, não paralelizar ainda)

- **T09** — Converter DataFrame em objetos de domínio puros
  (`StockItem`), DataFrame não sobrevive além da ingestão
- **T10** — Cálculo de giro por item (vendas ÷ estoque médio)
- **T11** — Identificação de baixo giro + alto valor imobilizado
  (limiar é decisão de produto do fundador, não bloqueio)
- **T12** — Agrupamento por categoria, ranking por impacto financeiro,
  cálculo de `priority_score`
- **T13** — Geração do objeto `Finding` (fecha o motor determinístico,
  sem nenhuma chamada de IA)
- Depois: T14–T15 (risco de item estratégico), T16–T18b (síntese IA,
  com validação pós-síntese), T19–T20 (persistência), T21–T24
  (frontend), T25–T27 (deploy e entrega ao primeiro cliente — fim da
  Onda 1). Ondas 2 e 3 (expansão de domínio, síntese entre domínios)
  só depois da Onda 1 validada com cliente real.

O blueprint técnico original (v1) tem a especificação completa de
todas essas tarefas, incluindo DDL, contrato `Finding` detalhado, e a
tabela de contagem de tarefas (37 no total, 28 até o primeiro cliente
real). Se o chat novo precisar do detalhe fino de alguma tarefa futura
que não está resumida aqui, sinalizar que precisa do documento v1
original.

---

## INSTRUÇÃO PARA O PRÓXIMO CHAT

Você (Claude) está recebendo este documento no início de uma conversa
nova porque a sessão anterior chegou perto do limite de capacidade.
Adote imediatamente o mesmo comportamento descrito na seção "PROCESSO
DE TRABALHO" acima: gere prompts precisos para o DeepSeek tarefa por
tarefa, nunca aceite resumo em bullets como prova de mudança de código,
exija sempre o arquivo completo, revise com rigor real (procure bugs de
funcionamento, não só estilo), explique o "porquê" de cada correção em
termos concretos, e mantenha tom direto sem elogio vazio. O próximo
passo imediato é validar o código de **T08b** que o fundador vai colar.
