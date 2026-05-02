from __future__ import annotations

from typing import Any, Dict, List


class RenewalStrategyAgent:
    """续费策略 Agent：根据归因结果生成可执行的续费跟进动作。"""

    name = "续费策略 Agent"

    def run(self, profile_result: Dict[str, Any], risk_result: Dict[str, Any], attribution_result: Dict[str, Any]) -> Dict[str, Any]:
        profile = profile_result["profile"]
        reasons: List[str] = attribution_result.get("main_reasons", [])
        actions: List[str] = []

        if "产品使用不足" in reasons:
            actions.append("安排一次 30 分钟使用诊断，确认低活跃团队、未启用席位和阻塞场景。")
            actions.append("为关键用户配置 7 天启用计划，重点推动登录频率、席位启用和核心流程恢复。")

        if "价值感不足" in reasons:
            actions.append("整理过去 90 天客户业务成果，准备 ROI 复盘材料，说明产品对效率、成本或收入的贡献。")
            actions.append("围绕客户核心业务场景重新设计使用路径，减少客户对非核心功能的干扰。")

        if "服务体验差" in reasons:
            actions.append("由客户成功经理联合技术支持发起服务补救，优先关闭严重工单并给出解决时间表。")
            actions.append("向客户同步问题复盘、责任边界和后续保障机制，降低客户对服务稳定性的担忧。")

        if "合同临期" in reasons:
            actions.append("在 48 小时内安排续费沟通，确认预算、采购流程、审批节点和关键决策人。")
            actions.append("准备标准续费方案和可选升级方案，避免只在合同到期前被动报价。")

        if "价格敏感" in reasons:
            actions.append("将报价拆分为基础续费、增购席位和高级能力三档，降低客户一次性预算压力。")
            actions.append("如客户价值较高，可提供有条件优惠，例如延长签约周期、案例共创或预付款。")

        if "客户关系风险" in reasons:
            actions.append("补做 QBR，重新确认客户业务目标、使用阻力、内部推动人和续费决策链。")
            actions.append("建立客户经理、业务负责人和技术负责人的三方沟通节奏，避免单点联系人失效。")

        if not actions:
            actions = [
                "保持常规客户成功节奏，每月跟进一次核心使用指标。",
                "在合同到期前 60 天启动续费确认，提前锁定预算和采购流程。",
            ]

        urgency = "立即跟进" if risk_result["risk_level"] == "高风险" else "本周跟进" if risk_result["risk_level"] == "中风险" else "持续观察"

        if profile["mrr"] >= 30000 and risk_result["risk_level"] in {"高风险", "中风险"}:
            actions.insert(0, "将客户加入重点续费保障名单，由客户成功负责人参与跟进。")

        return {
            "agent": self.name,
            "urgency": urgency,
            "recommended_actions": actions[:6],
        }
