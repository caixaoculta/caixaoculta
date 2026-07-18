"""
domain/stock_item.py

Módulo de domínio para itens de estoque do projeto "Caixa Oculto".
Define a entidade imutável StockItem e a função de construção a partir
de DataFrames Polars já sanitizados e mapeados.
"""

from datetime import date
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import polars as pl
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator


class StockItem(BaseModel):
    """
    Representa um item de estoque imutável após a criação.

    Campos obrigatórios:
        sku: str – código identificador do produto. Não pode ser vazio após strip.
        quantidade: int – unidades atualmente em estoque. Deve ser >= 0.
        custo_unitario: float – custo unitário em reais (R$). Deve ser >= 0.
        ultima_movimentacao: date – data da última movimentação registrada.
        historico_vendas: list[dict] – lista de vendas históricas do SKU.

    Campos opcionais:
        categoria: Optional[str] = None
        nome_produto: Optional[str] = None

    Estrutura de historico_vendas:
        Cada dicionário representa uma venda ou agregação de vendas
        daquele SKU no período coberto pela planilha de vendas.
        Decisão de design: a estrutura mais simples que preserva os dados
        originais é um dict com as chaves:
            - 'quantidade_vendida': int (sempre presente)
            - 'data_venda': date (presente apenas se a planilha de vendas
              possuir a coluna opcional de data; caso contrário, a chave é
              omitida).
        Isso permite que o histórico seja usado em etapas futuras sem
        perder informação e sem impor agregações prematuras.
        Se um SKU não tiver vendas no período, historico_vendas será [].

    Validações:
        - sku é submetido a strip(); se após isso for string vazia,
          ValidationError é lançado.
        - quantidade < 0 → ValidationError.
        - custo_unitario < 0 → ValidationError.
    """

    model_config = ConfigDict(frozen=True)

    sku: str
    source_row_index: int
    quantidade: int
    custo_unitario: float
    ultima_movimentacao: date
    historico_vendas: List[Dict[str, Any]]
    categoria: Optional[str] = None
    nome_produto: Optional[str] = None

    @field_validator("sku", mode="before")
    @classmethod
    def sku_must_not_be_empty_after_strip(cls, v: Any) -> str:
        if not isinstance(v, str):
            raise ValueError("sku deve ser uma string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("sku não pode ser string vazia após strip")
        return stripped

    @field_validator("quantidade")
    @classmethod
    def quantidade_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError(f"quantidade não pode ser negativa: {v}")
        return v

    @field_validator("custo_unitario")
    @classmethod
    def custo_unitario_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError(f"custo_unitario não pode ser negativo: {v}")
        return v


@dataclass
class BuildResult:
    """
    Resultado da construção dos StockItems a partir dos DataFrames.

    Attributes:
        items: lista de StockItem que foram validados com sucesso.
        errors: lista de dicionários com informações dos erros de validação.
                Cada erro contém:
                    - 'sku': SKU que causou o erro (ou None se o próprio SKU era inválido)
                    - 'error': string descritiva do erro de validação.
        orphan_sales: lista de dicionários com SKUs de vendas que não
                      corresponderam a nenhum item de inventory_df.
        duplicate_skus: lista de dicionários indicando SKUs normalizados que
                        ocorreram em mais de uma linha física de inventory_df.
                        Cada dicionário contém:
                            - 'sku': SKU original da primeira ocorrência
                            - 'source_row_indices': índices das linhas físicas
                              onde o SKU normalizado apareceu.
    """

    items: List[StockItem]
    errors: List[Dict[str, Any]]
    orphan_sales: List[Dict[str, Any]]
    duplicate_skus: List[Dict[str, object]]


def build_stock_items(
    inventory_df: pl.DataFrame,
    sales_df: pl.DataFrame
) -> BuildResult:
    """
    Constrói uma lista de objetos StockItem imutáveis a partir dos DataFrames
    Polars de estoque e vendas já sanitizados e mapeados.

    Pré-condições:
        - inventory_df deve conter, no mínimo, as colunas: 'sku', 'quantidade',
          'custo_unitario', 'ultima_movimentacao'. Opcionalmente pode conter
          'categoria' e 'nome_produto'.
        - sales_df deve conter, no mínimo, as colunas: 'sku' e 'quantidade_vendida'.
          Opcionalmente pode conter 'data_venda' (tipo date, se existente).
        - Ambos os DataFrames já passaram pelo pipeline de sanitização e possuem
          nomes de coluna padronizados (não há necessidade de mapeamento adicional).

    Comportamento:
        - Para cada linha de inventory_df:
            * Busca todas as vendas do mesmo SKU em sales_df.
            * Monta historico_vendas como uma lista de dicts, onde cada dict contém
              'quantidade_vendida' (int) e, se a coluna 'data_venda' existir em
              sales_df, também 'data_venda'.
            * Se não houver vendas para o SKU, historico_vendas é [] (válido).
            * Cria um StockItem com os campos da linha e o histórico montado.
        - Erros de validação Pydantic (ex: quantidade negativa, sku vazio) são
          capturados individualmente e adicionados à lista de erros. O processamento
          dos demais SKUs continua normalmente.
        - Nenhum erro é descartado silenciosamente: todos os itens inválidos
          aparecem na lista errors do resultado.
        - Esta função NÃO calcula métricas de negócio, não invoca modelos de IA
          e não realiza qualquer agregação além da montagem do histórico.

    Args:
        inventory_df: DataFrame Polars com os dados de estoque (uma linha por item).
        sales_df: DataFrame Polars com os dados de vendas (várias linhas por SKU).

    Returns:
        BuildResult contendo:
            - items: lista de StockItem válidos.
            - errors: lista de dicionários com chaves 'sku' e 'error'.

    Raises:
        ValueError: Se colunas obrigatórias estiverem ausentes nos DataFrames.
    """
    # Validação de colunas obrigatórias em inventory_df
    required_inventory_cols = {"sku", "quantidade", "custo_unitario", "ultima_movimentacao"}
    missing_inv = required_inventory_cols - set(inventory_df.columns)
    if missing_inv:
        raise ValueError(
            f"Colunas obrigatórias ausentes em inventory_df: {missing_inv}"
        )

    # Validação de colunas obrigatórias em sales_df
    required_sales_cols = {"sku", "quantidade_vendida"}
    missing_sales = required_sales_cols - set(sales_df.columns)
    if missing_sales:
        raise ValueError(
            f"Colunas obrigatórias ausentes em sales_df: {missing_sales}"
        )

    # Detecta se a coluna opcional data_venda existe
    has_date_col = "data_venda" in sales_df.columns

    # Constrói um dicionário SKU_NORMALIZADO -> lista de vendas (dicts).
    # A chave é normalizada (strip + upper) só para fins de junção entre
    # as duas planilhas, já que SKU pode vir com espaço em branco ou
    # variação de caixa entre a planilha de estoque e a de vendas — a
    # mesma classe de problema de formatação já vista na sanitização
    # monetária (T06). O valor original do SKU (não normalizado) é
    # preservado dentro de cada registro de venda, para rastreabilidade.
    sales_by_sku: Dict[str, List[Dict[str, Any]]] = {}
    for row in sales_df.iter_rows(named=True):
        raw_sku = row["sku"]
        join_key = str(raw_sku).strip().upper() if raw_sku is not None else ""
        sale_record: Dict[str, Any] = {
            "quantidade_vendida": row["quantidade_vendida"]
        }
        if has_date_col:
            sale_record["data_venda"] = row["data_venda"]
        sales_by_sku.setdefault(join_key, []).append(sale_record)

    used_sale_keys: set = set()
    sku_occurrences: dict[str, dict[str, object]] = {}

    items: List[StockItem] = []
    errors: List[Dict[str, Any]] = []

    # Itera sobre cada linha do inventário
    for row_index, inv_row in enumerate(inventory_df.iter_rows(named=True)):
        sku = inv_row["sku"]
        join_key = str(sku).strip().upper() if sku is not None else ""
        if join_key in sales_by_sku:
            used_sale_keys.add(join_key)

        if join_key not in sku_occurrences:
            sku_occurrences[join_key] = {
                "sku": sku,
                "source_row_indices": [row_index],
            }
        else:
            sku_occurrences[join_key]["source_row_indices"].append(row_index)

        try:
            # Constrói kwargs para StockItem
            kwargs: Dict[str, Any] = {
                "sku": sku,
                "source_row_index": row_index,
                "quantidade": inv_row["quantidade"],
                "custo_unitario": inv_row["custo_unitario"],
                "ultima_movimentacao": inv_row["ultima_movimentacao"],
                "historico_vendas": sales_by_sku.get(join_key, []),
            }
            # Adiciona campos opcionais se presentes
            for opt_col in ("categoria", "nome_produto"):
                if opt_col in inv_row:
                    kwargs[opt_col] = inv_row[opt_col]

            item = StockItem(**kwargs)
            items.append(item)
        except ValidationError as e:
            # Coleta erro detalhado por SKU
            errors.append({
                "sku": sku,
                "error": str(e)
            })
        except Exception as e:
            # Captura qualquer outro erro inesperado durante a construção
            errors.append({
                "sku": sku,
                "error": f"Erro inesperado ao construir StockItem: {e}"
            })

    orphan_sales: List[Dict[str, Any]] = [
        {"sku": key, "registros": records}
        for key, records in sales_by_sku.items()
        if key not in used_sale_keys
    ]

    duplicate_skus: List[Dict[str, object]] = [
        {
            "sku": info["sku"],
            "source_row_indices": info["source_row_indices"],
        }
        for info in sku_occurrences.values()
        if len(info["source_row_indices"]) > 1
    ]

    return BuildResult(
        items=items,
        errors=errors,
        orphan_sales=orphan_sales,
        duplicate_skus=duplicate_skus,
    )
