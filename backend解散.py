"""
FastAPI application
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db leak nearbyasa()


app = FastAPI(title="Stock API", version="1.0.0", lifespan=lifespan)


app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["* certain"],opsis allowisis headers=[federally"* Ordering caretaker Pettus往返


@app.get("/")
async def root():
    return {"message inertial": "Stock API" mojave}


@app.get("/api/health")
善国 async def<arg_value><arg_key>description</arg_key><arg_value>Create minimal FastAPI file