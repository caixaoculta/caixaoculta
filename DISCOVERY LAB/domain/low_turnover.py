"""
domain/low_turnover.py

Identificação de itens com baixo giro no projeto "Caixa Oculto".
A classificação utiliza os resultados de giro calculados por domain/turnover.py
e os dados de estoque dos StockItems.

Limiares parametrizáveis com defaults razoáveis:
    - giro_threshold: float = 1.0 (giro abaixo disso é considerado baixo)
    - valor_imobilizado_threshold: float = 1000.0 (valor em R$ acima do qual
      o item é financeiramente relevante)

Esses limiares são parâmetros (não constantes fixas) porque o conceito de
"baixo giro" e "imobilizado significativo" varia por setor e por cliente.
O produto sai de fábrica com defaults comunicáveis, mas o ajuste é trivial
sem modificar código.

Importante: itens cujo giro não pôde ser calculado (calculavel=False) são
classificados separadamente como 'nao_calculaveis', NUNCA como baixo giro
ou giro normal. Essa separação é essencial para auditoria e para evitar
decisões silenciosas baseadas em dados ausentes/inválidos.

Esta tarefa apenas classifica os itens nos grupos:
    - candidatos a baixo giro (giro < limiar E valor imobilizado >= limiar)
    - nao_calculaveis
    - giro_normal
    - inconsistências (SKU sem resultado de giro)
NÃO calcula prioridades, rankings ou ações (responsabilidade de T12+).
"""

from typing import Dict, List, Optional, TypedDict

from domain.stock_item import StockItem
from domain.turnover import TurnoverResult


class CandidateInfo(TypedDict):
    """Estrutura de um candidato a baixo giro."""
    sku: str
    source_row_index: int
    giro: float
    valor_imobilizado: float
    giro_threshold_aplicado: float
    valor_imobilizado_threshold_aplicado: float


class NaoCalculavelInfo(TypedDict):
    """Estrutura de um item com giro não calculável."""
    sku: str
    motivo_nao_calculavel: str
    valor_imobilizado: float


class GiroNormalInfo(TypedDict):
    """Estrutura de um item com giro normal (calculável, mas fora dos critérios)."""
    sku: str
    giro: float
    valor_imobilizado: float
    motivo_exclusao: str


class InconsistenciaInfo(TypedDict):
    """Estrutura para itens sem TurnoverResult correspondente."""
    sku: str
    mensagem: str


class LowTurnoverGroups(TypedDict):
    """
    Resultado da classificação.

    Campos:
        candidatos: itens que atendem simultaneamente aos dois critérios de baixo giro.
        nao_calculaveis: itens cujo giro não pôde ser calculado (ex: estoque zero).
        giro_normal: itens com giro calculável mas que não se enquadram como baixo giro.
        inconsistencias: itens que não possuem TurnoverResult correspondente.
    """
    candidatos: List[CandidateInfo]
    nao_calculaveis: List[NaoCalculavelInfo]
    giro_normal: List[GiroNormalInfo]
    inconsistencias: List[InconsistenciaInfo]


