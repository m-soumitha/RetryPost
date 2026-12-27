from app.api.webhooks import router as webhook_router
from fastapi import FastAPI

app = FastAPI(
    title="RetryPost",
    description="Reliable Webhook Delivery & Retry Platform",
    version="0.1.0",
)

app.include_router(webhook_router)


@app.get("/", tags=["General"])
def root():
    return {
        "project": "RetryPost",
        "message": "Reliable Webhook Delivery Platform",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health", tags=["General"])
def health_check():
    return {
        "status": "healthy",
        "service": "RetryPost",
    }