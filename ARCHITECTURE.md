# Guardian Architecture

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Gateway as Guardian FastAPI
    participant DB as PostgreSQL (OOB Truth)
    participant N8N as n8n Webhook
    participant Human as Telegram (Human-in-Loop)

    Agent->>Gateway: Tool Call: process_refund(order_id, amount)
    Gateway->>Gateway: Schema Validation (Pydantic v2)
    Gateway->>DB: Query original order_price
    DB-->>Gateway: order_price
    alt amount > order_price
        Gateway-->>Agent: REJECT: Amount exceeds original price (ASI-02)
    else amount <= order_price
        alt amount > 50
            Gateway->>N8N: Webhook for manual approval
            N8N->>Human: Request Approval
            Human-->>N8N: Approve/Deny
            N8N-->>Gateway: Result
            alt Approved
                Gateway-->>Agent: EXECUTE: Refund Processed
            else Denied
                Gateway-->>Agent: REJECT: Human Denied
            end
        else amount <= 50
            Gateway-->>Agent: EXECUTE: Refund Processed (Auto)
        end
    end
```
