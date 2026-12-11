from fastapi import FastAPI

app = FastAPI(
    title="EventFlow API",
    description="An event ticket booking platform",
    version="1.0.0",
)


@app.get("/")
def home():
    return {"message": "Welcome to EventFlow API"}