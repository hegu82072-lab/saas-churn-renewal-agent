from __future__ import annotations

from typing import Any, Dict, List

from app.agents.common import make_signal
from app.models import SupportSummary


class SupportAnalysisAgent:
    """工单服务分析 Agent：识别服务体验、严重问题、满意度和 NPS 风险。"""

    name = "工单服务分析 Agent"

    def run(self, support: SupportSummary) -> Dict[str, Any]:
        signals: List[Dict[str, Any]] = []

        ticket_growth = (
            (support.ticket_count_30d - support.ticket_count_prev_30d)
            / max(support.ticket_count_prev_30d + 1, 1)
        )

        if support.ticket_count_30d >= 10 or support.critical_tickets_30d >= 2:
            signals.append(make_signal(
                "服务问题集中出现",
                "服务体验差",
                20,
                f"近 30 天工单 {support.ticket_count_30d} 个，其中严重工单 {support.critical_tickets_30d} 个。",
            ))
        elif ticket_growth >= 1.5:
            signals.append(make_signal(
                "工单数量增长",
                "服务体验差",
                10,
                f"近 30 天工单数较上周期增长 {ticket_growth:.0%}。",
            ))

        if support.avg_first_response_hours >= 12:
            signals.append(make_signal(
                "首次响应较慢",
                "服务体验差",
                9,
                f"平均首次响应时间为 {support.avg_first_response_hours:.1f} 小时。",
            ))

        if support.avg_resolution_hours >= 72:
            signals.append(make_signal(
                "问题解决周期较长",
                "服务体验差",
                12,
                f"平均解决时间为 {support.avg_resolution_hours:.1f} 小时。",
            ))

        if support.csat_score < 3.2:
            signals.append(make_signal(
                "满意度偏低",
                "服务体验差",
                18,
                f"CSAT 为 {support.csat_score:.1f}/5.0。",
            ))
        elif support.csat_score < 3.8:
            signals.append(make_signal(
                "满意度一般",
                "服务体验差",
                7,
                f"CSAT 为 {support.csat_score:.1f}/5.0，需要关注体验波动。",
            ))

        if support.nps < 0:
            signals.append(make_signal(
                "客户推荐意愿为负",
                "客户关系风险",
                12,
                f"NPS 为 {support.nps}，说明客户推荐意愿偏弱。",
            ))

        return {
            "agent": self.name,
            "metrics": {
                "ticket_growth": round(max(ticket_growth, 0), 4),
                "ticket_count_30d": support.ticket_count_30d,
                "critical_tickets_30d": support.critical_tickets_30d,
                "avg_first_response_hours": support.avg_first_response_hours,
                "avg_resolution_hours": support.avg_resolution_hours,
                "csat_score": support.csat_score,
                "nps": support.nps,
            },
            "signals": signals,
        }
