"""
AI Virtual Presentation System — Python Backend
================================================
FastAPI server handling:
  - Auth (JWT + BCrypt + SQLite)
  - Slide upload/serving
  - Real-time gesture prediction via WebSocket
"""

import os
import json
import shutil
from pathlib import Path
from typing import List

from fastapi import (FastAPI, HTTPException, Depends, UploadFile, File,
                     WebSocket, WebSocketDisconnect, Header, status)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db, User
from auth import hash_password, verify_password, create_token, verify_token
from gesture_service import gesture_service

# ── App Setup ──
app = FastAPI(title="AI Virtual Presentation System", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Slides directory
SLIDES_DIR = Path("slides")
SLIDES_DIR.mkdir(exist_ok=True)

# Mount static files for slides
app.mount("/slides", StaticFiles(directory=str(SLIDES_DIR)), name="slides")


# ── Request/Response Models ──
class AuthRequest(BaseModel):
    username: str
    password: str

class AuthResponse(BaseModel):
    token: str
    username: str


# ── Auth Helper ──
def get_current_user(authorization: str = Header(None)):
    """Extract and verify JWT from Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid token")
    token = authorization.split(" ")[1]
    return verify_token(token)


# ═══════════════════════════════════════════════
#  AUTH ENDPOINTS
# ═══════════════════════════════════════════════

@app.post("/api/auth/signup", response_model=AuthResponse)
def signup(req: AuthRequest, db: Session = Depends(get_db)):
    """Register a new user."""
    # Check if username exists
    existing = db.query(User).filter(User.username == req.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    # Create user
    user = User(username=req.username, hashed_password=hash_password(req.password))
    db.add(user)
    db.commit()

    token = create_token(req.username)
    return AuthResponse(token=token, username=req.username)


@app.post("/api/auth/login", response_model=AuthResponse)
def login(req: AuthRequest, db: Session = Depends(get_db)):
    """Authenticate and return JWT."""
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_token(req.username)
    return AuthResponse(token=token, username=req.username)


@app.get("/api/auth/verify")
def verify(username: str = Depends(get_current_user)):
    """Verify that the current JWT is valid."""
    return {"valid": True, "username": username}


# ═══════════════════════════════════════════════
#  SLIDE MANAGEMENT ENDPOINTS
# ═══════════════════════════════════════════════

@app.post("/api/upload")
async def upload_slides(
    file: UploadFile = File(...),
    username: str = Depends(get_current_user)
):
    """Upload a slide image. Clears old slides first."""
    # Clear existing slides
    for old_file in SLIDES_DIR.iterdir():
        old_file.unlink()

    # Save new file
    file_path = SLIDES_DIR / file.filename
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"message": "Upload successful", "filename": file.filename}


@app.post("/api/upload-multiple")
async def upload_multiple_slides(
    files: List[UploadFile] = File(...),
    username: str = Depends(get_current_user)
):
    """Upload multiple slide images."""
    # Clear existing slides
    for old_file in SLIDES_DIR.iterdir():
        old_file.unlink()

    filenames = []
    for file in files:
        file_path = SLIDES_DIR / file.filename
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        filenames.append(file.filename)

    return {"message": f"Uploaded {len(filenames)} slides", "filenames": filenames}


@app.get("/api/current-state")
def get_current_state(username: str = Depends(get_current_user)):
    """Get list of uploaded slide filenames."""
    slides = sorted([
        f.name for f in SLIDES_DIR.iterdir()
        if f.suffix.lower() in ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp')
    ])
    return {"slides": slides}


# ═══════════════════════════════════════════════
#  GESTURE PREDICTION — WebSocket (Low Latency)
# ═══════════════════════════════════════════════

@app.websocket("/ws/predict")
async def websocket_predict(websocket: WebSocket):
    """
    WebSocket endpoint for real-time gesture prediction.
    Client sends: base64-encoded image frame
    Server responds: JSON {gesture, action, confidence}
    """
    await websocket.accept()
    print("[*] WebSocket client connected")

    try:
        while True:
            # Receive base64 frame from client
            data = await websocket.receive_text()

            # Remove data URL prefix if present
            if "," in data:
                data = data.split(",", 1)[1]

            # Run prediction
            result = gesture_service.predict(data)

            # Send result back
            await websocket.send_json(result)

    except WebSocketDisconnect:
        print("[*] WebSocket client disconnected")
    except Exception as e:
        print(f"[!] WebSocket error: {e}")


# ═══════════════════════════════════════════════
#  GESTURE PREDICTION — REST (Fallback)
# ═══════════════════════════════════════════════

class PredictRequest(BaseModel):
    image: str  # base64 encoded image

@app.post("/api/predict")
def predict_gesture(req: PredictRequest):
    """
    REST endpoint for gesture prediction (fallback if WebSocket unavailable).
    """
    image_data = req.image
    if "," in image_data:
        image_data = image_data.split(",", 1)[1]

    result = gesture_service.predict(image_data)
    return result


# ═══════════════════════════════════════════════
#  MODEL INFO
# ═══════════════════════════════════════════════

@app.get("/api/model-info")
def model_info():
    """Get info about the loaded gesture model."""
    return {
        "model_loaded": gesture_service.is_ready(),
        "classes": gesture_service.class_names,
        "actions": gesture_service.action_map,
        "img_size": gesture_service.img_size
    }


@app.get("/")
def root():
    return {"message": "AI Virtual Presentation API", "version": "2.0",
            "model_ready": gesture_service.is_ready()}


# ═══════════════════════════════════════════════
#  STARTUP
# ═══════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    print("\n[*] Starting AI Virtual Presentation Backend...")
    print(f"[*] Slides directory: {SLIDES_DIR.absolute()}")
    print(f"[*] Model status: {'[+] Loaded' if gesture_service.is_ready() else '[!] Not loaded'}")
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
