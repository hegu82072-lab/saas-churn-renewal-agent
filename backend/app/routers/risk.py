from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AnalyzeAllResponse, RiskAnalysisOut, RiskRankingItem
from app.services.risk_service import NotFoundError, RiskAnalysisService

router = APIRouter(prefix="/api/risk", tags=["risk"])


@router.post("/analyze", response_model=AnalyzeAllResponse)
def analyze_all_customers(db: Session = Depends(get_db)):
    service = RiskAnalysisService(db)
    results = service.analyze_all_customers(persist=True)
    return {
        "analyzed_count": len(results),
        "high_risk_count": sum(1 for item in results if item["risk_level"] == "高风险"),
        "medium_risk_count": sum(1 for item in results if item["risk_level"] == "中风险"),
        "low_risk_count": sum(1 for item in results if item["risk_level"] == "低风险"),
        "ranking": [
            {
                "customer_id": item["customer_id"],
                "company_name": item["company_name"],
                "industry": item["industry"],
                "plan": item["plan"],
                "mrr": item["mrr"],
                "contract_days_left": item["contract_days_left"],
                "health_score": item["health_score"],
                "risk_score": item["risk_score"],
                "risk_level": item["risk_level"],
                "priority_score": item["priority_score"],
                "main_reasons": item["main_reasons"],
                "explanation": item["explanation"],
            }
            for item in results
        ],
    }


@router.post("/analyze/{customer_id}", response_model=RiskAnalysisOut)
def analyze_customer(customer_id: str, db: Session = Depends(get_db)):
    service = RiskAnalysisService(db)
    try:
        return service.analyze_customer(customer_id=customer_id, persist=True)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/ranking", response_model=List[RiskRankingItem])
def get_risk_ranking(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    service = RiskAnalysisService(db)
    results = service.get_ranking(limit=limit)
    return [
        {
            "customer_id": item["customer_id"],
            "company_name": item["company_name"],
            "industry": item["industry"],
            "plan": item["plan"],
            "mrr": item["mrr"],
            "contract_days_left": item["contract_days_left"],
            "health_score": item["health_score"],
            "risk_score": item["risk_score"],
            "risk_level": item["risk_level"],
            "priority_score": item["priority_score"],
            "main_reasons": item["main_reasons"],
            "explanation": item["explanation"],
        }
        for item in results
    ]
