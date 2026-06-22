from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.clients import router as clients_router
from app.api.routes.rules import router as rules_router
from app.api.routes.check import router as check_router
from app.api.routes.analytics import router as analytics_router



app = FastAPI(title="RateShield")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status":"ok"}

app.include_router(clients_router)
app.include_router(rules_router)
app.include_router(check_router)
app.include_router(analytics_router)
