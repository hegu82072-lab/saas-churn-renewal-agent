from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CustomerBase(BaseModel):
    customer_id: str
    company_name: str
    industry: str
    plan: str
    mrr: int
    seats: int
    active_users: int
    expansion_potential: str
    owner_name: str
    owner_email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class UsageMetricOut(BaseModel):
    login_days_30d: int
    login_days_prev_30d: int
    core_feature_events_30d: int
    core_feature_events_prev_30d: int
    key_user_active_days_30d: int
    api_calls_30d: int
    workflow_runs_30d: int

    model_config = ConfigDict(from_attributes=True)


class SupportSummaryOut(BaseModel):
    ticket_count_30d: int
    ticket_count_prev_30d: int
    critical_tickets_30d: int
    avg_first_response_hours: float
    avg_resolution_hours: float
    csat_score: float
    nps: int
    latest_feedback: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ContractOut(BaseModel):
    contract_start_date: date
    contract_end_date: date
    renewal_owner: str
    payment_delays_90d: int
    discount_rate: float
    last_qbr_days: int
    procurement_complexity: str

    model_config = ConfigDict(from_attributes=True)


class CustomerDetailOut(CustomerBase):
    usage_metric: Optional[UsageMetricOut] = None
    support_summary: Optional[SupportSummaryOut] = None
    contract: Optional[ContractOut] = None


class SignalOut(BaseModel):
    name: str
    category: str
    severity: int
    evidence: str


class RiskAnalysisOut(BaseModel):
    customer_id: str
    company_name: str
    industry: str
    plan: str
    mrr: int
    contract_days_left: int
    health_score: int
    risk_score: int
    risk_level: str
    priority_score: float
    main_reasons: List[str]
    explanation: str
    signals: List[SignalOut]
    recommended_actions: List[str]
    manager_script: str
    agent_trace: Dict[str, Any]


class RiskRankingItem(BaseModel):
    customer_id: str
    company_name: str
    industry: str
    plan: str
    mrr: int
    contract_days_left: int
    health_score: int
    risk_score: int
    risk_level: str
    priority_score: float
    main_reasons: List[str]
    explanation: str


class DashboardSummary(BaseModel):
    total_customers: int
    high_risk_customers: int
    medium_risk_customers: int
    low_risk_customers: int
    risk_mrr: int
    average_health_score: float
    risk_distribution: Dict[str, int]


class RenewalRecommendationOut(BaseModel):
    customer_id: str
    company_name: str
    risk_level: str
    main_reasons: List[str]
    recommended_actions: List[str]
    manager_script: str
    email_draft: str


class AgentTraceOut(BaseModel):
    customer_id: str
    latest_trace: Dict[str, Any]
    created_at: datetime


class AnalyzeAllResponse(BaseModel):
    analyzed_count: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    ranking: List[RiskRankingItem]
