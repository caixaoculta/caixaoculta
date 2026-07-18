import re
import unicodedata
from typing import Dict, List, Literal

from rapidfuzz import fuzz, process

SINONIMOS_INVENTORY: Dict[str, List[str]] = {
    "sku": [
        "sku",
        "codigo",
        "código",
        "cod",
        "cod. produto",
        "codigo produto",
        "cod produto",
        "referencia",
        "referência",
        "ref",
        "item",
        "codigo item",
        "cod item",
        "codigo do produto",
        "id produto",
        "product id",
    ],
    "quantidade": [
        "quantidade",
        "qtd",
        "qtd.",
        "qtde",
        "estoque",
        "estoque atual",
        "saldo",
        "saldo estoque",
        "quantidade estoque",
        "quantidade atual",
        "qtd estoque",
        "qtd atual",
        "unidades",
        "und",
        "unds",
    ],
    "custo_unitario": [
        "custo",
        "custo unitario",
        "custo unitário",
        "valor unitario",
        "valor unitário",
        "preco custo",
        "preço custo",
        "custo medio",
        "custo médio",
        "custo unit",
        "valor unit",
        "preco unitario",
        "preço unitário",
        "custo aquisicao",
        "custo aquisição",
        "cmv",
        "custo mercadoria",
    ],
    "ultima_movimentacao": [
        "ultima movimentacao",
        "última movimentação",
        "data ultima venda",
        "data última venda",
        "última venda",
        "data movimentacao",
        "data movimentação",
        "ultima venda",
        "data ultima movimentacao",
        "data última movimentação",
        "dt ult mov",
        "dt_ult_mov",
        "ultima alteracao",
        "última alteração",
    ],
    "categoria": [
        "categoria",
        "categoria produto",
        "grupo",
        "familia",
        "família",
        "departamento",
        "setor",
        "tipo",
        "classe",
        "subcategoria",
    ],
    "nome_produto": [
        "produto",
        "nome produto",
        "descricao",
        "descrição",
        "nome",
        "nome do produto",
        "produto nome",
        "descricao produto",
        "descrição produto",
        "item descricao",
    ],
}

SINONIMOS_SALES: Dict[str, List[str]] = {
    "sku": [
        "sku",
        "codigo",
        "código",
        "cod",
        "cod. produto",
        "codigo produto",
        "cod produto",
        "referencia",
        "referência",
        "ref",
        "item",
        "codigo item",
        "cod item",
        "codigo do produto",
        "id produto",
        "product id",
    ],
    "quantidade_vendida": [
        "vendas",
        "qtd vendida",
        "quantidade vendida",
        "vendas periodo",
        "total vendido",
        "vendas historico",
        "historico vendas",
        "vendas passadas",
        "qtd vendas",
        "unidades vendidas",
        "total de vendas",
        "venda total",
        "vendas acumuladas",
    ],
    "data_venda": [
        "data",
        "data da venda",
        "dt_venda",
        "data venda",
    ],
}

THRESHOLD_CONFIANCA = 0.5


def _normalize(text: str) -> str:
    """
    Normaliza uma string: minúsculas, remove acentos, remove pontuação,
    colapsa espaços múltiplos em um único espaço.
    """
    # minúsculas
    text = text.lower()
    # remove acentos (decomposição NFKD)
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("ASCII")
    # remove pontuação (substitui por espaço, para não grudar palavras)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    # colapsa espaços
    text = re.sub(r"\s+", " ", text).strip()
    return text


def map_columns(
    df_columns: List[str],
    domain: Literal["inventory", "sales"],
) -> Dict[str, Dict[str, object]]:
    """
    Mapeia os nomes de colunas da planilha para os campos padronizados
    usando similaridade com sinônimos via RapidFuzz.

    Args:
        df_columns: lista de nomes originais das colunas da planilha.
        domain: domínio da planilha, determinando o dicionário de sinônimos.

    Returns:
        Dicionário no formato:
        {
            "campo_alvo": {
                "source_column": "nome original",
                "confidence_score": 0.95,
                "mapping_strategy": "name_heuristic"
            },
            ...
        }
        Apenas campos com pelo menos uma correspondência >= THRESHOLD_CONFIANCA
        são incluídos. Cada coluna da planilha é usada no máximo uma vez.
    """
    if domain == "inventory":
        sinonimos_por_campo = SINONIMOS_INVENTORY
    elif domain == "sales":
        sinonimos_por_campo = SINONIMOS_SALES
    else:
        raise ValueError(
            f"Domínio de planilha inválido: {domain}. Esperado 'inventory' ou 'sales'."
        )

    # Pré-normaliza as colunas originais, mantendo o original
    col_norm_to_original: Dict[str, str] = {}
    for col in df_columns:
        col_norm = _normalize(col)
        col_norm_to_original[col_norm] = col  # usa o primeiro caso se duplicado normalizado

    # Candidatos: tuplas (campo_alvo, original, score)
    candidatos: List[tuple] = []

    for campo, sinonimos in sinonimos_por_campo.items():
        sinonimos_norm = [_normalize(s) for s in sinonimos]
        # Para cada coluna normalizada única, calcula a máxima similaridade com sinônimos
        for col_norm, col_original in col_norm_to_original.items():
            # rapidfuzz.process.extractOne retorna (match, score, index)
            result = process.extractOne(
                col_norm,
                sinonimos_norm,
                scorer=fuzz.token_sort_ratio,
            )
            if result is not None:
                _, score, _ = result
                score_normalized = score / 100.0
                if score_normalized >= THRESHOLD_CONFIANCA:
                    candidatos.append((campo, col_original, score_normalized))

    # Ordena por score decrescente
    candidatos.sort(key=lambda x: x[2], reverse=True)

    mapped_fields: Dict[str, Dict[str, object]] = {}
    used_columns: set = set()
    used_target_fields: set = set()

    for campo, col_original, score in candidatos:
        if campo in used_target_fields:
            continue
        if col_original in used_columns:
            continue
        mapped_fields[campo] = {
            "source_column": col_original,
            "confidence_score": score,
            "mapping_strategy": "name_heuristic",
        }
        used_target_fields.add(campo)
        used_columns.add(col_original)

    return mapped_fields
