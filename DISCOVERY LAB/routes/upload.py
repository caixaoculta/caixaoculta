import hashlib
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlmodel import Session

from database import get_session
from models import AnalysisRun
from services.ingestion_pipeline import run_ingestion_pipeline

router = APIRouter(prefix="/analyze", tags=["upload"])

ALLOWED_EXTENSIONS = {".csv", ".xls", ".xlsx"}


def safe_filename(filename: str) -> str:
    """Remove qualquer componente de caminho, mantendo só o nome
    do arquivo, para evitar path traversal."""
    return Path(filename).name


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_files(
    inventory_file: UploadFile = File(...),
    sales_file: UploadFile = File(...),
    company_reference: str = Form(...),
    session: Session = Depends(get_session),
):
    if not inventory_file or not sales_file:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Ambos os arquivos (estoque e vendas) são obrigatórios.",
        )

    ext_inv = Path(inventory_file.filename or "").suffix.lower()
    ext_sales = Path(sales_file.filename or "").suffix.lower()

    if ext_inv not in ALLOWED_EXTENSIONS or ext_sales not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Extensões permitidas: {', '.join(ALLOWED_EXTENSIONS)}. "
                f"Recebido: inventário='{ext_inv}', vendas='{ext_sales}'"
            ),
        )

    inventory_bytes = await inventory_file.read()
    sales_bytes = await sales_file.read()

    MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024
    for file_bytes, label in [(inventory_bytes, "estoque"), (sales_bytes, "vendas")]:
        if len(file_bytes) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Arquivo de {label} excede o limite de 5MB.",
            )

    hash_inv = hashlib.sha256(inventory_bytes).hexdigest()
    hash_sales = hashlib.sha256(sales_bytes).hexdigest()
    combined_hash = f"{hash_inv}_{hash_sales}"

    analysis_run_id = uuid.uuid4()
    upload_dir = Path(__file__).resolve().parent.parent / "uploads" / str(analysis_run_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    inv_path = upload_dir / safe_filename(inventory_file.filename)
    sales_path = upload_dir / safe_filename(sales_file.filename)

    with open(inv_path, "wb") as f:
        f.write(inventory_bytes)
    with open(sales_path, "wb") as f:
        f.write(sales_bytes)

    analysis_run = AnalysisRun(
        id=analysis_run_id,
        company_id=uuid.uuid4(),
        company_reference=company_reference,
        engine_version="0.1.0",
        schema_version="0.1.0",
        status="processing",
        source_file_inventory=inventory_file.filename,
        source_file_sales=sales_file.filename,
        file_hash=combined_hash,
    )

    session.add(analysis_run)
    session.commit()
    session.refresh(analysis_run)

    pipeline_result = run_ingestion_pipeline(
        analysis_run_id,
        inv_path,
        sales_path,
        session,
    )

    session.refresh(analysis_run)

    return {
        "analysis_run_id": str(analysis_run.id),
        "status": analysis_run.status,
        "pipeline_result": pipeline_result,
    }
