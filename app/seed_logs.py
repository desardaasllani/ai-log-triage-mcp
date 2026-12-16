from datetime import datetime, timedelta, timezone
from app.db import init_db, insert_log


def seed() -> None:
    init_db()
    now = datetime.now(timezone.utc)

    normal_logs = [
        ("INFO", "/health", 200, "Service healthy"),
        ("INFO", "/login", 200, "User authenticated"),
        ("INFO", "/products", 200, "Returned 24 items"),
        ("INFO", "/checkout", 200, "Checkout completed successfully"),
    ]

    for i in range(12):
        level, endpoint, status, msg = normal_logs[i % len(normal_logs)]
        ts = (now - timedelta(minutes=45 - i * 3)).isoformat()
        insert_log(level, endpoint, status, msg, timestamp=ts)

    # Simulate an error spike in the last 10 minutes
    for i in range(8):
        ts = (now - timedelta(minutes=9 - i)).isoformat()
        insert_log("ERROR", "/checkout", 500, "Database timeout during payment", timestamp=ts)

    for i in range(3):
        ts = (now - timedelta(minutes=7 - i)).isoformat()
        insert_log("ERROR", "/login", 401, "Invalid JWT signature", timestamp=ts)

    print("Seeded logs successfully")


if __name__ == "__main__":
    seed()
