import requests

API_URL = "http://127.0.0.1:8000/auth"
BASE_URL = "http://127.0.0.1:8000"


# ---------------- AUTH ----------------
def login(email, password):
    return requests.post(
        f"{API_URL}/login",
        data={
            "username": email,
            "password": password
        },
        headers={
            "Content-Type": "application/x-www-form-urlencoded"
        }
    )

def register(name, email, password):
    return requests.post(
        f"{API_URL}/register",
        json={
            "name": name,
            "email": email,
            "password": password
        }
    )

# ---------------- USER SCAN ----------------
def scan_product(token, url):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.post(
        f"{BASE_URL}/scan/",
        params={"url": url},
        headers=headers
    )


def get_history(token):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.get(
        f"{BASE_URL}/scan/history",
        headers=headers
    )


def get_stats(token):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.get(
        f"{BASE_URL}/scan/stats",
        headers=headers
    )


# ---------------- ADMIN ----------------
def get_admin_stats(token):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.get(
        f"{BASE_URL}/admin/stats",
        headers=headers
    )


def get_all_scans(token):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.get(
        f"{BASE_URL}/admin/scans",
        headers=headers
    )


def get_users(token):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.get(
        f"{BASE_URL}/admin/users",
        headers=headers
    )


def update_user_role(token, user_id, role):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.put(
        f"{BASE_URL}/admin/users/{user_id}/role",
        params={"role": role},
        headers=headers
    )

def delete_user(token, user_id):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.delete(
        f"{BASE_URL}/admin/users/{user_id}",
        headers=headers
    )


def update_user(token, user_id, name, email):
    headers = {"Authorization": f"Bearer {token}"}

    return requests.put(
        f"{BASE_URL}/admin/users/{user_id}",
        params={
            "name": name,
            "email": email
        },
        headers=headers
    )