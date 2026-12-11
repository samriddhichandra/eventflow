from fastapi import FastAPI

from app.api.auth import router as auth_router

app = FastAPI(
    title="EventFlow API",
    description="An event ticket booking platform",
    version="1.0.0",
)

app.include_router(auth_router)


@app.get("/")
def home():
    return {"message": "Welcome to EventFlow API"}
