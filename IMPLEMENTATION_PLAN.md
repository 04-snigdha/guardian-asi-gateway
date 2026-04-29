# Implementation Plan - Project Guardian (v1.2)

## Phase 1: Environment & Persistence Setup
- [x] Create GitHub repository `guardian-asi-gateway`
- [x] Establish persistence logging (`logs/MISSION_LOG.md`, `IMPLEMENTATION_PLAN.md`, `TASK_LIST.md`)
- [x] Draft initial `ARCHITECTURE.md` (Mermaid)

## Phase 2: Database Layer (PostgreSQL)
- [x] Implement ACID-compliant transactions.
- [x] Define robust schema with SQL constraints (e.g., `CHECK (refund_amount >= 0)`).
- [x] Create seed data for orders.

## Phase 3: Zero-Trust Gateway (FastAPI)
- [x] Setup FastAPI skeleton.
- [x] Integrate Pydantic v2 for strict schema validation.
- [x] Create endpoint to intercept `process_refund` tool calls.

## Phase 4: Out-of-Band (OOB) Logic
- [x] Connect Gateway to PostgreSQL.
- [x] Implement query to compare requested refund amount against original `order_price`.
- [x] Apply logic to block if `amount > order_price` (OWASP ASI-02).

## Phase 5: Human-in-the-Loop (n8n & Telegram)
- [x] Add condition: trigger webhook if `amount > 50`.
- [x] Implement webhook routing to local/cloud n8n instance.
- [x] Set up basic mock for Telegram human approval.

## Phase 6: 2026 Audit Standard Validation
- [x] Finalize logging mechanisms.
- [x] Run security scenarios testing the MVP (The "Refund Protector").
