from __future__ import annotations

from typing import Any, Dict, List

from app.agents.common import clamp, top_categories


class ChurnRiskAgent:
    """流失风险判断 Agent：综合信号强度、客户价值和合同状态计算风险等级。"""

    name = "流失风险判断 Agent"

    def run(self, profile_result: Dict[str, Any], signal_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        profile = profile_result["profile"]
        signals = []
        for result in signal_results:
            signals.extend(result.get("signals", []))

        raw_signal_score = sum(int(signal["severity"]) for signal in signals)

        # 商业优先级修正：高价值客户 + 临期客户优先级更高，但不直接夸大流失概率。
        risk_score = raw_signal_score
        if profile["mrr"] >= 20000 and profile["contract_days_left"] <= 60:
            risk_score += 8
        if profile["mrr"] >= 50000 and profile["contract_days_left"] <= 90:
            risk_score += 5

        risk_score = int(clamp(risk_score))
        health_score = int(clamp(100 - risk_score))

        if risk_score >= 70:
            risk_level = "高风险"
        elif risk_score >= 45:
            risk_level = "中风险"
        else:
            risk_level = "低风险"

        priority_score = risk_score * 0.75 + min(profile["mrr"] / 1000, 50) * 0.25
        if profile["contract_days_left"] <= 30:
            priority_score += 8
        elif profile["contract_days_left"] <= 60:
            priority_score += 4
        priority_score = round(float(clamp(priority_score)), 1)

        return {
            "agent": self.name,
            "risk_score": risk_score,
            "health_score": health_score,
            "risk_level": risk_level,
            "priority_score": priority_score,
            "main_reasons": top_categories(signals),
            "signals": signals,
            "raw_signal_score": raw_signal_score,
        }
