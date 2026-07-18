import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

import models
from database import get_session
from models import AnalysisRun

router = APIRouter(prefix="/analysis", tags=["analysis"])


def build_analysis_payload(analysis_run: AnalysisRun, session: Session) -> dict:
    findings = session.exec(
        select(models.Finding).where(models.Finding.analysis_run_id == analysis_run.id)
    ).all()

    if analysis_run.status in {"blocked", "failed", "processing"}:
        findings_payload = []
    else:
        findings_payload = [
            {
                "id": str(f.id),
                "entity_identifier": f.entity_identifier,
                "entity_name": f.entity_name,
                "category": f.category,
                "financial_impact": float(f.financial_impact),
                "impact_metric": f.impact_metric,
                "priority_score": float(f.priority_score)
                if f.priority_score is not None
                else None,
                "recommended_action": f.recommended_action,
                "action_details": f.action_details,
                "mathematical_proof": f.mathematical_proof,
                "confidence": float(f.confidence) if f.confidence is not None else None,
                "excluded_by_user": f.excluded_by_user,
                "excluded_reason": f.excluded_reason,
            }
            for f in findings
        ]

    return {
        "analysis_run_id": str(analysis_run.id),
        "status": analysis_run.status,
        "company_reference": analysis_run.company_reference,
        "domain": analysis_run.domain,
        "engine_version": analysis_run.engine_version,
        "schema_version": analysis_run.schema_version,
        "source_file_inventory": analysis_run.source_file_inventory,
        "source_file_sales": analysis_run.source_file_sales,
        "uploaded_at": analysis_run.uploaded_at.isoformat(),
        "executed_at": analysis_run.executed_at.isoformat()
        if analysis_run.executed_at
        else None,
        "total_financial_impact": float(analysis_run.total_financial_impact)
        if analysis_run.total_financial_impact is not None
        else None,
        "estimated_recoverable_value": float(analysis_run.estimated_recoverable_value)
        if analysis_run.estimated_recoverable_value is not None
        else None,
        "findings_count": len(findings_payload),
        "findings": findings_payload,
    }


@router.get("/{analysis_run_id}")
async def get_analysis(
    analysis_run_id: uuid.UUID,
    session: Session = Depends(get_session),
):
    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).first()

    if not analysis_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Análise não encontrada.",
        )

    return build_analysis_payload(analysis_run, session)
