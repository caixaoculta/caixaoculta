import uuid
from typing import Dict, Literal

import polars as pl
from sqlmodel import Session

from ingestion.column_mapper import map_columns
from ingestion.sanitizer import check_column_type
from models import ColumnMappingLog

TIPO_ESPERADO = {
    "sku": "text",
    "quantidade": "numeric",
    "custo_unitario": "currency",
    "ultima_movimentacao": "date",
    "quantidade_vendida": "numeric",
    "data_venda": "date",
    "categoria": "text",
    "nome_produto": "text",
}


def consolidate_and_log_mappings(
    analysis_run_id: uuid.UUID,
    df: pl.DataFrame,
    session: Session,
    domain: Literal["inventory", "sales"],
) -> Dict[str, Dict[str, object]]:
    """
    Combina o mapeamento de colunas por nome com a verificação de tipo,
    calcula score final, grava os registros em column_mapping_log e
    retorna o resumo consolidado.

    Args:
        analysis_run_id: UUID da execução.
        df: DataFrame bruto (já lido).
        session: sessão do banco.
        domain: domínio da planilha, determinando o conjunto correto de campos.

    Returns:
        Dicionário com os campos mapeados e scores finais.
        Apenas campos com confidence_score final >= 0.5 são retornados.
    """
    if domain not in {"inventory", "sales"}:
        raise ValueError(
            f"Domínio de planilha inválido: {domain}. Esperado 'inventory' ou 'sales'."
        )

    # 1. Mapeamento por nome (RapidFuzz)
    name_mapping = map_columns(df.columns, domain=domain)  # cada valor já tem confidence_score

    # 2. Consolidação e verificação de tipo
    log_entries = []
    consolidated: Dict[str, Dict[str, object]] = {}

    for target_field, mapping_info in name_mapping.items():
        source_col = mapping_info["source_column"]
        name_score = mapping_info["confidence_score"]  # 0..1

        # Obtém a série do DataFrame
        series = df[source_col]

        # Score de tipo (0..1)
        expected_type = TIPO_ESPERADO.get(target_field, "text")
        type_score = check_column_type(series, expected_type)

        # Score final ponderado (70% nome, 30% tipo)
        final_score = 0.7 * name_score + 0.3 * type_score

        # Defensivo: se o score final caiu abaixo de 0.5, descarta o campo
        if final_score < 0.5:
            continue

        # Requer revisão humana se 0.5 ≤ score < 0.85
        required_human_review = 0.5 <= final_score < 0.85

        # Arredondamento para 3 casas decimais
        final_score = round(final_score, 3)

        # Registro para o banco
        log_entry = ColumnMappingLog(
            analysis_run_id=analysis_run_id,
            source_column=source_col,
            target_field=target_field,
            confidence_score=final_score,
            mapping_strategy="name_heuristic",
            required_human_review=required_human_review,
            llm_model=None,
            human_confirmed=False,
        )
        log_entries.append(log_entry)

        # Dicionário de retorno
        consolidated[target_field] = {
            "source_column": source_col,
            "confidence_score": final_score,
            "required_human_review": required_human_review,
        }

    # Persistência em lote
    if log_entries:
        session.add_all(log_entries)
        session.commit()

    return consolidated
