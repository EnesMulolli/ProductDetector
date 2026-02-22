from fastapi import FastAPI
from db.db import create_tables
from auth.auth_routes import router as auth_router
from routers.scan_routes import router as scan_router
from routers.dashboard_routes import router as dashboard_router
from routers.admin_routes import router as admin_router

app = FastAPI()

create_tables()

app.include_router(dashboard_router)

app.include_router(auth_router)
app.include_router(scan_router)

app.include_router(admin_router)

@app.get("/")
def root():
    return {"status": "API Running!"}
