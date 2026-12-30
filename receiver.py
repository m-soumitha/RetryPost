from fastapi import FastAPI, Request

app = FastAPI(title="RetryPost Test Receiver")


@app.get("/")
def home():
    return {"message": "RetryPost test receiver is running"}


@app.post("/webhook")
async def receive_webhook(request: Request):
    payload = await request.json()

    print("\nWebhook received!")
    print("Event ID:", payload.get("id"))
    print("Event Type:", payload.get("event_type"))
    print("Payload:", payload.get("payload"))

    return {"status": "received"}