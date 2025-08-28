from fastapi import FastAPI
from .api import auth, reservations, guests

app = FastAPI(
    title="Hotel Management API",
    description="Multi-tenant hotel management system with Row Level Security",
)

app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(reservations.router, prefix="/reservations", tags=["reservations"])
app.include_router(guests.router, prefix="/guests", tags=["guests"])


@app.get("/")
async def root():
    return {"message": "Hotel Management API with Row Level Security"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
