import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlmodel import Field, SQLModel


class AnalysisRun(SQLModel, table=True):
    __tablename__ = "analysis_runs"

    id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            primary_key=True,
            server_default=text("uuid_generate_v4()"),
        )
    )
    company_id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            nullable=False,
            server_default=text("uuid_generate_v4()"),
        )
    )
    company_reference: str = Field(sa_column=Column(String(150), nullable=False))
    domain: str = Field(
        sa_column=Column(
            String(40), nullable=False, server_default=text("'inventory'")
        )
    )
    engine_version: str = Field(sa_column=Column(String(20), nullable=False))
    schema_version: str = Field(sa_column=Column(String(20), nullable=False))
    status: str = Field(
        sa_column=Column(
            String(30),
            nullable=False,
            server_default=text("'processing'"),
        )
    )
    source_file_inventory: Optional[str] = Field(
        default=None, sa_column=Column(String(255), nullable=True)
    )
    source_file_sales: Optional[str] = Field(
        default=None, sa_column=Column(String(255), nullable=True)
    )
    file_hash: Optional[str] = Field(
        default=None, sa_column=Column(String(64), nullable=True)
    )
    uploaded_at: datetime = Field(
        sa_column=Column(DateTime, nullable=False, server_default=func.now())
    )
    executed_at: Optional[datetime] = Field(
        default=None, sa_column=Column(DateTime, nullable=True)
    )
    total_financial_impact: Optional[float] = Field(
        default=None, sa_column=Column(Numeric(14, 2), nullable=True)
    )
    estimated_recoverable_value: Optional[float] = Field(
        default=None, sa_column=Column(Numeric(14, 2), nullable=True)
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('processing','completed','failed','pending_manual_mapping')",
            name="chk_analysis_runs_status",
        ),
    )


class Finding(SQLModel, table=True):
    __tablename__ = "findings"

    id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            primary_key=True,
            server_default=text("uuid_generate_v4()"),
        )
    )
    analysis_run_id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            ForeignKey("analysis_runs.id"),
            nullable=False,
        )
    )
    finding_contract_version: str = Field(
        sa_column=Column(String(20), nullable=False)
    )
    entity_identifier: str = Field(sa_column=Column(String(100), nullable=False))
    entity_name: Optional[str] = Field(
        default=None, sa_column=Column(String(200), nullable=True)
    )
    category: str = Field(sa_column=Column(String(60), nullable=False))
    financial_impact: float = Field(
        sa_column=Column(Numeric(14, 2), nullable=False)
    )
    impact_metric: str = Field(sa_column=Column(String(60), nullable=False))
    priority_score: Optional[float] = Field(
        default=None, sa_column=Column(Numeric(6, 4), nullable=True)
    )
    recommended_action: str = Field(sa_column=Column(String(60), nullable=False))
    action_details: Optional[str] = Field(
        default=None, sa_column=Column(String(300), nullable=True)
    )
    mathematical_proof: dict = Field(sa_column=Column(JSONB, nullable=False))
    confidence: Optional[float] = Field(
        default=None, sa_column=Column(Numeric(4, 3), nullable=True)
    )
    excluded_by_user: bool = Field(
        sa_column=Column(
            Boolean, nullable=False, server_default=text("false"), default=False
        )
    )
    excluded_reason: Optional[str] = Field(
        default=None, sa_column=Column(String(60), nullable=True)
    )

    __table_args__ = (
        Index("idx_findings_run", "analysis_run_id"),
        Index("idx_findings_entity", "entity_identifier"),
    )


class ColumnMappingLog(SQLModel, table=True):
    __tablename__ = "column_mapping_log"

    id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            primary_key=True,
            server_default=text("uuid_generate_v4()"),
        )
    )
    analysis_run_id: uuid.UUID = Field(
        sa_column=Column(
            UUID(as_uuid=True),
            ForeignKey("analysis_runs.id"),
            nullable=False,
        )
    )
    source_column: str = Field(sa_column=Column(String(150), nullable=False))
    target_field: str = Field(sa_column=Column(String(80), nullable=False))
    confidence_score: float = Field(
        sa_column=Column(Numeric(4, 3), nullable=False)
    )
    mapping_strategy: str = Field(sa_column=Column(String(30), nullable=False))
    required_human_review: bool = Field(
        sa_column=Column(
            Boolean, nullable=False, server_default=text("false"), default=False
        )
    )
    llm_model: Optional[str] = Field(
        default=None, sa_column=Column(String(60), nullable=True)
    )
    human_confirmed: bool = Field(
        sa_column=Column(
            Boolean, nullable=False, server_default=text("false"), default=False
        )
    )

    __table_args__ = (
        CheckConstraint(
            "mapping_strategy IN ('name_heuristic','type_heuristic','llm_assisted','manual')",
            name="chk_column_mapping_log_strategy",
        ),
        Index("idx_mapping_run", "analysis_run_id"),
    )
