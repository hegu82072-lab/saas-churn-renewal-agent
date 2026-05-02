from __future__ import annotations

from sqlalchemy.orm import Session

from app.services.risk_service import RiskAnalysisService


class DashboardService:
    def __init__(self, db: Session):
        self.db = db
        self.risk_service = RiskAnalysisService(db)

    def summary(self):
        ranking = self.risk_service.get_ranking(limit=10000)
        total = len(ranking)
        high = sum(1 for item in ranking if item["risk_level"] == "高风险")
        medium = sum(1 for item in ranking if item["risk_level"] == "中风险")
        low = sum(1 for item in ranking if item["risk_level"] == "低风险")
        risk_mrr = sum(item["mrr"] for item in ranking if item["risk_level"] in {"高风险", "中风险"})
        avg_health = round(sum(item["health_score"] for item in ranking) / max(total, 1), 2)

        return {
            "total_customers": total,
            "high_risk_customers": high,
            "medium_risk_customers": medium,
            "low_risk_customers": low,
            "risk_mrr": risk_mrr,
            "average_health_score": avg_health,
            "risk_distribution": {
                "高风险": high,
                "中风险": medium,
                "低风险": low,
            },
        }
