import os
import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from common import add_observability

SERVICES = {
    "users": os.getenv("USERS_URL", "http://users:8000"),
    "orders": os.getenv("ORDERS_URL", "http://orders:8000"),
}
app = FastAPI(title="gateway")
add_observability(app, "gateway")


@app.get("/readyz")
def readyz():
    return {"status": "ready"}


@app.api_route("/api/{service}", methods=["GET", "POST"])
async def proxy(service: str, request: Request):
    if service not in SERVICES:
        raise HTTPException(404, "unknown service")
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.request(
                request.method, f"{SERVICES[service]}/{service}",
                content=await request.body(),
                headers={"content-type": "application/json"})
    except httpx.HTTPError:
        raise HTTPException(502, f"{service} unavailable")
    return Response(r.content, r.status_code, media_type="application/json")
