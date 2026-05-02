from __future__ import annotations

from datetime import date
from typing import Any, Dict, List

from app.agents.common import make_signal
from app.models import Contract


class ContractAnalysisAgent:
    """合同商业分析 Agent：识别合同临期、付款延迟、价格敏感和采购复杂度风险。"""

    name = "合同商业分析 Agent"

    def run(self, contract: Contract) -> Dict[str, Any]:
        signals: List[Dict[str, Any]] = []
        days_left = (contract.contract_end_date - date.today()).days

        if days_left <= 30:
            signals.append(make_signal(
                "合同即将到期",
                "合同临期",
                22,
                f"距离合同到期仅 {days_left} 天，续费推进窗口很短。",
            ))
        elif days_left <= 60:
            signals.append(make_signal(
                "合同进入续费窗口",
                "合同临期",
                10,
                f"距离合同到期 {days_left} 天，需要启动续费确认。",
            ))

        if contract.payment_delays_90d >= 2:
            signals.append(make_signal(
                "付款延迟较多",
                "价格敏感",
                13,
                f"近 90 天出现 {contract.payment_delays_90d} 次付款延迟。",
            ))

        if contract.discount_rate >= 0.25:
            signals.append(make_signal(
                "历史折扣较高",
                "价格敏感",
                8,
                f"当前合同折扣率为 {contract.discount_rate:.0%}，续费时可能继续要求价格让步。",
            ))

        if contract.last_qbr_days >= 120:
            signals.append(make_signal(
                "长期未做业务复盘",
                "客户关系风险",
                8,
                f"距离上次 QBR 已过去 {contract.last_qbr_days} 天。",
            ))

        if contract.procurement_complexity == "高" and days_left <= 90:
            signals.append(make_signal(
                "采购流程复杂",
                "合同临期",
                8,
                "客户采购复杂度高，且已进入续费推进期，需要提前确认审批链。",
            ))

        return {
            "agent": self.name,
            "metrics": {
                "contract_days_left": days_left,
                "payment_delays_90d": contract.payment_delays_90d,
                "discount_rate": contract.discount_rate,
                "last_qbr_days": contract.last_qbr_days,
                "procurement_complexity": contract.procurement_complexity,
            },
            "signals": signals,
        }
