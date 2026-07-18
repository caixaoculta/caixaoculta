"""
domain/priority_ranking.py

Cálculo de priority_score e organização de ranking por categoria para
candidatos a baixo giro no projeto "Caixa Oculto".

Regras:
    - priority_score é calculado EXCLUSIVAMENTE a partir de números
auditáveis (valor_imobilizado e giro, já validados em etapas
anteriores). Nenhuma IA generativa ou julgamento qualitativo
intervém aqui (regra central do motor determinístico).
    - Categoria = None ou vazia após strip → grupo "Sem categoria".
      Esses itens nunca são descartados nem misturados com categorias
reais.
    - Erros de cálculo de priority_score são tratados por item, nunca
interrompem o fluxo dos demais.
"""

from typing import Dict, List, Optional, Tuple, TypedDict

from domain.low_turnover import CandidateInfo
from domain.stock_item import StockItem


class PriorityScoreResult(TypedDict):
    """Resultado do cálculo de priority_score para um candidato."""

    sku: str
    priority_score: Optional[float]
    formula_aplicada: str
    calculavel: bool


class RankedCandidate(TypedDict):
    """Um candidato com priority_score calculado, pronto para ranking."""

    sku: str
    source_row_index: int
    priority_score: float
    formula_aplicada: str
    giro: float
    valor_imobilizado: float
    giro_threshold_aplicado: float
    valor_imobilizado_threshold_aplicado: float


class NaoCalculavelItem(TypedDict):
    """Candidato cujo priority_score não pôde ser calculado."""

    sku: str
    motivo: str
    valor_imobilizado: float
    giro: float
    giro_threshold_aplicado: float


class InconsistenciaItem(TypedDict):
    """SKU em candidatos sem correspondência na lista de StockItem."""

    sku: str
    mensagem: str


class CategoryRankingResult(TypedDict):
    """
    Estrutura completa do ranking por categoria.

    Campos:
        ranking_por_categoria: dicionário onde cada chave é uma string de
            categoria (ou "Sem categoria") e o valor é uma lista de
            RankedCandidate ordenada por priority_score decrescente.
        nao_calculaveis: candidatos cujo priority_score não pôde ser
            calculado (ex: divisão por zero).
        inconsistencias: candidatos cujo SKU não foi encontrado em items.
    """

    ranking_por_categoria: Dict[str, List[RankedCandidate]]
    nao_calculaveis: List[NaoCalculavelItem]
    inconsistencias: List[InconsistenciaItem]


def calculate_priority_score(candidate: CandidateInfo) -> PriorityScoreResult:
    """
    Calcula o priority_score de um candidato a baixo giro.

    Fórmula:
        priority_score = valor_imobilizado * (1 - giro / giro_threshold_aplicado)

    Racional (documentado):
        - Quanto maior o valor imobilizado, maior o impacto financeiro.
        - Quanto mais próximo de zero o giro (giro=0 → fator 1.0),
          maior o score. Giro próximo do limiar reduz o fator.
        - Como apenas candidatos que já passaram pelo filtro de baixo
          giro (giro < giro_threshold_aplicado) chegam aqui, o fator
          (1 - giro/giro_threshold_aplicado) é sempre positivo em (0,1].
          Ainda assim, tratamos defensivamente casos de quebra de contrato
          (giro >= threshold ou threshold == 0).

    Args:
        candidate: CandidateInfo com sku, giro, valor_imobilizado,
                   giro_threshold_aplicado, valor_imobilizado_threshold_aplicado.

    Returns:
        PriorityScoreResult com:
            - priority_score: float ou None se não calculável
            - formula_aplicada: string descrevendo exatamente o cálculo
              ou o motivo da impossibilidade
            - calculavel: bool
    """
    giro = candidate["giro"]
    valor = candidate["valor_imobilizado"]
    threshold = candidate["giro_threshold_aplicado"]
    sku = candidate["sku"]

    # Validação defensiva: threshold zero (divisão por zero)
    if threshold == 0:
        return PriorityScoreResult(
            sku=sku,
            priority_score=None,
            formula_aplicada=(
                "Não calculável: giro_threshold_aplicado é 0 "
                "(divisão por zero na fórmula valor_imobilizado * "
                "(1 - giro/giro_threshold_aplicado))"
            ),
            calculavel=False,
        )

    # Validação defensiva: giro >= threshold (quebra de contrato de T11)
    if giro >= threshold:
        return PriorityScoreResult(
            sku=sku,
            priority_score=None,
            formula_aplicada=(
                f"Não calculável: giro ({giro}) não é menor que "
                f"giro_threshold_aplicado ({threshold}). "
                f"O item não deveria estar na lista de candidatos."
            ),
            calculavel=False,
        )

    # Caminho normal
    fator = 1.0 - (giro / threshold)
    priority = valor * fator
    return PriorityScoreResult(
        sku=sku,
        priority_score=priority,
        formula_aplicada=(
            f"valor_imobilizado * (1 - giro / giro_threshold_aplicado) = "
            f"{valor} * (1 - {giro}/{threshold}) = {priority}"
        ),
        calculavel=True,
    )


