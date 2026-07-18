import uuid
from datetime import datetime
from pathlib import Path

import polars as pl
from sqlmodel import Session, select

import models
from domain.finding import build_findings
from domain.low_turnover import identify_low_turnover_items
from domain.priority_ranking import rank_candidates_by_category
from domain.stock_item import build_stock_items
from domain.turnover import calculate_turnover_batch
from ingestion.mapping_gate import evaluate_mapping_gate
from ingestion.mapping_logger import consolidate_and_log_mappings
from ingestion.reader import SpreadsheetReadError, read_spreadsheet
from models import AnalysisRun


def run_ingestion_pipeline(
    analysis_run_id: uuid.UUID,
    inventory_path: Path,
    sales_path: Path,
    session: Session,
) -> dict:
    """Executa o pipeline de ingestão para inventário e vendas."""
    try:
        inventory_df = read_spreadsheet(inventory_path)
    except SpreadsheetReadError as exc:
        _mark_run_failed(analysis_run_id, session)
        return {
            "status": "failed",
            "domain": "inventory",
            "error": str(exc),
        }

    MAX_ROWS = 3000
    if inventory_df.height > MAX_ROWS:
        _mark_run_failed(analysis_run_id, session)
        return {
            "status": "failed",
            "domain": "inventory",
            "error": f"Planilha excede o limite de {MAX_ROWS} linhas.",
        }

    inventory_mapping = consolidate_and_log_mappings(
        analysis_run_id,
        inventory_df,
        session,
        domain="inventory",
    )

    inventory_gate = evaluate_mapping_gate(
        inventory_mapping,
        analysis_run_id,
        session,
        domain="inventory",
    )
    if inventory_gate["gate_status"] == "blocked":
        return {
            "status": "blocked",
            "domain": "inventory",
            **inventory_gate,
        }

    try:
        sales_df = read_spreadsheet(sales_path)
    except SpreadsheetReadError as exc:
        _mark_run_failed(analysis_run_id, session)
        return {
            "status": "failed",
            "domain": "sales",
            "error": str(exc),
        }

    MAX_ROWS = 3000
    if sales_df.height > MAX_ROWS:
        _mark_run_failed(analysis_run_id, session)
        return {
            "status": "failed",
            "domain": "sales",
            "error": f"Planilha excede o limite de {MAX_ROWS} linhas.",
        }

    sales_mapping = consolidate_and_log_mappings(
        analysis_run_id,
        sales_df,
        session,
        domain="sales",
    )

    sales_gate = evaluate_mapping_gate(
        sales_mapping,
        analysis_run_id,
        session,
        domain="sales",
    )
    if sales_gate["gate_status"] == "blocked":
        return {
            "status": "blocked",
            "domain": "sales",
            **sales_gate,
        }

    return _continue_pipeline_after_gates(
        analysis_run_id=analysis_run_id,
        inventory_df=inventory_df,
        sales_df=sales_df,
        inventory_mapping=inventory_mapping,
        sales_mapping=sales_mapping,
        session=session,
    )


def _continue_pipeline_after_gates(
    analysis_run_id: uuid.UUID,
    inventory_df: pl.DataFrame,
    sales_df: pl.DataFrame,
    inventory_mapping: dict[str, dict[str, object]],
    sales_mapping: dict[str, dict[str, object]],
    session: Session,
) -> dict:
    inventory_df = _rename_columns(inventory_df, inventory_mapping)
    sales_df = _rename_columns(sales_df, sales_mapping)

    build_result = build_stock_items(inventory_df, sales_df)

    turnover_results = calculate_turnover_batch(build_result.items)
    low_turnover_groups = identify_low_turnover_items(
        build_result.items, turnover_results
    )
    ranking_result = rank_candidates_by_category(
        low_turnover_groups["candidatos"], build_result.items
    )
    findings_result = build_findings(
        ranking_result["ranking_por_categoria"], build_result.items
    )
    domain_findings = findings_result["findings"]

    db_findings = [
        models.Finding(
            analysis_run_id=analysis_run_id,
            finding_contract_version=domain_finding.finding_contract_version,
            entity_identifier=domain_finding.finding_id,
            entity_name=domain_finding.nome_produto,
            category=domain_finding.categoria,
            financial_impact=domain_finding.valor_imobilizado,
            impact_metric="capital_parado_baixo_giro",
            priority_score=domain_finding.priority_score,
            recommended_action=domain_finding.acao_recomendada,
            action_details=None,
            mathematical_proof=domain_finding.mathematical_proof,
            confidence=None,
            excluded_by_user=domain_finding.excluded_by_user,
            excluded_reason=domain_finding.excluded_reason,
        )
        for domain_finding in domain_findings
    ]
    session.add_all(db_findings)
    session.commit()

    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).one()
    analysis_run.status = "completed"
    analysis_run.executed_at = datetime.utcnow()
    total_financial_impact = sum(
        finding.financial_impact
        for finding in db_findings
        if not finding.excluded_by_user
    )
    analysis_run.total_financial_impact = total_financial_impact
    # Placeholder 1:1 para valor recuperável; pode divergir no futuro.
    analysis_run.estimated_recoverable_value = total_financial_impact
    session.add(analysis_run)
    session.commit()

    return {
        "status": "completed",
        "build_result": build_result,
        "findings_count": len(domain_findings),
        "inconsistencias_calculo": findings_result["inconsistencias"],
    }


def _mark_run_failed(analysis_run_id: uuid.UUID, session: Session) -> None:
    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).one()
    analysis_run.status = "failed"
    session.add(analysis_run)
    session.commit()


def _rename_columns(
    df: pl.DataFrame,
    consolidated_mapping: dict[str, dict[str, object]],
) -> pl.DataFrame:
    rename_map = {
        mapping_info["source_column"]: target_field
        for target_field, mapping_info in consolidated_mapping.items()
    }
    return df.rename(rename_map)
