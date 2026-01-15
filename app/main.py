from fastapi import FastAPI
from app import models
from app.database import engine
from app.routes import router

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Employee Management API")

app.include_router(router)

@app.get("/")
def root():
    return {"message": "Employee API is running"}
