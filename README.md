🛡️ Product Risk Scanner — README
📌 Overview

Product Risk Scanner is a full-stack web application that helps users analyze online products (for example from AliExpress) and estimate whether they are safe or risky to buy.

The system allows:

👤 Users to create accounts and scan products

📊 Automatic risk scoring of products

📜 Scan history tracking

🧑‍💼 Admin management of users and platform statistics

The project is built as a learning project using:

FastAPI → Backend API

SQLite → Database

Streamlit → Frontend interface

JWT Authentication → Secure login system

🧠 What the App Does

A user pastes a product URL.

The backend analyzes product information.

A risk score is generated.

The scan is saved to the database.

Users can view their history.

Admins can manage users and view platform analytics.

👥 Demo Accounts (For Testing)

You can log in immediately using:

🔑 Admin Account

Email: admin@example.com

Password: admin

Role: admin


👤 Normal User

Email: enes@example.com

Password: enes

Role: user


⚙️ Installation & Setup

1️⃣ Clone the project

git clone <repo-url>

cd ProductDetector

2️⃣ Create virtual environment

python -m venv .venv


Activate:

Windows

.venv\Scripts\activate

3️⃣ Install dependencies

pip install -r requirements.txt

4️⃣ Run Backend (FastAPI)

uvicorn main:app --reload


Backend runs at:

http://127.0.0.1:8000
5️⃣ Run Frontend (Streamlit)

Open another terminal:

cd frontend

streamlit run app.py


Frontend opens automatically in your browser.

🧭 Application Navigation

After login you will see pages in the sidebar:

🔎 Scan

Paste product URL

Receive risk score

Save scan automatically

📜 History

Shows previous scans

Includes score and product info

📊 Statistics

Personal scan analytics

🧑‍💼 Admin Dashboard (Admin only)

Platform statistics

User management

Scan analytics

🧑‍💼 Admin Dashboard Explained

This is the control panel of the system.

You can:

✅ View total users

✅ View total scans

✅ See average risk score

✅ Manage users

✅ View all scans in a table


👥 How User Management Works (Important)


Many people get confused here — this explains it clearly.

Inside Admin Dashboard → Users Management you will see a table of users.

Each row represents one user.

✏️ Edit User Information

Change the Name or Email directly in the input fields.

Click 💾 Save Info.

The page reloads automatically.

Changes are saved in the database.

👉 Nothing happens until you press Save Info.

🔄 Change User Role

Select role from dropdown:

user

admin

Click Change Role

Page refreshes and role updates.

Example:

Promote a user → choose admin

Remove admin rights → choose user

🗑 Delete User

Click Delete User

User is permanently removed from database.

⚠️ This action cannot be undone.

📦 Scan Analytics (Admin)

Admins also see:

Table of all scans from all users

Risk score distribution chart

This helps monitor platform usage.

🔐 Authentication System

Registration creates a new user account.

Passwords are hashed using SHA256.

Login returns a JWT token.

Token is stored in Streamlit session state.

Admin routes are protected using role checking.

🗄 Database

SQLite database file:

product_detector.db

Contains tables such as:

users

scans

🧱 Project Structure (Simplified)

ProductDetector/

│
├── auth/           → authentication logic

├── db/             → database connection

├── routers/        → FastAPI endpoints

├── models/         → data models

├── frontend/

│   ├── pages/      → Streamlit pages

│   └── utils/api.py→ API communication

│
├── main.py         → FastAPI entry

└── product_detector.db


🚀 Learning Goals of This Project

This project demonstrates:

Fullstack architecture

REST API design

JWT authentication

Role-based access control

Admin dashboards

Streamlit multi-page apps

SQLite database usage

✅ Final Notes

Admin features only appear when logged in as admin.

Editing users requires pressing the correct action button.

Backend must always be running before starting Streamlit.

This project is designed for educational purposes.
