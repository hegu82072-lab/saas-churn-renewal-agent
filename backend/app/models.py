from __future__ import annotations

from datetime import datetime, date

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(32), primary_key=True, index=True)
    company_name = Column(String(128), nullable=False, index=True)
    industry = Column(String(64), nullable=False)
    plan = Column(String(64), nullable=False)
    mrr = Column(Integer, nullable=False)
    seats = Column(Integer, nullable=False)
    active_users = Column(Integer, nullable=False)
    expansion_potential = Column(String(32), nullable=False, default="中")
    owner_name = Column(String(64), nullable=False, default="客户成功经理")
    owner_email = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    usage_metric = relationship("UsageMetric", uselist=False, back_populates="customer", cascade="all, delete-orphan")
    support_summary = relationship("SupportSummary", uselist=False, back_populates="customer", cascade="all, delete-orphan")
    contract = relationship("Contract", uselist=False, back_populates="customer", cascade="all, delete-orphan")
    predictions = relationship("RiskPrediction", back_populates="customer", cascade="all, delete-orphan")
    traces = relationship("AgentTrace", back_populates="customer", cascade="all, delete-orphan")


class UsageMetric(Base):
    __tablename__ = "usage_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), ForeignKey("customers.customer_id"), nullable=False, unique=True)

    login_days_30d = Column(Integer, nullable=False)
    login_days_prev_30d = Column(Integer, nullable=False)
    core_feature_events_30d = Column(Integer, nullable=False)
    core_feature_events_prev_30d = Column(Integer, nullable=False)
    key_user_active_days_30d = Column(Integer, nullable=False)
    api_calls_30d = Column(Integer, nullable=False)
    workflow_runs_30d = Column(Integer, nullable=False)

    customer = relationship("Customer", back_populates="usage_metric")


class SupportSummary(Base):
    __tablename__ = "support_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), ForeignKey("customers.customer_id"), nullable=False, unique=True)

    ticket_count_30d = Column(Integer, nullable=False)
    ticket_count_prev_30d = Column(Integer, nullable=False)
    critical_tickets_30d = Column(Integer, nullable=False)
    avg_first_response_hours = Column(Float, nullable=False)
    avg_resolution_hours = Column(Float, nullable=False)
    csat_score = Column(Float, nullable=False)
    nps = Column(Integer, nullable=False)
    latest_feedback = Column(Text, nullable=True)

    customer = relationship("Customer", back_populates="support_summary")


class Contract(Base):
    __tablename__ = "contracts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), ForeignKey("customers.customer_id"), nullable=False, unique=True)

    contract_start_date = Column(Date, nullable=False)
    contract_end_date = Column(Date, nullable=False)
    renewal_owner = Column(String(64), nullable=False)
    payment_delays_90d = Column(Integer, nullable=False)
    discount_rate = Column(Float, nullable=False, default=0.0)
    last_qbr_days = Column(Integer, nullable=False)
    procurement_complexity = Column(String(32), nullable=False, default="中")

    customer = relationship("Customer", back_populates="contract")


class RiskPrediction(Base):
    __tablename__ = "risk_predictions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), ForeignKey("customers.customer_id"), nullable=False, index=True)

    health_score = Column(Integer, nullable=False)
    risk_score = Column(Integer, nullable=False)
    risk_level = Column(String(32), nullable=False)
    priority_score = Column(Float, nullable=False)
    main_reasons = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    recommended_actions = Column(Text, nullable=False)
    manager_script = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="predictions")


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String(32), ForeignKey("customers.customer_id"), nullable=False, index=True)
    trace_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer", back_populates="traces")
