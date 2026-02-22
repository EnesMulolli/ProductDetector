from fastapi import APIRouter, Depends
from auth.dependencies import get_current_user
from db.db import get_connection

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/")
def get_dashboard(current_user=Depends(get_current_user)):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM scans WHERE user_id=?",
        (current_user["id"],)
    )
    total_scans = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM scans WHERE user_id=? AND risk_score=0",
        (current_user["id"],)
    )
    safe = cursor.fetchone()[0]

    cursor.execute(
        """SELECT COUNT(*) FROM scans
           WHERE user_id=? AND risk_score BETWEEN 1 AND 40""",
        (current_user["id"],)
    )
    suspicious = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM scans WHERE user_id=? AND risk_score > 70",
        (current_user["id"],)
    )
    dangerous = cursor.fetchone()[0]

    conn.close()

    return {
        "total_scans": total_scans,
        "safe_products": safe,
        "suspicious_products": suspicious,
        "dangerous_products": dangerous
    }

@router.get("/recent")
def get_recent_scans(current_user=Depends(get_current_user)):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_title, product_url, risk_score
        FROM scans
        WHERE user_id=?
        ORDER BY id DESC
        LIMIT 5
    """, (current_user["id"],))

    rows = cursor.fetchall()
    conn.close()

    recent_scans = []

    for row in rows:
        risk_score = row[2]

        # human readable status
        if risk_score == 0:
            status = "✅ Safe to buy"
        elif risk_score <= 40:
            status = "⚠️ Suspicious"
        else:
            status = "🚨 High Risk"

        recent_scans.append({
            "title": row[0],
            "url": row[1],
            "risk_score": risk_score,
            "status": status
        })

    return {
        "recent_scans": recent_scans
    }
