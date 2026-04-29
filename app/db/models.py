from sqlalchemy import Column, Integer, String, Float, CheckConstraint
from app.db.database import Base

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
