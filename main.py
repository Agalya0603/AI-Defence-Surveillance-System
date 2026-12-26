from pathlib import Path

from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles

from auth.admin_routes import router as admin_router
from offline.sync_routes import router as offline_sync_router

from auth.auth_routes import (
    router as auth_router,
    require_roles
)


BASE_DIR = Path(__file__).resolve().parent
PWA_DIR = BASE_DIR / "pwa"
OFFLINE_DIR = BASE_DIR / "offline"


app = FastAPI(
    title="AI Defence Surveillance and Soldier Assistance System",
    description="AI-powered surveillance and decision support platform",
    version="1.0.0"
)


# Existing authentication routes
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(offline_sync_router)


# PWA static files
app.mount(
    "/pwa",
    StaticFiles(directory=str(PWA_DIR), html=True),
    name="pwa"
)

app.mount(
    "/offline",
    StaticFiles(directory=str(OFFLINE_DIR)),
    name="offline"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Defence Surveillance and Soldier Assistance System",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/admin/dashboard")
def admin_dashboard(
    current_user=Depends(require_roles("ADMIN"))
):
    return {
        "message": "Admin access granted",
        "username": current_user["username"],
        "role": current_user["role"]
    }

@app.get("/reviewer/dashboard")
def reviewer_dashboard(
    current_user=Depends(require_roles("ADMIN", "REVIEWER"))
):
    return {
        "message": "Reviewer dashboard access granted",
        "username": current_user["username"],
        "role": current_user["role"]
    }