from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import Base, engine
from .routers import cycle_settings, sleep_entries, stats, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DreamNotes API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router)
app.include_router(sleep_entries.router)
app.include_router(stats.router)
app.include_router(cycle_settings.router)


@app.get("/health")
def health():
    return {"status": "ok"}