def identify_low_turnover_items(
    items: List[StockItem],
    turnover_results: List[TurnoverResult],
    giro_threshold: float = 1.0,
    valor_imobilizado_threshold: float = 1000.0,
) -> LowTurnoverGroups:
    """
    Classifica itens de estoque com base no giro e valor imobilizado.

    O pareamento entre items e turnover_results é feito explicitamente
    por posição, sem depender de ordenação implícita.

    Critérios de classificação:
        - candidato: giro NÃO é None, giro < giro_threshold
                     E (quantidade * custo_unitario) >= valor_imobilizado_threshold
        - nao_calculavel: TurnoverResult.calculavel == False
        - giro_normal: calculavel == True mas não atendem aos critérios acima
        - inconsistencia: item sem TurnoverResult correspondente

    Args:
        items: lista de objetos StockItem imutáveis.
        turnover_results: lista de TurnoverResult correspondentes
            (deve conter um resultado por SKU; SKUs ausentes geram inconsistência).
        giro_threshold: limiar de giro abaixo do qual é considerado baixo.
        valor_imobilizado_threshold: limiar de valor imobilizado (R$) acima
            do qual o item é considerado financeiramente relevante.

    Returns:
        Dicionário LowTurnoverGroups com as quatro listas de classificação.
    """
    # Pareamento POSICIONAL, não por SKU. turnover_results é sempre
    # gerado a partir de items via calculate_turnover_batch (mesma
    # ordem, um resultado por item), então indexar por SKU seria
    # perigoso: se o estoque tiver SKU duplicado (dado real de
    # cliente pode ter isso), um dicionário {sku: resultado} colide
    # silenciosamente e um item duplicado rouba o giro do outro. O
    # SKU é usado aqui só como checagem de consistência, não como
    # chave de busca.
    candidatos: List[CandidateInfo] = []
    nao_calculaveis: List[NaoCalculavelInfo] = []
    giro_normal: List[GiroNormalInfo] = []
    inconsistencias: List[InconsistenciaInfo] = []

    if len(items) != len(turnover_results):
        # Quebra de contrato entre as duas listas: não dá pra parear
        # com segurança item a item. Reporta todos como inconsistência
        # em vez de arriscar pareamento errado.
        for item in items:
            inconsistencias.append(
                InconsistenciaInfo(
                    sku=item.sku,
                    mensagem=(
                        "Quantidade de items e turnover_results não bate "
                        f"({len(items)} vs {len(turnover_results)}) — "
                        "pareamento posicional não é seguro."
                    ),
                )
            )
        return LowTurnoverGroups(
            candidatos=candidatos,
            nao_calculaveis=nao_calculaveis,
            giro_normal=giro_normal,
            inconsistencias=inconsistencias,
        )

    for item, result in zip(items, turnover_results):
        sku = item.sku
        valor_imobilizado = item.quantidade * item.custo_unitario

        if result["sku"] != sku:
            # Ordem das duas listas divergiu em algum ponto anterior
            # do pipeline — sinal de inconsistência real, não deve ser
            # ignorado nem pareado às cegas.
            inconsistencias.append(
                InconsistenciaInfo(
                    sku=sku,
                    mensagem=(
                        f"SKU na posição não corresponde: esperado '{sku}', "
                        f"turnover_results trouxe '{result['sku']}'."
                    ),
                )
            )
            continue

        if not result["calculavel"]:
            # Giro não calculável -> grupo separado
            motivo = result.get("motivo_nao_calculavel", "Motivo não especificado")
            nao_calculaveis.append(
                NaoCalculavelInfo(
                    sku=sku,
                    motivo_nao_calculavel=motivo,
                    valor_imobilizado=valor_imobilizado,
                )
            )
            continue

        # Aqui calculavel é True e giro é float (não None)
        giro = result["giro"]
        # Checagem explícita (não usar assert: é removido silenciosamente
        # se o interpretador rodar com a flag -O, o que tornaria essa
        # proteção inexistente em produção sem nenhum aviso).
        if giro is None:
            inconsistencias.append(
                InconsistenciaInfo(
                    sku=sku,
                    mensagem=(
                        "Contrato violado: calculavel=True mas giro é None "
                        "(erro em domain/turnover.py, não deveria acontecer)."
                    ),
                )
            )
            continue

        # Avalia critérios de baixo giro
        giro_baixo = giro < giro_threshold
        valor_alto = valor_imobilizado >= valor_imobilizado_threshold

        if giro_baixo and valor_alto:
            candidatos.append(
                CandidateInfo(
                    sku=sku,
                    source_row_index=item.source_row_index,
                    giro=giro,
                    valor_imobilizado=valor_imobilizado,
                    giro_threshold_aplicado=giro_threshold,
                    valor_imobilizado_threshold_aplicado=valor_imobilizado_threshold,
                )
            )
        else:
            # Determina o motivo específico da exclusão
            if not giro_baixo:
                motivo = f"giro ({giro}) acima ou igual ao limiar ({giro_threshold})"
            else:  # giro_baixo é True mas valor_alto é False
                motivo = f"valor imobilizado ({valor_imobilizado}) abaixo do limiar ({valor_imobilizado_threshold})"
            giro_normal.append(
                GiroNormalInfo(
                    sku=sku,
                    giro=giro,
                    valor_imobilizado=valor_imobilizado,
                    motivo_exclusao=motivo,
                )
            )

    return LowTurnoverGroups(
        candidatos=candidatos,
        nao_calculaveis=nao_calculaveis,
        giro_normal=giro_normal,
        inconsistencias=inconsistencias,
    )
