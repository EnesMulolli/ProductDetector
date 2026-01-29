from fastapi import FastAPI
from db.db import create_tables
from auth.auth_routes import router as auth_router

app = FastAPI()

create_tables()

app.include_router(auth_router)

@app.get("/")
def root():
    return {"status": "API Running!"}
