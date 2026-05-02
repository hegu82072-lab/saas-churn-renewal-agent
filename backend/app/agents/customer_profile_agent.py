from __future__ import annotations

from datetime import date
from typing import Any, Dict

from app.models import Contract, Customer, SupportSummary, UsageMetric


class CustomerProfileAgent:
    """客户画像 Agent：整合客户基础信息、商业价值、合同状态和使用状态。"""

    name = "客户画像 Agent"

    def run(
        self,
        customer: Customer,
        usage: UsageMetric,
        support: SupportSummary,
        contract: Contract,
    ) -> Dict[str, Any]:
        today = date.today()
        contract_days_left = (contract.contract_end_date - today).days
        seat_usage_rate = customer.active_users / max(customer.seats, 1)

        profile = {
            "customer_id": customer.customer_id,
            "company_name": customer.company_name,
            "industry": customer.industry,
            "plan": customer.plan,
            "mrr": customer.mrr,
            "seats": customer.seats,
            "active_users": customer.active_users,
            "seat_usage_rate": round(seat_usage_rate, 4),
            "expansion_potential": customer.expansion_potential,
            "owner_name": customer.owner_name,
            "owner_email": customer.owner_email,
            "contract_end_date": contract.contract_end_date.isoformat(),
            "contract_days_left": contract_days_left,
            "payment_delays_90d": contract.payment_delays_90d,
            "discount_rate": contract.discount_rate,
            "last_qbr_days": contract.last_qbr_days,
            "procurement_complexity": contract.procurement_complexity,
            "csat_score": support.csat_score,
            "nps": support.nps,
        }

        return {
            "agent": self.name,
            "profile": profile,
            "summary": (
                f"{customer.company_name} 属于{customer.industry}行业，当前套餐为 {customer.plan}，"
                f"MRR 为 {customer.mrr}，合同剩余 {contract_days_left} 天，"
                f"席位启用率为 {seat_usage_rate:.0%}。"
            ),
        }
