import json
import os
import uuid
from typing import Dict, List, Literal

import polars as pl
import requests
from sqlmodel import Session, select

from models import AnalysisRun, ColumnMappingLog

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------
MANDATORY_FIELDS_POR_DOMINIO: Dict[Literal["inventory", "sales"], List[str]] = {
    "inventory": [
        "sku",
        "quantidade",
        "custo_unitario",
        "ultima_movimentacao",
    ],
    "sales": [
        "sku",
        "quantidade_vendida",
    ],
}

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "gpt-3.5-turbo")
LLM_API_URL = os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")

# ---------------------------------------------------------------------------
# Função de chamada ao LLM
# ---------------------------------------------------------------------------
def _call_llm_for_column_suggestion(
    pending_fields: List[str],
    available_columns: List[str],
    sample_rows: List[dict],
) -> Dict[str, str]:
    """
    Chama a API do LLM para sugerir mapeamentos de colunas.

    Retorna um dicionário com os campos que o LLM conseguiu sugerir,
    mapeando campo_alvo -> nome_da_coluna_sugerida.
    Se a resposta não puder ser interpretada ou a sugestão for inválida,
    o campo correspondente não será incluído.
    """
    if not LLM_API_KEY:
        print("LLM_API_KEY não definida – fallback LLM indisponível.")
        return {}

    # Monta o prompt
    pending_list = ", ".join(pending_fields)
    columns_list = ", ".join(available_columns)
    sample_str = json.dumps(sample_rows, ensure_ascii=False, indent=2)

    system_prompt = (
        "Você é um assistente que ajuda a mapear colunas de planilhas para campos padronizados.\n"
        "O usuário fornecerá:\n"
        "  1. Campos obrigatórios não mapeados: [lista]\n"
        "  2. Nomes das colunas disponíveis na planilha: [lista]\n"
        "  3. Algumas linhas de exemplo da planilha.\n\n"
        "Sua tarefa é sugerir, para cada campo obrigatório, qual coluna da planilha melhor corresponde.\n"
        "Se um campo não tiver correspondência plausível, NÃO o inclua na resposta.\n"
        "Responda APENAS com um objeto JSON no seguinte formato (sem texto adicional):\n"
        '  {"campo_alvo": "nome_da_coluna_sugerida", ...}\n'
        "Não invente nomes de colunas que não estejam na lista fornecida."
    )

    user_message = (
        f"Campos pendentes: {pending_list}\n"
        f"Colunas disponíveis: {columns_list}\n"
        f"Linhas de exemplo:\n{sample_str}"
    )

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": LLM_MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.1,
        "max_tokens": 500,
    }

    try:
        resp = requests.post(LLM_API_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        print(f"Erro ao consultar LLM: {exc}")
        return {}

    # Tenta extrair JSON da resposta (pode vir envolto em markdown)
    # Remove possíveis blocos de código
    if content.startswith("```"):
        lines = content.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines).strip()

    try:
        suggestions = json.loads(content)
    except json.JSONDecodeError:
        print("Resposta do LLM não é JSON válido.")
        return {}

    if not isinstance(suggestions, dict):
        return {}

    valid = {}
    for field, suggested_col in suggestions.items():
        if field not in pending_fields:
            continue
        if suggested_col in available_columns:
            valid[field] = suggested_col
        else:
            print(
                f"LLM sugeriu coluna '{suggested_col}' inexistente para campo '{field}' – ignorada."
            )
    return valid

# ---------------------------------------------------------------------------
# Função principal de sugestão via LLM
# ---------------------------------------------------------------------------
def suggest_llm_mapping(
    analysis_run_id: uuid.UUID,
    pending_fields: List[str],
    df: pl.DataFrame,
    session: Session,
    domain: Literal["inventory", "sales"],
) -> Dict[str, Dict[str, str]]:
    """
    Chama o LLM para sugerir mapeamento das colunas pendentes e persiste
    registros na tabela column_mapping_log.

    Retorna um dicionário com as sugestões que o LLM conseguiu fornecer:
        {campo: {"suggested_column": ..., "llm_model": ...}}

    Apenas sugestões válidas (coluna existe na planilha) são aceitas.
    """
    if domain not in {"inventory", "sales"}:
        raise ValueError(
            f"Domínio de planilha inválido: {domain}. Esperado 'inventory' ou 'sales'."
        )

    sample_rows = df.head(5).to_dicts()
    available_columns = df.columns
    mandatory_fields = list(MANDATORY_FIELDS_POR_DOMINIO[domain])
    pending_fields_for_llm = list(pending_fields) if pending_fields else mandatory_fields

    suggestions = _call_llm_for_column_suggestion(
        pending_fields_for_llm, available_columns, sample_rows
    )

    log_entries = []
    result = {}

    for field, column_name in suggestions.items():
        entry = ColumnMappingLog(
            analysis_run_id=analysis_run_id,
            source_column=column_name,
            target_field=field,
            confidence_score=0.6,
            mapping_strategy="llm_assisted",
            required_human_review=True,
            llm_model=LLM_MODEL_NAME,
            human_confirmed=False,
        )
        log_entries.append(entry)
        result[field] = {
            "suggested_column": column_name,
            "llm_model": LLM_MODEL_NAME,
        }

    if log_entries:
        session.add_all(log_entries)
        session.commit()

    return result

# ---------------------------------------------------------------------------
# Confirmação manual dos mapeamentos
# ---------------------------------------------------------------------------
def confirm_manual_mapping(
    analysis_run_id: uuid.UUID,
    confirmed_mapping: Dict[str, str],
    session: Session,
    domain: Literal["inventory", "sales"],
) -> None:
    """
    Registra a confirmação (ou correção) manual dos mapeamentos de coluna.

    Atualiza registros existentes ou cria novos, e altera o status do
    AnalysisRun para 'processing' se todos os campos obrigatórios
    estiverem confirmados.
    """
    if domain not in {"inventory", "sales"}:
        raise ValueError(
            f"Domínio de planilha inválido: {domain}. Esperado 'inventory' ou 'sales'."
        )

    for target_field, final_column in confirmed_mapping.items():
        existing = session.exec(
            select(ColumnMappingLog)
            .where(
                ColumnMappingLog.analysis_run_id == analysis_run_id,
                ColumnMappingLog.target_field == target_field,
            )
            .order_by(ColumnMappingLog.id.desc())
        ).first()

        # Preserve the original suggestion record as historical data.
        confirmation_entry = ColumnMappingLog(
            analysis_run_id=analysis_run_id,
            source_column=final_column,
            target_field=target_field,
            confidence_score=1.0,
            mapping_strategy="manual",
            required_human_review=False,
            llm_model=None,
            human_confirmed=True,
        )
        session.add(confirmation_entry)

    session.commit()

    confirmed_fields = session.exec(
        select(ColumnMappingLog.target_field)
        .where(
            ColumnMappingLog.analysis_run_id == analysis_run_id,
            ColumnMappingLog.human_confirmed == True,
        )
    ).all()

    mandatory_fields = set(MANDATORY_FIELDS_POR_DOMINIO[domain])
    if mandatory_fields.issubset(set(confirmed_fields)):
        analysis_run = session.exec(
            select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
        ).one()
        analysis_run.status = "processing"
        session.add(analysis_run)
        session.commit()
    else:
        pass
