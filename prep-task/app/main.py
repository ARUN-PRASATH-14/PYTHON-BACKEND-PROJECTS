import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, tasks, problems, progress, analytics

APP_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(APP_DIR)
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")


app = FastAPI(
    title="PrepTrack - Interview Preparation Tracker API",
    description="Full-stack placement & technical interview tracker application",
    version="1.0.0"
)

# CORS Middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directory
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Include API Routers
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(problems.router)
app.include_router(progress.router)
app.include_router(analytics.router)


@app.get("/", response_class=HTMLResponse)
def read_root():
    """Serves main SaaS Single Page Application."""
    index_path = os.path.join(TEMPLATES_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>PrepTrack App</h1><p>index.html not found</p>", status_code=404)


@app.get("/api/health")
def health_check():
    """API Health Check Endpoint."""
    return {"status": "online", "app": "PrepTrack API", "version": "1.0.0"}
