from sqlalchemy import Column, Integer, String, Float, CheckConstraint, DateTime
from app.db.database import Base
from datetime import datetime
import uuid

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    order_price = Column(Float, nullable=False)
    refunded_amount = Column(Float, default=0.0, nullable=False)

    __table_args__ = (
        CheckConstraint('order_price >= 0', name='check_order_price_positive'),
        CheckConstraint('refunded_amount >= 0', name='check_refunded_amount_positive'),
    )

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    agent_id = Column(String, default="agent-1", nullable=False)
    tool = Column(String, default="process_refund", nullable=False)
    amount = Column(Float, nullable=False)
    order_id = Column(String, nullable=False)
    status = Column(String, nullable=False) # BLOCKED, PAUSED, COMPLETED, RELEASED
