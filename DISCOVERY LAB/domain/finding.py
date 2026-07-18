"""
domain/finding.py

Última etapa do motor determinístico do projeto "Caixa Oculto".
Gera objetos Finding imutáveis que representam achados de baixo giro
com total rastreabilidade, prova matemática e recomendação de ação.

Ajustes retroativos necessários (documentados, não implementados aqui):
    1. domain/stock_item.py: StockItem deve incluir o campo
       source_row_index: int, propagado desde a leitura da planilha
       original em build_stock_items. Esse campo garante que duas
       linhas distintas com o mesmo SKU nunca sejam confundidas.
    2. domain/priority_ranking.py: RankedCandidate (TypedDict) deve
       incluir source_row_index: int, preenchido a partir do
       CandidateInfo ou do StockItem correspondente durante a
       construção do ranking. Isso permite o pareamento exato com
       o registro de origem.

Importante:
    - Nenhuma IA generativa é invocada aqui.
    - Números e fórmulas são estritamente determinísticos e auditáveis.
    - O contrato Finding (versionado) é a interface final com a camada
      de síntese (T16+), que nunca deve alterar seus campos numéricos.
"""

from typing import Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, ValidationError

ExclusionReason = Literal[
    "item_estrategico",
    "contrato_minimo",
    "reposicao_sazonal",
    "outro",
]

# Ajuste retroativo: RankedCandidate agora deve ter source_row_index.
# Usamos import com ressalva; em runtime, espera-se que o TypedDict
# já contenha a chave.
from domain.priority_ranking import RankedCandidate
from domain.stock_item import StockItem


def generate_finding_id(sku: str, row_index: int) -> str:
    """
    Gera um identificador único e determinístico para um registro
    de estoque, combinando SKU e índice da linha original.

    Formato: f"{sku}__row{row_index}"
    Exemplo: "PROD001__row5"

    Esse ID garante rastreabilidade mesmo quando há duplicatas de SKU
    na planilha de origem.
    """
    return f"{sku}__row{row_index}"


class Finding(BaseModel):
    """
    Representa um achado de baixo giro completamente rastreável.

    Todos os campos são imutáveis e versionados desde a origem.
    finding_contract_version permite evolução controlada do schema.
    """

    model_config = ConfigDict(frozen=True)

    finding_contract_version: str = "1.0"
    finding_id: str
    sku: str
    source_row_index: int
    nome_produto: Optional[str]
    categoria: str
    quantidade_estoque: int
    custo_unitario: float
    valor_imobilizado: float
    giro: float
    giro_threshold_aplicado: float
    valor_imobilizado_threshold_aplicado: float
    priority_score: float
    mathematical_proof: Dict[str, object]
    acao_recomendada: Literal["liquidar", "renegociar", "ajustar_compra"]
    excluded_by_user: bool = False
    excluded_reason: Optional[ExclusionReason] = None


