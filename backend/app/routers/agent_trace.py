from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.risk_service import NotFoundError, RiskAnalysisService

router = APIRouter(prefix="/api/agent-trace", tags=["agent-trace"])


@router.get("/{customer_id}")
def get_agent_trace(customer_id: str, db: Session = Depends(get_db)):
    service = RiskAnalysisService(db)
    try:
        return service.get_latest_trace(customer_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
