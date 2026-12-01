from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.config.database import check_connection, client
from app.routes.products import router as products_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not check_connection():
        raise RuntimeError("MongoDB connection failed on startup.")
    try:
        yield
    finally:
        client.close()

app = FastAPI(
    title="Shopping Cart API",
    description="API for managing a shopping cart using FastAPI and MongoDB.",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def root():
    return {"message": "Hello World!"}

@app.get("/health", tags=["Health Check"])
async def health_check():
    if not check_connection():
        raise HTTPException(status_code=503, detail="MongoDB connection failed.")

    return {"status": "healthy", "message": "MongoDB connection successful."}

app.include_router(products_router)