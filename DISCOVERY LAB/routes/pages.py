import uuid

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session

from database import get_session
from domain.disclaimer import get_disclaimer
from routes.analysis import build_analysis_payload
from models import AnalysisRun
from sqlmodel import select

router = APIRouter(prefix="", tags=["pages"])
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})


@router.get("/analysis/{analysis_run_id}/view", response_class=HTMLResponse)
async def analysis_result_page(
    analysis_run_id: uuid.UUID,
    request: Request,
    session: Session = Depends(get_session),
):
    analysis_run = session.exec(
        select(AnalysisRun).where(AnalysisRun.id == analysis_run_id)
    ).first()

    if not analysis_run:
        return templates.TemplateResponse(
            "result.html",
            {"request": request, "company_reference": "Análise não encontrada", "status": "not_found"},
        )

    payload = build_analysis_payload(analysis_run, session)

    findings = sorted(
        payload["findings"],
        key=lambda item: (item.get("priority_score") is None, -(item.get("priority_score") or 0)),
    )

    total_financial_impact = payload.get("total_financial_impact")
    estimated_recoverable_value = payload.get("estimated_recoverable_value")

    def format_currency(value: float | None) -> str:
        if value is None:
            return "R$ 0,00"
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    for finding in findings:
        finding["financial_impact"] = format_currency(finding["financial_impact"])

    return templates.TemplateResponse(
        "result.html",
        {
            "request": request,
            "company_reference": payload["company_reference"],
            "status": payload["status"],
            "total_financial_impact": format_currency(total_financial_impact),
            "estimated_recoverable_value": format_currency(estimated_recoverable_value),
            "disclaimer": get_disclaimer(),
            "findings": findings,
        },
    )
