from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import RenewalRecommendationOut
from app.services.risk_service import NotFoundError, RiskAnalysisService

router = APIRouter(prefix="/api/renewal", tags=["renewal"])


@router.get("/{customer_id}", response_model=RenewalRecommendationOut)
def get_renewal_recommendation(customer_id: str, db: Session = Depends(get_db)):
    service = RiskAnalysisService(db)
    try:
        result = service.analyze_customer(customer_id=customer_id, persist=False)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    return {
        "customer_id": result["customer_id"],
        "company_name": result["company_name"],
        "risk_level": result["risk_level"],
        "main_reasons": result["main_reasons"],
        "recommended_actions": result["recommended_actions"],
        "manager_script": result["manager_script"],
        "email_draft": result["email_draft"],
    }
