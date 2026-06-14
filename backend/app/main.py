from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.future import select
from dotenv import load_dotenv
import asyncio
import json
import os

from app.database import SessionLocal
from app.models import TestData
from app.routes import audit_logs, reports, test_data

load_dotenv()

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(test_data.router)
app.include_router(reports.router)
app.include_router(audit_logs.router)


@app.get("/")
def home():
    return {"message": "Aerospace Testing API is running!"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.websocket("/ws/test-data")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            async with SessionLocal() as session:
                result = await session.execute(
                    select(TestData).order_by(TestData.timestamp.desc()).limit(10)
                )
                rows = result.scalars().all()

                data = [
                    {
                        "id": row.id,
                        "test_name": row.test_name,
                        "timestamp": row.timestamp.isoformat(),
                        "temperature": row.temperature,
                        "speed": row.speed,
                        "altitude": row.altitude,
                        "passed": row.passed,
                    }
                    for row in rows
                ]

                await websocket.send_text(json.dumps(data))

            await asyncio.sleep(2)
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket Error: {e}")
