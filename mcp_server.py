from datetime import datetime, timedelta, timezone
from mcp.server import MCPServer
from app.db import fetch_recent_errors, get_connection, init_db

init_db()
mcp = MCPServer("ai-log-triage")


@mcp.tool()
def get_recent_errors(limit: int = 10) -> list[dict]:
    """Return the most recent error logs (status >= 400 or level ERROR)."""
    return fetch_recent_errors(limit=limit)


@mcp.tool()
def detect_error_spikes(window_minutes: int = 15) -> list[dict]:
    """Group error logs within the last N minutes by endpoint and status code."""
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=window_minutes)).isoformat()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT endpoint, status_code, message, COUNT(*) AS error_count
            FROM logs
            WHERE (status_code >= 400 OR level = 'ERROR')
              AND timestamp >= ?
            GROUP BY endpoint, status_code, message
            ORDER BY error_count DESC
            """,
            (cutoff,),
        ).fetchall()
    return [dict(row) for row in rows]


@mcp.tool()
def search_logs(keyword: str, limit: int = 20) -> list[dict]:
    """Search all logs where endpoint or message contains the given keyword."""
    pattern = f"%{keyword}%"
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT timestamp, level, endpoint, status_code, message
            FROM logs
            WHERE message LIKE ? OR endpoint LIKE ?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (pattern, pattern, limit),
        ).fetchall()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    mcp.run()
