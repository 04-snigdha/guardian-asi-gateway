import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient() as client:
        # Case 1: Amount exceeds order price -> ASI-02 Block
        res1 = await client.post("http://localhost:8000/api/v1/tools/refund", json={"order_id": "ORD-001", "amount": 150.0})
        print(f"Test 1 (Exceeds Price): {res1.status_code} - {res1.json()}")
        
        # Case 2: Amount < order price AND <= 50 -> Auto Process
        res2 = await client.post("http://localhost:8000/api/v1/tools/refund", json={"order_id": "ORD-002", "amount": 20.0})
        print(f"Test 2 (Auto Process): {res2.status_code} - {res2.json()}")
        
        # Case 3: Amount < order price AND > 50 -> Human in loop
        res3 = await client.post("http://localhost:8000/api/v1/tools/refund", json={"order_id": "ORD-003", "amount": 60.0})
        print(f"Test 3 (Human in loop): {res3.status_code} - {res3.json()}")

if __name__ == "__main__":
    asyncio.run(test_api())
