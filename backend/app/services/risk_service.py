from __future__ import annotations

import json
from typing import Any, Dict, List

from sqlalchemy.orm import Session, joinedload

from app.agents.contract_analysis_agent import ContractAnalysisAgent
from app.agents.customer_profile_agent import CustomerProfileAgent
from app.agents.churn_risk_agent import ChurnRiskAgent
from app.agents.manager_script_agent import ManagerScriptAgent
from app.agents.renewal_strategy_agent import RenewalStrategyAgent
from app.agents.risk_attribution_agent import RiskAttributionAgent
from app.agents.support_analysis_agent import SupportAnalysisAgent
from app.agents.usage_analysis_agent import UsageAnalysisAgent
from app.models import AgentTrace, Customer, RiskPrediction


class NotFoundError(Exception):
    pass


class RiskAnalysisService:
    """多 Agent 编排服务。"""

    def __init__(self, db: Session):
        self.db = db
        self.profile_agent = CustomerProfileAgent()
        self.usage_agent = UsageAnalysisAgent()
        self.support_agent = SupportAnalysisAgent()
        self.contract_agent = ContractAnalysisAgent()
        self.churn_risk_agent = ChurnRiskAgent()
        self.attribution_agent = RiskAttributionAgent()
        self.strategy_agent = RenewalStrategyAgent()
        self.script_agent = ManagerScriptAgent()

    def get_customer_bundle(self, customer_id: str) -> Customer:
        customer = (
            self.db.query(Customer)
            .options(
                joinedload(Customer.usage_metric),
                joinedload(Customer.support_summary),
                joinedload(Customer.contract),
            )
            .filter(Customer.customer_id == customer_id)
            .first()
        )
        if not customer:
            raise NotFoundError(f"Customer {customer_id} not found")
        if not customer.usage_metric or not customer.support_summary or not customer.contract:
            raise NotFoundError(f"Customer {customer_id} has incomplete data")
        return customer

    def analyze_customer(self, customer_id: str, persist: bool = True) -> Dict[str, Any]:
        customer = self.get_customer_bundle(customer_id)

        profile_result = self.profile_agent.run(
            customer,
            customer.usage_metric,
            customer.support_summary,
            customer.contract,
        )
        usage_result = self.usage_agent.run(customer, customer.usage_metric)
        support_result = self.support_agent.run(customer.support_summary)
        contract_result = self.contract_agent.run(customer.contract)

        risk_result = self.churn_risk_agent.run(
            profile_result,
            [usage_result, support_result, contract_result],
        )
        attribution_result = self.attribution_agent.run(risk_result)
        strategy_result = self.strategy_agent.run(profile_result, risk_result, attribution_result)
        script_result = self.script_agent.run(profile_result, risk_result, attribution_result, strategy_result)

        trace = {
            "profile_agent": profile_result,
            "usage_analysis_agent": usage_result,
            "support_analysis_agent": support_result,
            "contract_analysis_agent": contract_result,
            "churn_risk_agent": risk_result,
            "risk_attribution_agent": attribution_result,
            "renewal_strategy_agent": strategy_result,
            "manager_script_agent": script_result,
        }

        response = {
            "customer_id": customer.customer_id,
            "company_name": customer.company_name,
            "industry": customer.industry,
            "plan": customer.plan,
            "mrr": customer.mrr,
            "contract_days_left": profile_result["profile"]["contract_days_left"],
            "health_score": risk_result["health_score"],
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"],
            "priority_score": risk_result["priority_score"],
            "main_reasons": attribution_result["main_reasons"],
            "explanation": attribution_result["explanation"],
            "signals": risk_result["signals"],
            "recommended_actions": strategy_result["recommended_actions"],
            "manager_script": script_result["manager_script"],
            "email_draft": script_result["email_draft"],
            "agent_trace": trace,
        }

        if persist:
            self._persist_result(customer.customer_id, response)

        return response

    def analyze_all_customers(self, persist: bool = True) -> List[Dict[str, Any]]:
        customers = self.db.query(Customer.customer_id).all()
        results = [self.analyze_customer(customer_id=row[0], persist=persist) for row in customers]
        return sorted(results, key=lambda item: (item["risk_score"], item["priority_score"], item["mrr"]), reverse=True)

    def get_latest_prediction(self, customer_id: str) -> Dict[str, Any]:
        prediction = (
            self.db.query(RiskPrediction)
            .filter(RiskPrediction.customer_id == customer_id)
            .order_by(RiskPrediction.created_at.desc())
            .first()
        )
        if not prediction:
            return self.analyze_customer(customer_id=customer_id, persist=True)

        customer = self.get_customer_bundle(customer_id)
        return {
            "customer_id": customer.customer_id,
            "company_name": customer.company_name,
            "industry": customer.industry,
            "plan": customer.plan,
            "mrr": customer.mrr,
            "contract_days_left": (customer.contract.contract_end_date - prediction.created_at.date()).days,
            "health_score": prediction.health_score,
            "risk_score": prediction.risk_score,
            "risk_level": prediction.risk_level,
            "priority_score": prediction.priority_score,
            "main_reasons": json.loads(prediction.main_reasons),
            "explanation": prediction.explanation,
            "recommended_actions": json.loads(prediction.recommended_actions),
            "manager_script": prediction.manager_script,
        }

    def get_ranking(self, limit: int = 50) -> List[Dict[str, Any]]:
        results = self.analyze_all_customers(persist=False)
        return results[:limit]

    def get_latest_trace(self, customer_id: str) -> Dict[str, Any]:
        trace = (
            self.db.query(AgentTrace)
            .filter(AgentTrace.customer_id == customer_id)
            .order_by(AgentTrace.created_at.desc())
            .first()
        )
        if not trace:
            result = self.analyze_customer(customer_id=customer_id, persist=True)
            return {
                "customer_id": customer_id,
                "latest_trace": result["agent_trace"],
                "created_at": None,
            }

        return {
            "customer_id": customer_id,
            "latest_trace": json.loads(trace.trace_json),
            "created_at": trace.created_at,
        }

    def _persist_result(self, customer_id: str, result: Dict[str, Any]) -> None:
        prediction = RiskPrediction(
            customer_id=customer_id,
            health_score=result["health_score"],
            risk_score=result["risk_score"],
            risk_level=result["risk_level"],
            priority_score=result["priority_score"],
            main_reasons=json.dumps(result["main_reasons"], ensure_ascii=False),
            explanation=result["explanation"],
            recommended_actions=json.dumps(result["recommended_actions"], ensure_ascii=False),
            manager_script=result["manager_script"],
        )
        trace = AgentTrace(
            customer_id=customer_id,
            trace_json=json.dumps(result["agent_trace"], ensure_ascii=False, default=str),
        )
        self.db.add(prediction)
        self.db.add(trace)
        self.db.commit()
