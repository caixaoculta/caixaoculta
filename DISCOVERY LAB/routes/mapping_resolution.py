import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from database import get_session
from ingestion.mapping_gate import evaluate_mapping_gate
from ingestion.mapping_logger import consolidate_and_log_mappings
from ingestion.reader import read_spreadsheet
from models import AnalysisRun, ColumnMappingLog
from services.ingestion_pipeline import _continue_pipeline_after_gates

router = APIRouter(prefix="/analyze", tags=["mapping"])
templates = Jinja2Templates(directory="templates")


@router.get("/{analysis_run_id}/resolve-mapping", response_class=HTMLResponse)
async def view_mapping_resolution(
    analysis_run_id: uuid.UUID,
    request: Request,
    domain: str = "inventory",
    session: Session = Depends(get_session),
):
    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).first()

    if not analysis_run:
        raise HTTPException(status_code=404, detail="Análise não encontrada.")

    if domain not in {"inventory", "sales"}:
        raise HTTPException(status_code=400, detail="Domínio inválido.")

    upload_dir = Path(__file__).resolve().parent.parent / "uploads" / str(analysis_run_id)
    source_file = (
        analysis_run.source_file_inventory
        if domain == "inventory"
        else analysis_run.source_file_sales
    )

    if source_file is None:
        raise HTTPException(status_code=400, detail="Arquivo de origem não encontrado.")

    file_path = upload_dir / Path(source_file).name
    df = read_spreadsheet(file_path)

    existing_mapping = {
        entry.target_field: {
            "source_column": entry.source_column,
            "confidence_score": float(entry.confidence_score),
            "required_human_review": entry.required_human_review,
        }
        for entry in session.exec(
            select(ColumnMappingLog).where(ColumnMappingLog.analysis_run_id == analysis_run_id)
        ).all()
    }

    pending_fields = [
        field
        for field in (
            ["sku", "quantidade", "custo_unitario", "ultima_movimentacao"]
            if domain == "inventory"
            else ["sku", "quantidade_vendida"]
        )
        if field not in existing_mapping
        or existing_mapping[field].get("required_human_review", True)
    ]

    return templates.TemplateResponse(
        "mapping_resolution.html",
        {
            "request": request,
            "analysis_run_id": str(analysis_run.id),
            "domain": domain,
            "pending_fields": pending_fields,
            "columns": [column for column in df.columns],
            "existing_mapping": existing_mapping,
        },
    )


@router.post("/{analysis_run_id}/resolve-mapping")
async def resolve_mapping(
    analysis_run_id: uuid.UUID,
    domain: str = Form(...),
    manual_mapping: str = Form(...),
    session: Session = Depends(get_session),
):
    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).first()

    if not analysis_run:
        raise HTTPException(status_code=404, detail="Análise não encontrada.")

    if analysis_run.status != "pending_manual_mapping":
        raise HTTPException(
            status_code=409,
            detail="Esta análise não está aguardando mapeamento manual.",
        )

    parsed_mapping = json.loads(manual_mapping)
    if not isinstance(parsed_mapping, dict):
        raise HTTPException(status_code=400, detail="O mapeamento manual precisa ser um JSON de objeto.")

    upload_dir = Path(__file__).resolve().parent.parent / "uploads" / str(analysis_run_id)
    inventory_path = upload_dir / Path(analysis_run.source_file_inventory or "").name
    sales_path = upload_dir / Path(analysis_run.source_file_sales or "").name

    if domain == "inventory":
        inventory_df = read_spreadsheet(inventory_path)
        inventory_mapping = consolidate_and_log_mappings(
            analysis_run_id,
            inventory_df,
            session,
            domain="inventory",
        )
        for target_field, source_column in parsed_mapping.items():
            inventory_mapping[target_field] = {
                "source_column": source_column,
                "confidence_score": 1.0,
                "required_human_review": False,
            }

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

        sales_df = read_spreadsheet(sales_path)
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

    sales_df = read_spreadsheet(sales_path)
    sales_mapping = consolidate_and_log_mappings(
        analysis_run_id,
        sales_df,
        session,
        domain="sales",
    )
    for target_field, source_column in parsed_mapping.items():
        sales_mapping[target_field] = {
            "source_column": source_column,
            "confidence_score": 1.0,
            "required_human_review": False,
        }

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

    inventory_df = read_spreadsheet(inventory_path)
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

    return _continue_pipeline_after_gates(
        analysis_run_id=analysis_run_id,
        inventory_df=inventory_df,
        sales_df=sales_df,
        inventory_mapping=inventory_mapping,
        sales_mapping=sales_mapping,
        session=session,
    )
