from __future__ import annotations

from typing import Any, Dict, List


class RiskAttributionAgent:
    """风险归因 Agent：把分散信号汇总成风险来源和证据链。"""

    name = "风险归因 Agent"

    def run(self, risk_result: Dict[str, Any]) -> Dict[str, Any]:
        signals: List[Dict[str, Any]] = risk_result.get("signals", [])

        category_scores: Dict[str, int] = {}
        category_evidence: Dict[str, List[str]] = {}
        for signal in signals:
            category = signal["category"]
            category_scores[category] = category_scores.get(category, 0) + int(signal["severity"])
            category_evidence.setdefault(category, []).append(signal["evidence"])

        ranked_categories = sorted(category_scores.items(), key=lambda item: item[1], reverse=True)
        main_reasons = [name for name, _ in ranked_categories[:3]]

        if not signals:
            explanation = "当前没有明显异常信号，客户使用、服务和合同状态整体稳定。"
        else:
            reason_text = "、".join(main_reasons)
            evidence_text = "；".join([signal["evidence"] for signal in signals[:5]])
            explanation = f"主要风险集中在{reason_text}，关键证据包括：{evidence_text}"

        return {
            "agent": self.name,
            "main_reasons": main_reasons,
            "category_scores": category_scores,
            "category_evidence": category_evidence,
            "explanation": explanation,
        }
