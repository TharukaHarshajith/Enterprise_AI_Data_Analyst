from fastapi import FastAPI
from app.routes.analytics import router as analytics_router

app = FastAPI(
    title="Enterprise AI Analyst",
    version="1.0.0"
)

app.include_router(analytics_router)

@app.get("/")
async def root():
    return {"message": "Enterprise AI Analyst API Running"}