from fastapi import FastAPI
from db.db import create_tables
from auth.auth_routes import router as auth_router
from routers.scan_routes import router as scan_router

app = FastAPI()

create_tables()

app.include_router(auth_router)
app.include_router(scan_router)

@app.get("/")
def root():
    return {"status": "API Running!"}
