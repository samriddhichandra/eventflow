from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.bookings import compat_router as booking_compat_router
from app.api.bookings import router as bookings_router
from app.api.events import router as events_router
from app.core.config import settings

app = FastAPI(
    title="EventFlow API",
    description="An event ticket booking platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(events_router)
app.include_router(bookings_router)
app.include_router(booking_compat_router)

# Assessment-compatible API namespace; existing unprefixed frontend routes remain supported.
app.include_router(auth_router, prefix="/api", include_in_schema=False)
app.include_router(events_router, prefix="/api", include_in_schema=False)
app.include_router(bookings_router, prefix="/api", include_in_schema=False)
app.include_router(booking_compat_router, prefix="/api", include_in_schema=False)


@app.get("/")
def home():
    return {"message": "Welcome to EventFlow API"}
