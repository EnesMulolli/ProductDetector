from fastapi import APIRouter, HTTPException, Depends
from auth.dependencies import get_current_user
from auth.role_dependencies import require_admin
import requests
from bs4 import BeautifulSoup
from db.db import get_connection

router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("/")
def scan_product(url: str, current_user=Depends(get_current_user)):
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Connection": "keep-alive",
        }

        session = requests.Session()
        response = session.get(url, headers=headers, timeout=10)

        # Some sites block bots
        if response.status_code in [403, 503]:
            title = "Product detected but site limits automated scanning"
        else:
            response.raise_for_status()

            # Detect captcha
            if "captcha" in response.text.lower() or "robot check" in response.text.lower():
                title = "Product detected but site limits automated scanning"
            else:
                soup = BeautifulSoup(response.text, "html.parser")
                title = "No title found"

                # Amazon
                amazon_title = soup.find(id="productTitle")
                if amazon_title:
                    title = amazon_title.get_text(strip=True)

                # OpenGraph
                if title == "No title found":
                    meta_title = soup.find("meta", property="og:title")
                    if meta_title and meta_title.get("content"):
                        title = meta_title["content"].strip()

                # Fallback HTML title
                if title == "No title found" and soup.title and soup.title.string:
                    title = soup.title.string.strip()

                # Final safety fallback
                if not title or len(title) < 5:
                    title = "Product detected but site limits automated scanning"

        # =========================
        # RISK ANALYSIS
        # =========================
        scam_keywords = [
            "free", "100% free", "winner", "claim now",
            "limited offer", "act now", "exclusive deal",
            "only today", "last chance", "discount 90",
            "cheap replica", "copy", "mirror quality",
            "no refund", "final sale"
        ]

        suspicious_domains = [
            ".xyz", ".top", ".shop", ".click", ".live",
            ".buzz", ".monster", ".win"
        ]

        risk_score = 0
        title_lower = (title or "").lower()
        url_lower = (url or "").lower()

        # ---- Title keyword scan ----
        for word in scam_keywords:
            if word in title_lower:
                risk_score += 15

        # ---- Suspicious domain scan ----
        for domain in suspicious_domains:
            if domain in url_lower:
                risk_score += 25

        # Too many numbers in URL
        digit_count = sum(c.isdigit() for c in url_lower)
        if digit_count > 15:
            risk_score += 15

        # Very long URL
        if len(url_lower) > 180:
            risk_score += 10

        # Cap score
        if risk_score > 100:
            risk_score = 100

        # =========================
        # RISK MESSAGE + COLOR
        # =========================
        if risk_score == 0:
            risk_message = "No risk found — product appears safe to buy"
            risk_color = "green"
        elif risk_score <= 40:
            risk_message = "Low risk — check reviews before buying"
            risk_color = "yellow"
        elif risk_score <= 70:
            risk_message = "Medium risk — proceed carefully"
            risk_color = "orange"
        else:
            risk_message = "High risk detected — avoid purchasing"
            risk_color = "red"

        # =========================
        # SAVE TO DATABASE
        # =========================
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO scans (product_url, product_title, risk_score, user_id)
            VALUES (?, ?, ?, ?)
        """, (url, title, risk_score, current_user["id"]))

        conn.commit()
        conn.close()

        # =========================
        # RESPONSE
        # =========================
        return {
            "product_title": title,
            "risk_score": risk_score,
            "risk_color": risk_color,
            "assessment": risk_message
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not fetch product page: {str(e)}"
        )


# =========================
# USER SCAN HISTORY
# =========================
@router.get("/history")
def scan_history(current_user=Depends(get_current_user)):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, product_url, product_title, risk_score, created_at
            FROM scans
            WHERE user_id = ?
            ORDER BY id DESC
        """, (current_user["id"],))

        rows = cursor.fetchall()
        conn.close()

        history = []

        for row in rows:
            history.append({
                "scan_id": row[0],
                "product_url": row[1],
                "product_title": row[2],
                "risk_score": row[3],
                "created_at": row[4]
            })

        return {"history": history}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# =========================
# USER STATISTICS
# =========================
@router.get("/stats")
def scan_stats(current_user=Depends(get_current_user)):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Total scans
        cursor.execute("""
            SELECT COUNT(*) FROM scans
            WHERE user_id = ?
        """, (current_user["id"],))
        total_scans = cursor.fetchone()[0]

        # Safe products
        cursor.execute("""
            SELECT COUNT(*) FROM scans
            WHERE user_id = ? AND risk_score = 0
        """, (current_user["id"],))
        safe_products = cursor.fetchone()[0]

        # Risky products
        cursor.execute("""
            SELECT COUNT(*) FROM scans
            WHERE user_id = ? AND risk_score > 0
        """, (current_user["id"],))
        risky_products = cursor.fetchone()[0]

        # Average risk score
        cursor.execute("""
            SELECT AVG(risk_score) FROM scans
            WHERE user_id = ?
        """, (current_user["id"],))
        avg_score = cursor.fetchone()[0]

        conn.close()

        if avg_score is None:
            avg_score = 0

        return {
            "total_scans": total_scans,
            "safe_products": safe_products,
            "risky_products": risky_products,
            "average_risk_score": round(avg_score, 2)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/admin/all-scans")
def get_all_scans(admin = Depends(require_admin)):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_id, product_url, product_title, risk_score, created_at
        FROM scans
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    results = []

    for row in rows:
        results.append({
            "user_id": row[0],
            "product_url": row[1],
            "product_title": row[2],
            "risk_score": row[3],
            "created_at": row[4]
        })

    return {"all_scans": results}