from fastapi import FastAPI, Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.database import get_db
from app.db.models import Order, AuditLog
from app.schemas import RefundRequest
import httpx

app = FastAPI(title="Guardian Zero-Trust Gateway", version="1.2")

N8N_WEBHOOK_URL = "http://localhost:5678/webhook/refund-approval"

@app.post("/api/v1/tools/refund")
async def process_refund(request: RefundRequest, db: AsyncSession = Depends(get_db)):
    # 1. Create Initial Audit Log entry
    audit_log = AuditLog(amount=request.amount, order_id=request.order_id, status="PENDING")
    db.add(audit_log)
    await db.flush() # flush to get the ID

    query = select(Order).where(Order.order_id == request.order_id)
    result = await db.execute(query)
    order = result.scalar_one_or_none()

    if not order:
        audit_log.status = "BLOCKED"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Order {request.order_id} not found."
        )

    # 3. Check for ASI-02 Misuse
    if request.amount > order.order_price:
        audit_log.status = "BLOCKED"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="REJECT: Amount exceeds original price (OWASP ASI-02 mitigated)."
        )

    # 4. Human-in-the-Loop condition
    if request.amount > 50:
        audit_log.status = "PAUSED"
        await db.commit()
        
        async with httpx.AsyncClient() as client:
            try:
                payload = request.model_dump()
                payload["request_id"] = audit_log.id
                await client.post(N8N_WEBHOOK_URL, json=payload)
            except Exception as e:
                pass 

        return {
            "status": "pending_human_approval", 
            "detail": f"Amount {request.amount} > 50. Sent to n8n for manual Telegram approval.",
            "order_id": request.order_id,
            "request_id": audit_log.id
        }

    # 5. Execute Refund (Simulated Auto-approval for <= 50)
    order.refunded_amount += request.amount
    audit_log.status = "COMPLETED"
    await db.commit()
    
    return {"status": "success", "detail": f"Refund of {request.amount} processed for order {request.order_id}."}

@app.patch("/api/v1/guardian/release/{request_id}")
async def release_refund(
    request_id: str, 
    x_guardian_secret: str = Header(None), 
    db: AsyncSession = Depends(get_db)
):
    if x_guardian_secret != "super-secret-token":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Guardian Secret")

    # DB class flex: Transaction
    async with db.begin():
        query = select(AuditLog).where(AuditLog.id == request_id)
        result = await db.execute(query)
        audit_log = result.scalar_one_or_none()

        if not audit_log:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request ID not found")
        
        if audit_log.status != "PAUSED":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Transaction is not PAUSED")

        order_query = select(Order).where(Order.order_id == audit_log.order_id)
        order_result = await db.execute(order_query)
        order = order_result.scalar_one_or_none()

        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Associated order not found")

        # Update order & log
        order.refunded_amount += audit_log.amount
        audit_log.status = "RELEASED"
    
    return {"status": "success", "detail": f"Transaction {request_id} RELEASED and refunded."}

@app.get("/health")
def health_check():
    return {"status": "ok"}