def rank_candidates_by_category(
    candidates: List[CandidateInfo],
    items: List[StockItem],
) -> CategoryRankingResult:
    """
    Calcula priority_score para cada candidato, agrupa por categoria e
    ordena (decrescente por score) dentro de cada categoria.

    O pareamento entre candidates e a categoria do StockItem é feito pela
    chave composta (sku, source_row_index) via dicionário (imutável,
    seguro). Se a chave não for encontrada em items, gera inconsistência
    registrada, sem interromper os demais.

    Regras de agrupamento:
        - categoria é obtida de StockItem.categoria
        - None ou string vazia após strip → grupo "Sem categoria"
        - Demais categorias agrupam normalmente.

    Dentro de cada categoria, apenas itens com calculavel=True (score
    válido) entram no ranking. Itens com calculavel=False vão para a
    lista nao_calculaveis.

    Args:
        candidates: lista de CandidateInfo (de low_turnover.identify_low_turnover_items).
        items: lista completa de StockItem (de domain/stock_item).

    Returns:
        CategoryRankingResult com as listas organizadas.
    """
    # Indexa items por (sku, source_row_index)
    items_by_key: Dict[Tuple[str, int], StockItem] = {
        (item.sku, item.source_row_index): item for item in items
    }

    ranking: Dict[str, List[RankedCandidate]] = {}
    nao_calculaveis: List[NaoCalculavelItem] = []
    inconsistencias: List[InconsistenciaItem] = []

    for candidate in candidates:
        sku = candidate["sku"]
        source_row_index = candidate["source_row_index"]
        key = (sku, source_row_index)

        # Verifica consistência
        if key not in items_by_key:
            inconsistencias.append(
                InconsistenciaItem(
                    sku=sku,
                    mensagem=(
                        "Chave (sku, source_row_index) ausente na lista de StockItem."
                    ),
                )
            )
            continue

        stock_item = items_by_key[key]
        # Determina a categoria efetiva
        categoria_raw = stock_item.categoria
        if categoria_raw is None or categoria_raw.strip() == "":
            categoria = "Sem categoria"
        else:
            categoria = categoria_raw.strip()

        # Calcula priority_score
        score_result = calculate_priority_score(candidate)

        if not score_result["calculavel"]:
            nao_calculaveis.append(
                NaoCalculavelItem(
                    sku=sku,
                    motivo=score_result["formula_aplicada"],
                    valor_imobilizado=candidate["valor_imobilizado"],
                    giro=candidate["giro"],
                    giro_threshold_aplicado=candidate["giro_threshold_aplicado"],
                )
            )
            continue

        # Item calculável: constrói entrada de ranking
        ranked = RankedCandidate(
            sku=sku,
            source_row_index=source_row_index,
            priority_score=score_result["priority_score"],  # type: ignore[arg-type]  # sabemos que não é None
            formula_aplicada=score_result["formula_aplicada"],
            giro=candidate["giro"],
            valor_imobilizado=candidate["valor_imobilizado"],
            giro_threshold_aplicado=candidate["giro_threshold_aplicado"],
            valor_imobilizado_threshold_aplicado=candidate[
                "valor_imobilizado_threshold_aplicado"
            ],
        )

        ranking.setdefault(categoria, []).append(ranked)

    # Ordena cada categoria por priority_score decrescente
    for cat in ranking:
        ranking[cat].sort(key=lambda x: x["priority_score"], reverse=True)

    return CategoryRankingResult(
        ranking_por_categoria=ranking,
        nao_calculaveis=nao_calculaveis,
        inconsistencias=inconsistencias,
    )
