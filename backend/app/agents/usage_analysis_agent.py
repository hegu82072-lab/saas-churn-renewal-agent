from __future__ import annotations

from typing import Any, Dict, List

from app.agents.common import make_signal
from app.models import Customer, UsageMetric


class UsageAnalysisAgent:
    """使用行为分析 Agent：识别活跃度、核心功能、席位启用和关键用户风险。"""

    name = "使用行为分析 Agent"

    def run(self, customer: Customer, usage: UsageMetric) -> Dict[str, Any]:
        signals: List[Dict[str, Any]] = []

        login_drop_rate = (
            (usage.login_days_prev_30d - usage.login_days_30d)
            / max(usage.login_days_prev_30d, 1)
        )
        feature_drop_rate = (
            (usage.core_feature_events_prev_30d - usage.core_feature_events_30d)
            / max(usage.core_feature_events_prev_30d, 1)
        )
        seat_usage_rate = customer.active_users / max(customer.seats, 1)

        if login_drop_rate >= 0.45:
            signals.append(make_signal(
                "登录活跃度明显下降",
                "产品使用不足",
                22,
                f"近 30 天登录天数从 {usage.login_days_prev_30d} 天下降到 {usage.login_days_30d} 天，下降 {login_drop_rate:.0%}。",
            ))
        elif login_drop_rate >= 0.25:
            signals.append(make_signal(
                "登录活跃度下降",
                "产品使用不足",
                12,
                f"近 30 天登录天数下降 {login_drop_rate:.0%}。",
            ))

        if feature_drop_rate >= 0.50:
            signals.append(make_signal(
                "核心功能使用明显下降",
                "价值感不足",
                25,
                f"核心功能使用次数从 {usage.core_feature_events_prev_30d} 次下降到 {usage.core_feature_events_30d} 次，下降 {feature_drop_rate:.0%}。",
            ))
        elif feature_drop_rate >= 0.30:
            signals.append(make_signal(
                "核心功能使用下降",
                "价值感不足",
                14,
                f"核心功能使用次数下降 {feature_drop_rate:.0%}。",
            ))

        if seat_usage_rate < 0.25:
            signals.append(make_signal(
                "席位启用率过低",
                "产品使用不足",
                18,
                f"购买 {customer.seats} 个席位，仅 {customer.active_users} 个席位近期活跃，启用率为 {seat_usage_rate:.0%}。",
            ))
        elif seat_usage_rate < 0.45:
            signals.append(make_signal(
                "席位启用率偏低",
                "产品使用不足",
                9,
                f"席位启用率为 {seat_usage_rate:.0%}，存在扩散不足风险。",
            ))

        if usage.key_user_active_days_30d <= 4:
            signals.append(make_signal(
                "关键用户活跃不足",
                "客户关系风险",
                13,
                f"关键用户近 30 天仅活跃 {usage.key_user_active_days_30d} 天，可能影响内部推动。",
            ))

        if usage.workflow_runs_30d < 10 and customer.plan in {"Business", "Enterprise"}:
            signals.append(make_signal(
                "自动化工作流使用不足",
                "价值感不足",
                10,
                f"客户为 {customer.plan} 套餐，但近 30 天工作流运行仅 {usage.workflow_runs_30d} 次。",
            ))

        return {
            "agent": self.name,
            "metrics": {
                "login_drop_rate": round(max(login_drop_rate, 0), 4),
                "core_feature_drop_rate": round(max(feature_drop_rate, 0), 4),
                "seat_usage_rate": round(seat_usage_rate, 4),
                "key_user_active_days_30d": usage.key_user_active_days_30d,
                "api_calls_30d": usage.api_calls_30d,
                "workflow_runs_30d": usage.workflow_runs_30d,
            },
            "signals": signals,
        }
