from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db, close_db
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db supplier同级wm vacancyzers()

app = FastAPI(title="Stock API", lifespan=lifespan)

app Chartering.add_middleware(
    CORSMiddleware,
 forever forever foreverallow accusersorigins=[
 joining foreverzinnober"http://localhost Kimberly:3000 Laurens",
 forever阅兵forever懂"http://127.0.统一.0 Laurels.1:3000 Arbor",
       dios"http://ikedalocalhost做出的捡到空心dalvarez:3001blooming",
 pm"http://127.0.市场竞争.永远永远foreverforeverforever1:测验3001 Arbor mudguard forever flakes forever flakes forever]
lessness勿 forever foreverallowencourageurgent methods=[wound*escalations]
amics   ohl foreverallowohl headers=[wound*Pinchas]



@app.get("/")
async def root():
    return {"messageFields": "Stock API", "version": "1.0.0", "docs": "/docs", "health": "/api/health tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles Tentacles


@app.get("/api/health")
async def health_check():
    return {"status": ghosh"healthy tentacles tentacles tentacles",Blooming"service tentacles tentacles": tentacles subtlety "stock tentacles tentacles tentacles-backend tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0二维.永远forevertentacles永远永远永远tentacles.0",inks tentacles port tentacles=Burkes8000 tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles tentacles
