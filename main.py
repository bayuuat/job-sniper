import sqlite3
import pandas as pd
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os

app = FastAPI()

# Enable CORS for the Next.js frontend (which will run on port 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = "/home/bayuuat/.hermes/job_tracker.db"

class StatusUpdate(BaseModel):
    status: str

class BulkStatusUpdate(BaseModel):
    job_ids: list[str]
    status: str

def get_jobs_df():
    try:
        conn = sqlite3.connect(DB_PATH)
        query = "SELECT * FROM jobs ORDER BY discovered_at DESC"
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Error reading database: {e}")
        return pd.DataFrame()

@app.get("/api/jobs")
async def get_jobs(
    limit: Optional[int] = Query(None, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    df = get_jobs_df()
    if df.empty:
        return {"jobs": [], "total": 0}
    total = len(df)
    if limit is None:
        return {"jobs": df.to_dict(orient="records"), "total": total}
    page_df = df.iloc[offset : offset + limit]
    return {
        "jobs": page_df.to_dict(orient="records"),
        "total": total,
        "limit": limit,
        "offset": offset,
    }

@app.post("/api/jobs/{job_id}/status")
async def update_job_status(job_id: str, update: StatusUpdate):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE jobs SET status = ? WHERE job_id = ?", (update.status, job_id))
        conn.commit()
        conn.close()
        return {"success": True, "status": update.status}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics")
async def get_analytics():
    try:
        conn = sqlite3.connect(DB_PATH)
        
        # 1. Trend: Jobs per day (last 14 days)
        trend_query = """
            SELECT date(discovered_at) as date, COUNT(*) as count 
            FROM jobs 
            WHERE discovered_at >= date('now', '-14 days')
            GROUP BY date(discovered_at)
            ORDER BY date(discovered_at)
        """
        trend_df = pd.read_sql_query(trend_query, conn)
        
        # 2. Platform distribution
        platform_query = "SELECT platform, COUNT(*) as count FROM jobs GROUP BY platform"
        platform_df = pd.read_sql_query(platform_query, conn)
        
        # 3. Status distribution
        status_query = "SELECT status, COUNT(*) as count FROM jobs GROUP BY status"
        status_df = pd.read_sql_query(status_query, conn)

        # 4. Jobs discovered in the last 24 hours (for dashboard card)
        recent_query = """
            SELECT COUNT(*) as count FROM jobs
            WHERE datetime(discovered_at) >= datetime('now', '-1 day')
        """
        recent_df = pd.read_sql_query(recent_query, conn)
        recent_discovery_24h = int(recent_df["count"].iloc[0]) if not recent_df.empty else 0
        
        conn.close()
        
        return {
            "trend": {
                "labels": trend_df['date'].tolist(), 
                "data": trend_df['count'].tolist()
            },
            "platform": {
                "labels": platform_df['platform'].tolist(), 
                "data": platform_df['count'].tolist()
            },
            "status": {
                "labels": status_df['status'].tolist(), 
                "data": status_df['count'].tolist()
            },
            "recent_discovery_24h": recent_discovery_24h,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.post("/api/jobs/bulk-status")
async def bulk_update_job_status(update: BulkStatusUpdate):
    try:
        if not update.job_ids:
            return {"success": True, "updated": 0}
            
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Create placeholders for the IN clause
        placeholders = ','.join(['?'] * len(update.job_ids))
        query = f"UPDATE jobs SET status = ? WHERE job_id IN ({placeholders})"
        
        params = [update.status] + update.job_ids
        cursor.execute(query, params)
        
        conn.commit()
        updated_count = cursor.rowcount
        conn.close()
        
        return {"success": True, "updated": updated_count, "status": update.status}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))