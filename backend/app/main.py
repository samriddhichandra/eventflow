from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.bookings import router as bookings_router
from app.api.events import router as events_router

app = FastAPI(
    title="EventFlow API",
    description="An event ticket booking platform",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)


@app.get("/")
def home():
    return {"message": "Welcome to EventFlow API"}
