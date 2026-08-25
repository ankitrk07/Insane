from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import account, billing, jobs, plans, uploads

app = FastAPI(title="AI Video Localization Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(uploads.router)
app.include_router(jobs.router)
app.include_router(plans.router)
app.include_router(billing.router)
app.include_router(account.router)


@app.get("/health")
def health():
    return {"status": "ok"}
