from __future__ import annotations

from typing import Any, Dict, List


class ManagerScriptAgent:
    """客户经理话术 Agent：生成跟进话术和续费邮件草稿。"""

    name = "客户经理话术 Agent"

    def run(
        self,
        profile_result: Dict[str, Any],
        risk_result: Dict[str, Any],
        attribution_result: Dict[str, Any],
        strategy_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        profile = profile_result["profile"]
        reasons: List[str] = attribution_result.get("main_reasons", [])
        reason_text = "、".join(reasons) if reasons else "当前使用状态整体稳定"
        first_action = strategy_result["recommended_actions"][0]

        manager_script = (
            f"{profile['company_name']}您好，我们最近复盘了贵司的产品使用、服务工单和合同状态，"
            f"发现当前主要需要关注的是：{reason_text}。这些信号不代表贵司一定会停止续费，"
            f"但说明现在比较适合提前介入，把使用价值、服务问题和续费计划梳理清楚。"
            f"我建议我们先{first_action}，这样可以在续费沟通前把关键问题处理掉。"
        )

        email_draft = (
            f"主题：关于 {profile['company_name']} 续费前使用复盘与支持计划\n\n"
            f"您好，\n\n"
            f"我们近期对贵司的使用情况和服务记录做了一次复盘，当前系统识别到的重点关注方向是：{reason_text}。\n\n"
            f"为了避免这些问题影响后续续费和业务使用效果，我们建议优先推进以下事项：\n"
            + "\n".join([f"{idx + 1}. {action}" for idx, action in enumerate(strategy_result["recommended_actions"][:4])])
            + "\n\n如果方便的话，我们可以本周安排一次 30 分钟沟通，先确认当前业务目标、使用阻力和续费推进节奏。\n\n"
            f"谢谢。\n{profile['owner_name']}"
        )

        return {
            "agent": self.name,
            "manager_script": manager_script,
            "email_draft": email_draft,
        }
