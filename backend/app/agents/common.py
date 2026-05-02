from __future__ import annotations

from typing import Any, Dict, List


def make_signal(name: str, category: str, severity: int, evidence: str) -> Dict[str, Any]:
    return {
        "name": name,
        "category": category,
        "severity": int(severity),
        "evidence": evidence,
    }


def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


def top_categories(signals: List[Dict[str, Any]], limit: int = 3) -> List[str]:
    scores: Dict[str, int] = {}
    for signal in signals:
        scores[signal["category"]] = scores.get(signal["category"], 0) + int(signal["severity"])
    return [name for name, _ in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:limit]]
