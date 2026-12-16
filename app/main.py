from fastapi import FastAPI, HTTPException
from app.db import init_db, insert_log, fetch_recent_errors

app = FastAPI(title="AI Log-Triage Mock Service")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health_check() -> dict:
    insert_log("INFO", "/health", 200, "Service healthy")
    return {"status": "ok"}


@app.get("/checkout")
def checkout(fail: bool = False) -> dict:
    if fail:
        insert_log("ERROR", "/checkout", 500, "Database timeout during payment")
        raise HTTPException(status_code=500, detail="Database timeout")
    insert_log("INFO", "/checkout", 200, "Checkout completed successfully")
    return {"status": "paid"}


@app.get("/logs/errors")
def get_errors(limit: int = 10) -> list[dict]:
    return fetch_recent_errors(limit=limit)
