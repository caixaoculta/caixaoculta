import uuid
from typing import Dict, List, Literal

from sqlmodel import Session, select

from models import AnalysisRun

CAMPOS_OBRIGATORIOS_POR_DOMINIO: Dict[Literal["inventory", "sales"], List[str]] = {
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

CAMPOS_OPCIONAIS_POR_DOMINIO: Dict[Literal["inventory", "sales"], List[str]] = {
    "inventory": [
        "categoria",
        "nome_produto",
    ],
    "sales": [
        "data_venda",
    ],
}


def evaluate_mapping_gate(
    consolidated_mapping: Dict[str, Dict[str, object]],
    analysis_run_id: uuid.UUID,
    session: Session,
    domain: Literal["inventory", "sales"],
) -> Dict[str, object]:
    """
    Avalia se o mapeamento de colunas atende aos requisitos mínimos
    para prosseguir com o processamento automático.

    Regras:
    - Campos obrigatórios: precisam estar presentes em consolidated_mapping
      com required_human_review=False (confiança >= 0.85).
    - Se houver qualquer campo obrigatório pendente (ausente ou com
      required_human_review=True), o processo é bloqueado e o
      AnalysisRun é atualizado para 'pending_manual_mapping'.
    - Campos opcionais ausentes ou com required_human_review=True
      geram apenas um aviso na resposta, não bloqueiam o fluxo.

    Args:
        consolidated_mapping: dicionário retornado por
            consolidate_and_log_mappings.
        analysis_run_id: UUID da execução atual.
        session: sessão SQLModel.
        domain: domínio da planilha, determinando o conjunto correto de campos.

    Returns:
        Dicionário com gate_status, campos pendentes/resolvidos.
    """
    if domain not in {"inventory", "sales"}:
        raise ValueError(
            f"Domínio de planilha inválido: {domain}. Esperado 'inventory' ou 'sales'."
        )

    required_fields = CAMPOS_OBRIGATORIOS_POR_DOMINIO[domain]
    optional_fields = CAMPOS_OPCIONAIS_POR_DOMINIO[domain]

    # Identifica campos obrigatórios pendentes
    pending_required = []
    resolved_fields = consolidated_mapping

    for campo in required_fields:
        if campo not in consolidated_mapping:
            pending_required.append(campo)
        elif consolidated_mapping[campo].get("required_human_review", True):
            pending_required.append(campo)

    if pending_required:
        # Bloqueia o processamento
        analysis_run = session.exec(
            select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
        ).one()
        analysis_run.status = "pending_manual_mapping"
        session.add(analysis_run)
        session.commit()

        return {
            "gate_status": "blocked",
            "pending_required_fields": pending_required,
            "resolved_fields": resolved_fields,
        }

    # Todos os campos obrigatórios estão resolvidos
    optional_missing = []
    for campo in optional_fields:
        if campo not in consolidated_mapping:
            optional_missing.append(campo)
        elif consolidated_mapping[campo].get("required_human_review", True):
            optional_missing.append(campo)

    return {
        "gate_status": "passed",
        "resolved_fields": resolved_fields,
        "optional_fields_missing": optional_missing,
    }


if __name__ == "__main__":
    # Testes sem banco real usando mock da sessão

    from unittest.mock import MagicMock

    def create_mock_session():
        """Simula uma sessão que não faz nada no banco."""
        session = MagicMock(spec=Session)
        analysis_run_mock = MagicMock(spec=AnalysisRun)
        session.exec.return_value.one.return_value = analysis_run_mock
        return session

    test_id = uuid.uuid4()

    # Cenário 1: Todos os campos obrigatórios resolvidos (passed)
    print("=== Teste 1: mapeamento completo (passed) ===")
    mapping_completo = {
        "sku": {"source_column": "cod", "confidence_score": 0.95, "required_human_review": False},
        "quantidade": {"source_column": "qtd", "confidence_score": 0.90, "required_human_review": False},
        "custo_unitario": {"source_column": "custo", "confidence_score": 0.88, "required_human_review": False},
        "ultima_movimentacao": {"source_column": "dt_ult", "confidence_score": 0.87, "required_human_review": False},
        "categoria": {"source_column": "grupo", "confidence_score": 0.92, "required_human_review": False},
    }
    result = evaluate_mapping_gate(mapping_completo, test_id, create_mock_session(), domain="inventory")
    print(result)

    # Cenário 2: Campo obrigatório faltando (blocked)
    print("\n=== Teste 2: custo_unitario não mapeado (blocked) ===")
    mapping_faltando = {
        "sku": {"source_column": "cod", "confidence_score": 0.95, "required_human_review": False},
        "quantidade": {"source_column": "qtd", "confidence_score": 0.90, "required_human_review": False},
        # custo_unitario ausente
        "ultima_movimentacao": {"source_column": "dt_ult", "confidence_score": 0.87, "required_human_review": False},
    }
    result = evaluate_mapping_gate(mapping_faltando, test_id, create_mock_session(), domain="inventory")
    print(result)
