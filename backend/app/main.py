from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.primer_design import router as primer_design_router

app = FastAPI(title="Primer Design System", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(primer_design_router, prefix="/api")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
