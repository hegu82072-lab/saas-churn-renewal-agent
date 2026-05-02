from __future__ import annotations

from sqlalchemy.orm import Session, joinedload

from app.models import Customer


class CustomerService:
    def __init__(self, db: Session):
        self.db = db

    def list_customers(self, limit: int = 100, offset: int = 0):
        return (
            self.db.query(Customer)
            .options(
                joinedload(Customer.usage_metric),
                joinedload(Customer.support_summary),
                joinedload(Customer.contract),
            )
            .offset(offset)
            .limit(limit)
            .all()
        )

    def get_customer(self, customer_id: str):
        return (
            self.db.query(Customer)
            .options(
                joinedload(Customer.usage_metric),
                joinedload(Customer.support_summary),
                joinedload(Customer.contract),
            )
            .filter(Customer.customer_id == customer_id)
            .first()
        )
