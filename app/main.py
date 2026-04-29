from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.database import get_db
from app.db.models import Order
from app.schemas import RefundRequest
import httpx

app = FastAPI(title="Guardian Zero-Trust Gateway", version="1.2")

# Webhook URL for n8n (mocked for now, to be implemented in Phase 5)
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/refund-approval"

@app.post("/api/v1/tools/refund")
async def process_refund(request: RefundRequest, db: AsyncSession = Depends(get_db)):
    # 1. Schema Validation is handled automatically by Pydantic v2.
    
    # 2. Out-of-Band (OOB) Validation against PostgreSQL source of truth
    query = select(Order).where(Order.order_id == request.order_id)
    result = await db.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Order {request.order_id} not found."
        )

    # 3. Check for ASI-02 Misuse
    if request.amount > order.order_price:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="REJECT: Amount exceeds original price (OWASP ASI-02 mitigated)."
        )

    # 4. Human-in-the-Loop condition (Phase 5 logic)
    if request.amount > 50:
        # Trigger webhook to n8n (Mock Telegram human approval)
        async with httpx.AsyncClient() as client:
            try:
                # We catch errors just in case n8n is not fully configured yet
                response = await client.post(N8N_WEBHOOK_URL, json=request.model_dump())
            except Exception as e:
                pass # Silently fail for MVP if n8n is down

        return {
            "status": "pending_human_approval", 
            "detail": f"Amount {request.amount} > 50. Sent to n8n for manual Telegram approval.",
            "order_id": request.order_id
        }

    # 5. Execute Refund (Simulated Auto-approval for <= 50)
    order.refunded_amount += request.amount
    await db.commit()
    
    return {"status": "success", "detail": f"Refund of {request.amount} processed for order {request.order_id}."}

@app.get("/health")
def health_check():
    return {"status": "ok"}
