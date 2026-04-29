import asyncio
from app.db.database import engine, Base, AsyncSessionLocal
from app.db.models import Order

async def seed_data():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    async with AsyncSessionLocal() as session:
        # Seed test orders
        orders = [
            Order(order_id="ORD-001", customer_name="Alice", order_price=100.0, refunded_amount=0.0),
            Order(order_id="ORD-002", customer_name="Bob", order_price=45.0, refunded_amount=0.0), # Under 50 limit
            Order(order_id="ORD-003", customer_name="Charlie", order_price=200.0, refunded_amount=0.0),
        ]
        session.add_all(orders)
        await session.commit()
        print("Database seeded successfully with test orders.")

if __name__ == "__main__":
    asyncio.run(seed_data())