def _determinar_acao(
    giro: float,
    priority_score: float,
    todas_prioridades: List[float],
) -> Literal["liquidar", "renegociar", "ajustar_compra"]:
    """
    Heurística determinística de recomendação de ação.

    Regra exata (documentada, ajustável):
        - liquidar: giro == 0.0 (estoque absolutamente parado).
        - renegociar: giro > 0 e priority_score >= mediana de todos os
          priority_scores dos candidatos no escopo.
        - ajustar_compra: demais casos (giro > 0 mas prioridade abaixo
          da mediana).

    Se a lista de prioridades estiver vazia (nenhum candidato válido),
    a ação padrão será "ajustar_compra".

    A mediana reflete o ponto de corte entre alta e baixa prioridade
    dentro do próprio universo de análise, tornando a recomendação
    relativa e sensível ao contexto sem depender de limiares fixos.
    """
    if giro == 0.0:
        return "liquidar"
    if not todas_prioridades:
        # Fallback seguro: sem referência, assume ajuste de compras.
        return "ajustar_compra"
    # Cálculo da mediana
    ordenado = sorted(todas_prioridades)
    n = len(ordenado)
    if n % 2 == 1:
        mediana = ordenado[n // 2]
    else:
        mediana = (ordenado[n // 2 - 1] + ordenado[n // 2]) / 2.0
    if priority_score >= mediana:
        return "renegociar"
    return "ajustar_compra"


def build_findings(
    ranking_por_categoria: Dict[str, List[RankedCandidate]],
    items: List[StockItem],
) -> Dict[str, object]:
    """
    Constrói objetos Finding a partir do ranking por categoria e dos
    itens de estoque originais.

    O pareamento entre RankedCandidate e StockItem é feito pela chave
    composta (sku, source_row_index). Qualquer inconsistência é
    registrada sem interromper o processamento dos demais.

    Para cada Finding, é gerado um mathematical_proof autocontido,
    permitindo auditoria completa sem depender de código externo.

    Args:
        ranking_por_categoria: dicionário categoria -> lista de
            RankedCandidate (cada um com source_row_index).
        items: lista completa de StockItem (com source_row_index).

    Returns:
        dict com:
            - findings: List[Finding] (validados com sucesso)
            - inconsistencias: List[dict] (erros de pareamento ou validação)
    """
    # Índice de items por (sku, source_row_index)
    indice_items: Dict[Tuple[str, int], StockItem] = {}
    chaves_duplicadas: List[Dict[str, object]] = []
    for item in items:
        chave = (item.sku, item.source_row_index)
        if chave in indice_items:
            # Duplicata de (sku, source_row_index): isso indica quebra
            # de contrato em etapa anterior do pipeline — cada linha
            # física da planilha deveria ter um source_row_index único.
            # Nunca sobrescrever silenciosamente; registrar como
            # inconsistência visível, mesmo que o processamento
            # continue usando a última ocorrência encontrada.
            chaves_duplicadas.append({
                "sku": item.sku,
                "source_row_index": item.source_row_index,
                "mensagem": (
                    "Chave (sku, source_row_index) duplicada em items — "
                    "quebra de contrato de unicidade de linha física."
                ),
            })
        indice_items[chave] = item

    findings: List[Finding] = []
    inconsistencias: List[Dict[str, object]] = list(chaves_duplicadas)

    # Coleta todas as prioridades válidas para a heurística de ação
    todas_prioridades: List[float] = []
    for candidatos in ranking_por_categoria.values():
        for cand in candidatos:
            todas_prioridades.append(cand["priority_score"])

    for categoria, candidatos in ranking_por_categoria.items():
        for cand in candidatos:
            sku = cand["sku"]
            row_idx = cand.get("source_row_index")
            if row_idx is None:
                inconsistencias.append({
                    "sku": sku,
                    "mensagem": "RankedCandidate sem source_row_index (ajuste retroativo pendente?)",
                })
                continue

            chave = (sku, row_idx)
            item = indice_items.get(chave)
            if item is None:
                inconsistencias.append({
                    "sku": sku,
                    "source_row_index": row_idx,
                    "mensagem": "Nenhum StockItem correspondente encontrado para o par (sku, row_index).",
                })
                continue

            # Reconstitui fórmula do giro e valores brutos
            total_vendido = sum(
                venda["quantidade_vendida"] for venda in item.historico_vendas
            )
            estoque_atual = item.quantidade
            if estoque_atual == 0:
                # Não deveria ocorrer em candidatos de baixo giro (giro seria None),
                # mas por segurança tratamos.
                formula_giro = "Não calculável: estoque atual é 0."
            else:
                formula_giro = (
                    f"total_vendido / estoque_atual = "
                    f"{total_vendido} / {estoque_atual} = {cand['giro']}"
                )

            mathematical_proof = {
                "formula_giro": formula_giro,
                "formula_priority_score": cand["formula_aplicada"],
                "total_vendido": total_vendido,
                "estoque_atual": estoque_atual,
                "giro": cand["giro"],
                "valor_imobilizado": cand["valor_imobilizado"],
                "giro_threshold_aplicado": cand["giro_threshold_aplicado"],
                "valor_imobilizado_threshold_aplicado": cand[
                    "valor_imobilizado_threshold_aplicado"
                ],
                "priority_score": cand["priority_score"],
            }

            acao = _determinar_acao(
                giro=cand["giro"],
                priority_score=cand["priority_score"],
                todas_prioridades=todas_prioridades,
            )

            try:
                finding = Finding(
                    finding_id=generate_finding_id(sku, row_idx),
                    sku=sku,
                    source_row_index=row_idx,
                    nome_produto=item.nome_produto,
                    categoria=categoria,  # já resolvida (ex.: "Sem categoria")
                    quantidade_estoque=item.quantidade,
                    custo_unitario=item.custo_unitario,
                    valor_imobilizado=cand["valor_imobilizado"],
                    giro=cand["giro"],
                    giro_threshold_aplicado=cand["giro_threshold_aplicado"],
                    valor_imobilizado_threshold_aplicado=cand[
                        "valor_imobilizado_threshold_aplicado"
                    ],
                    priority_score=cand["priority_score"],
                    mathematical_proof=mathematical_proof,
                    acao_recomendada=acao,
                )
                findings.append(finding)
            except ValidationError as e:
                inconsistencias.append({
                    "sku": sku,
                    "source_row_index": row_idx,
                    "mensagem": f"Erro de validação ao criar Finding: {e}",
                })
            except Exception as e:
                inconsistencias.append({
                    "sku": sku,
                    "source_row_index": row_idx,
                    "mensagem": f"Erro inesperado: {e}",
                })

    return {
        "findings": findings,
        "inconsistencias": inconsistencias,
    }
