from __future__ import annotations

from datetime import date, timedelta
import random
from typing import Dict, List

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from app.models import Contract, Customer, SupportSummary, UsageMetric


INDUSTRIES = ["电商", "教育", "金融科技", "企业服务", "医疗健康", "制造业", "游戏", "本地生活"]
PLANS = ["Starter", "Growth", "Business", "Enterprise"]
OWNERS = ["王经理", "李经理", "张经理", "赵经理", "陈经理"]


def generate_mock_data(n: int = 120, seed: int = 42) -> Dict[str, pd.DataFrame]:
    random.seed(seed)
    np.random.seed(seed)
    today = date.today()

    customers: List[dict] = []
    usage_metrics: List[dict] = []
    support_summaries: List[dict] = []
    contracts: List[dict] = []

    for i in range(1, n + 1):
        customer_id = f"CUST-{i:04d}"
        plan = random.choices(PLANS, weights=[0.25, 0.35, 0.25, 0.15])[0]
        plan_base_mrr = {
            "Starter": 1200,
            "Growth": 4500,
            "Business": 12000,
            "Enterprise": 35000,
        }[plan]

        seats = int(np.random.choice([10, 20, 30, 50, 80, 120, 200], p=[0.12, 0.18, 0.22, 0.2, 0.14, 0.09, 0.05]))
        mrr = max(500, int(np.random.normal(plan_base_mrr, plan_base_mrr * 0.25)))
        owner = random.choice(OWNERS)

        hidden_risk = random.choices(
            ["healthy", "usage_drop", "support_issue", "contract_close", "price_sensitive", "low_adoption"],
            weights=[0.40, 0.16, 0.14, 0.12, 0.09, 0.09],
        )[0]

        prev_login_days = int(np.random.randint(12, 31))
        login_days = max(0, min(30, int(np.random.normal(prev_login_days, 4))))
        prev_core_events = int(np.random.randint(80, 900))
        core_events = max(0, int(np.random.normal(prev_core_events, prev_core_events * 0.25)))
        key_user_active_days = int(np.random.randint(5, 25))
        api_calls = int(np.random.randint(100, 10000))
        workflow_runs = int(np.random.randint(5, 400))

        ticket_prev = int(np.random.poisson(3))
        ticket_count = int(np.random.poisson(4))
        critical_tickets = int(np.random.binomial(max(ticket_count, 1), 0.12))
        first_response = round(float(np.clip(np.random.normal(5, 4), 0.2, 24)), 1)
        resolution = round(float(np.clip(np.random.normal(32, 24), 2, 150)), 1)
        csat = round(float(np.clip(np.random.normal(4.2, 0.55), 1.0, 5.0)), 1)
        nps = int(np.clip(np.random.normal(35, 28), -100, 100))

        active_users = int(np.random.randint(max(1, seats // 5), seats + 1))
        contract_days = int(np.random.randint(15, 360))
        payment_delays = int(np.random.poisson(0.4))
        discount_rate = round(float(np.clip(np.random.normal(0.08, 0.08), 0, 0.4)), 2)
        last_qbr_days = int(np.random.randint(10, 180))
        procurement_complexity = random.choices(["低", "中", "高"], weights=[0.35, 0.45, 0.2])[0]
        expansion_potential = random.choice(["低", "中", "高"])

        latest_feedback = "整体使用正常，暂无明显问题。"

        if hidden_risk == "usage_drop":
            login_days = max(0, int(prev_login_days * np.random.uniform(0.25, 0.55)))
            core_events = max(0, int(prev_core_events * np.random.uniform(0.2, 0.55)))
            active_users = max(1, int(seats * np.random.uniform(0.08, 0.35)))
            key_user_active_days = int(np.random.randint(1, 7))
            latest_feedback = "最近团队使用频率下降，部分成员反馈暂时用不上。"

        elif hidden_risk == "support_issue":
            ticket_count = int(np.random.randint(8, 24))
            critical_tickets = int(np.random.randint(2, min(ticket_count, 8) + 1))
            first_response = round(float(np.random.uniform(8, 24)), 1)
            resolution = round(float(np.random.uniform(72, 160)), 1)
            csat = round(float(np.random.uniform(1.8, 3.3)), 1)
            nps = int(np.random.randint(-70, 5))
            latest_feedback = "客户反馈近期问题处理慢，希望尽快给出稳定解决方案。"

        elif hidden_risk == "contract_close":
            contract_days = int(np.random.randint(3, 45))
            if random.random() < 0.5:
                last_qbr_days = int(np.random.randint(100, 220))
            procurement_complexity = random.choice(["中", "高"])
            latest_feedback = "客户正在做预算评估，需要尽快确认续费方案。"

        elif hidden_risk == "price_sensitive":
            payment_delays = int(np.random.randint(2, 6))
            nps = int(np.random.randint(-20, 25))
            discount_rate = round(float(np.random.uniform(0.18, 0.38)), 2)
            expansion_potential = "低"
            latest_feedback = "客户认为价格偏高，希望对比其他替代方案。"

        elif hidden_risk == "low_adoption":
            active_users = max(1, int(seats * np.random.uniform(0.05, 0.25)))
            core_events = max(0, int(prev_core_events * np.random.uniform(0.2, 0.6)))
            workflow_runs = int(np.random.randint(0, 12))
            latest_feedback = "客户已购买较多席位，但内部推广不足。"

        company_name = _company_name(i)

        customers.append({
            "customer_id": customer_id,
            "company_name": company_name,
            "industry": random.choice(INDUSTRIES),
            "plan": plan,
            "mrr": mrr,
            "seats": seats,
            "active_users": active_users,
            "expansion_potential": expansion_potential,
            "owner_name": owner,
            "owner_email": f"{owner.lower()}@example.com",
        })

        usage_metrics.append({
            "customer_id": customer_id,
            "login_days_30d": login_days,
            "login_days_prev_30d": prev_login_days,
            "core_feature_events_30d": core_events,
            "core_feature_events_prev_30d": prev_core_events,
            "key_user_active_days_30d": key_user_active_days,
            "api_calls_30d": api_calls,
            "workflow_runs_30d": workflow_runs,
        })

        support_summaries.append({
            "customer_id": customer_id,
            "ticket_count_30d": ticket_count,
            "ticket_count_prev_30d": ticket_prev,
            "critical_tickets_30d": critical_tickets,
            "avg_first_response_hours": first_response,
            "avg_resolution_hours": resolution,
            "csat_score": csat,
            "nps": nps,
            "latest_feedback": latest_feedback,
        })

        contract_start = today - timedelta(days=int(np.random.randint(120, 700)))
        contract_end = today + timedelta(days=contract_days)

        contracts.append({
            "customer_id": customer_id,
            "contract_start_date": contract_start,
            "contract_end_date": contract_end,
            "renewal_owner": owner,
            "payment_delays_90d": payment_delays,
            "discount_rate": discount_rate,
            "last_qbr_days": last_qbr_days,
            "procurement_complexity": procurement_complexity,
        })

    return {
        "customers": pd.DataFrame(customers),
        "usage_metrics": pd.DataFrame(usage_metrics),
        "support_summaries": pd.DataFrame(support_summaries),
        "contracts": pd.DataFrame(contracts),
    }


def seed_database(db: Session, n: int = 120, seed: int = 42) -> None:
    if db.query(Customer).count() > 0:
        return

    data = generate_mock_data(n=n, seed=seed)

    for row in data["customers"].to_dict(orient="records"):
        db.add(Customer(**row))
    db.flush()

    for row in data["usage_metrics"].to_dict(orient="records"):
        db.add(UsageMetric(**row))

    for row in data["support_summaries"].to_dict(orient="records"):
        db.add(SupportSummary(**row))

    for row in data["contracts"].to_dict(orient="records"):
        db.add(Contract(**row))

    db.commit()


def _company_name(i: int) -> str:
    prefixes = ["星河", "云启", "青藤", "北辰", "极光", "万象", "远航", "智联", "松果", "凌云"]
    suffixes = ["科技", "数据", "网络", "智能", "信息", "软件", "数科", "云服"]
    return f"{random.choice(prefixes)}{random.choice(suffixes)}-{i:03d}"
