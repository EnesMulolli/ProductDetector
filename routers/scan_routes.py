from fastapi import APIRouter, HTTPException, Depends
from auth.auth_utils import get_current_user
import requests
from bs4 import BeautifulSoup
from db.db import get_connection

router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("/")
def scan_product(url: str, current_user: dict = Depends(get_current_user)):
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.string if soup.title else "No title found"

        risk_score = 0

        if "cheap" in title.lower():
            risk_score += 30
        if "fake" in title.lower():
            risk_score += 50
        if "free" in title.lower():
            risk_score += 20
        if "limited offer" in title.lower():
            risk_score += 20

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
          INSERT INTO scans (product_url, product_title, risk_score, user_id)
           VALUES (?, ?, ?, ?),
        """, (url, title, risk_score, current_user["id"]))
        conn.commit()
        conn.close()

        return {
            "product_title": title,
            "risk_score": risk_score,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not fetch product page: {str(e)}")
