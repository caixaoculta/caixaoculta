"""
domain/turnover.py

Cálculo de giro de estoque dos itens do domínio "Caixa Oculto".
Baseia-se exclusivamente em StockItem (imutável) e na fórmula definida pelo
projeto: giro = total_vendido / estoque_atual.

Decisão de fórmula:
    - Utiliza apenas o estoque atual (foto única) porque não há série histórica
      de níveis de estoque. Qualquer "estoque médio" exigiria inferência
      a partir de premissas não verificáveis, o que viola a regra do projeto
      de nunca calcular números críticos baseados em suposições silenciosas.
    - A limitação conhecida é que o giro calculado é uma aproximação sensível
      a flutuações pontuais no dia da extração dos dados (ex: estoque baixo
      por recebimento recente pode inflar artificialmente o giro).

Casos de borda tratados explicitamente:
    1. estoque_atual == 0: divisão por zero → giro retornado como None,
       calculavel = False, com descrição clara na fórmula aplicada.
    2. historico_vendas vazio (sem vendas no período): total_vendido = 0,
       giro = 0.0, calculavel = True. Diferencia-se do caso anterior porque
       0.0 é um resultado matematicamente válido.
    3. Múltiplos registros de vendas para o mesmo SKU: somam-se as
       quantidades vendidas.

IMPORTANTE: Este módulo apenas calcula o número de giro, com prova auditável.
Qualquer classificação, priorização ou análise adicional será implementada
em tarefas futuras (ex: T11).
"""

from typing import List, TypedDict, Union

from domain.stock_item import StockItem


class TurnoverResult(TypedDict):
    """
    Estrutura de retorno de calculate_turnover.

    Campos:
        sku: str – identificador do item.
        total_vendido: int – soma das quantidades vendidas no período.
        estoque_atual: int – quantidade atual em estoque.
        giro: Union[float, None] – resultado da fórmula de giro.
              None quando o estoque é zero ou quando o cálculo não pode ser
              realizado por dado inválido.
        calculavel: bool – True se o giro pôde ser calculado (inclusive
                    giro = 0.0 por ausência de vendas); False apenas quando
                    a fórmula não pode ser aplicada por algum motivo explícito.
        formula_aplicada: str – descrição exata da operação realizada,
                          para auditoria matemática.
        motivo_nao_calculavel: Union[str, None] – descrição do motivo
                                quando calculavel=False; None quando
                                calculavel=True.
    """
    sku: str
    total_vendido: int
    estoque_atual: int
    giro: Union[float, None]
    calculavel: bool
    formula_aplicada: str
    motivo_nao_calculavel: Union[str, None]


def calculate_turnover(item: StockItem) -> TurnoverResult:
    """
    Calcula o giro de um único StockItem conforme a fórmula:

        giro = total_vendido / estoque_atual

    O total_vendido é a soma de `quantidade_vendida` em todos os registros
    de `historico_vendas`. O estoque_atual é `item.quantidade`.

    Tratamento de casos de borda:
        - Se `estoque_atual` for 0: giro = None, calculavel = False,
          formula_aplicada descreve a impossibilidade de divisão.
        - Se `historico_vendas` estiver vazio: total_vendido = 0, giro = 0.0,
          calculavel = True (resultado válido).
        - Se houver `quantidade_vendida` negativa em qualquer registro,
          o item é marcado como não calculável por dado inválido.
        - Caso contrário, calcula normalmente.

    Args:
        item: Instância imutável de StockItem.

    Returns:
        TurnoverResult com os campos descritos no TypedDict.
    """
    # Detecta vendas com quantidade negativa (dado corrompido) ANTES de
    # somar. Nunca mascarar silenciosamente — mesma filosofia do
    # sanitizador de moeda (T06): dado corrompido nunca vira número
    # "normal" sem sinalização.
    vendas_negativas = [
        sale["quantidade_vendida"] for sale in item.historico_vendas
        if sale["quantidade_vendida"] < 0
    ]
    if vendas_negativas:
        return TurnoverResult(
            sku=item.sku,
            total_vendido=sum(s["quantidade_vendida"] for s in item.historico_vendas),
            estoque_atual=item.quantidade,
            giro=None,
            calculavel=False,
            formula_aplicada="Não calculável: dado de venda inválido.",
            motivo_nao_calculavel=(
                f"historico_vendas contém {len(vendas_negativas)} registro(s) "
                f"com quantidade_vendida negativa — dado corrompido, não "
                f"deve ser somado como se fosse válido."
            ),
        )

    # Calcula total vendido somando todas as vendas do histórico
    total_vendido = sum(
        sale["quantidade_vendida"] for sale in item.historico_vendas
    )

    estoque_atual = item.quantidade

    if estoque_atual == 0:
        # Divisão por zero: giro não é matematicamente definível.
        return TurnoverResult(
            sku=item.sku,
            total_vendido=total_vendido,
            estoque_atual=estoque_atual,
            giro=None,
            calculavel=False,
            formula_aplicada=(
                "Não calculável: estoque atual é 0 (divisão por zero). "
                "total_vendido / estoque_atual não pode ser computado."
            ),
            motivo_nao_calculavel="Estoque atual é zero (divisão por zero).",
        )

    # Caminho normal: estoque > 0, giro pode ser calculado.
    # Se não houve vendas, total_vendido == 0, então giro = 0.0.
    giro = total_vendido / estoque_atual
    return TurnoverResult(
        sku=item.sku,
        total_vendido=total_vendido,
        estoque_atual=estoque_atual,
        giro=giro,
        calculavel=True,
        formula_aplicada="total_vendido / estoque_atual",
        motivo_nao_calculavel=None,
    )


def calculate_turnover_batch(items: List[StockItem]) -> List[TurnoverResult]:
    """
    Aplica calculate_turnover a uma lista de StockItem, mantendo a ordem.

    Um erro inesperado em um item nunca derruba o processamento dos
    demais — mesmo padrão de isolamento de erro por item usado em
    domain/stock_item.py (build_stock_items).

    Args:
        items: Lista de objetos StockItem.

    Returns:
        Lista de TurnoverResult, na mesma ordem que a entrada.
    """
    results: List[TurnoverResult] = []
    for item in items:
        try:
            results.append(calculate_turnover(item))
        except Exception as e:
            results.append(
                TurnoverResult(
                    sku=item.sku,
                    total_vendido=0,
                    estoque_atual=item.quantidade,
                    giro=None,
                    calculavel=False,
                    formula_aplicada="Não calculável: erro inesperado.",
                    motivo_nao_calculavel=f"Erro inesperado ao calcular giro: {e}",
                )
            )
    return results
