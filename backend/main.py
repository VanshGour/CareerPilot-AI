"""FastAPI application entrypoint wiring middleware, health probes, and modular routers."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models  # noqa: F401 - ensures SQLAlchemy models are registered before create_all
from database import Base, engine
from routers import ai_tools, applications, auth, resumes

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Job Application Copilot",
    description="AI-powered resume analysis and career preparation platform",
    version="2.0.0",
)

allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://vansh-pilot.vercel.app",
]

if allowed_origins_env:
    for orig in allowed_origins_env.split(","):
        if orig.strip() and orig.strip() not in allowed_origins:
            allowed_origins.append(orig.strip())

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"^https://.*\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    """Root API welcome endpoint."""
    return {
        "message": "Welcome to AI Job Application Copilot API!",
        "version": "2.0.0",
        "database": "connected",
    }


@app.get("/health")
def health():
    """Service health check probe for uptime monitoring and container orchestration."""
    return {
        "status": "running",
        "project": "AI Job Application Copilot",
        "version": "2.0.0",
    }


app.include_router(auth.router)
app.include_router(resumes.router)
app.include_router(applications.router)
app.include_router(ai_tools.router)
