from fastapi import APIRouter, Depends, HTTPException
from db.db import get_connection
from auth.dependencies import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])


# ---------------------------------------------------
# ADMIN CHECK
# ---------------------------------------------------
def require_admin(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


# ---------------------------------------------------
# ADMIN STATS
# ---------------------------------------------------
@router.get("/stats")
def admin_stats(admin=Depends(require_admin)):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM scans")
    total_scans = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(risk_score) FROM scans")
    avg_score = cursor.fetchone()[0] or 0

    conn.close()

    return {
        "total_users": total_users,
        "total_scans": total_scans,
        "average_risk_score": round(avg_score, 2)
    }


# ---------------------------------------------------
# ALL SCANS (ADMIN VIEW)
# ---------------------------------------------------
@router.get("/scans")
def get_all_scans(admin=Depends(require_admin)):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT scans.id,
               users.email,
               scans.product_title,
               scans.product_url,
               scans.risk_score,
               scans.created_at
        FROM scans
        JOIN users ON scans.user_id = users.id
        ORDER BY scans.id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    scans = []
    for row in rows:
        scans.append({
            "id": row[0],
            "user_email": row[1],
            "product_title": row[2],
            "product_url": row[3],
            "risk_score": row[4],
            "created_at": row[5]
        })

    return {"scans": scans}


# ---------------------------------------------------
# GET ALL USERS
# ---------------------------------------------------
@router.get("/users")
def get_all_users(admin=Depends(require_admin)):

    conn = get_connection()
    cursor = conn.cursor()

    # ⚠️ removed created_at because your DB doesn't have it
    cursor.execute("""
        SELECT id, name, email, role
        FROM users
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    users = []
    for row in rows:
        users.append({
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "role": row[3],
        })

    return {"users": users}


# ---------------------------------------------------
# UPDATE USER ROLE
# ---------------------------------------------------
@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    role: str,
    admin=Depends(require_admin)
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET role=? WHERE id=?",
        (role, user_id)
    )

    conn.commit()
    conn.close()

    return {"message": "Role updated"}


# ---------------------------------------------------
# UPDATE USER INFO (NAME + EMAIL)
# ---------------------------------------------------
@router.put("/users/{user_id}")
def update_user(
    user_id: int,
    name: str,
    email: str,
    admin=Depends(require_admin)
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users
        SET name=?, email=?
        WHERE id=?
    """, (name, email, user_id))

    conn.commit()
    conn.close()

    return {"message": "User updated"}


# ---------------------------------------------------
# DELETE USER
# ---------------------------------------------------
@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin=Depends(require_admin)):

    conn = get_connection()
    cursor = conn.cursor()

    # delete scans first (important)
    cursor.execute("DELETE FROM scans WHERE user_id=?", (user_id,))

    cursor.execute("DELETE FROM users WHERE id=?", (user_id,))

    conn.commit()
    conn.close()

    return {"message": "User deleted"}