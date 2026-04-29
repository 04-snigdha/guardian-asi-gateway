import httpx
import asyncio
from sqlalchemy import create_engine
import pandas as pd

async def test_release():
    # 1. get the request_id of the paused transaction
    engine = create_engine("postgresql://guardian_user:guardian_password@localhost:5432/guardian_db")
    df = pd.read_sql("SELECT id FROM audit_logs WHERE status = 'PAUSED'", engine)
    
    if not df.empty:
        request_id = df.iloc[0]['id']
        async with httpx.AsyncClient() as client:
            headers = {"X-Guardian-Secret": "super-secret-token"}
            res = await client.patch(f"http://localhost:8000/api/v1/guardian/release/{request_id}", headers=headers)
            print(f"Release response: {res.status_code} - {res.json()}")
    else:
        print("No PAUSED transactions found.")

if __name__ == "__main__":
    asyncio.run(test_release())
