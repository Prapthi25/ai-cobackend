from fastapi import FastAPI, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv
import os, httpx

# ✅ FIXED IMPORT PATH
from backend.services.image_service import generate_ai_image
from backend.services.ollama_service import generate_ai_response
from backend import models, schemas, crud
from backend.database import SessionLocal, engine

# Load environment variables
load_dotenv()
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Co-Writer Backend")

# -------------------------
# ⚙️ CORS Configuration
# -------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# 🧩 Database Dependency
# -------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------
# 🌐 Root Endpoint
# -------------------------
@app.get("/")
def home():
    return {"message": "AI Co-Writer Backend (Optimized for Speed ⚡)"}

# -------------------------
# 👤 User APIs
# -------------------------
@app.post("/api/register", response_model=schemas.UserResponse)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    user = crud.register_user(db, data)
    if not user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return user

@app.post("/api/login")
def login(data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.login_user(db, data)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"message": "Login successful", "user": user}

# -------------------------
# ✍️ AI Co-Writer
# -------------------------
class CoWriteRequest(BaseModel):
    text: str
    tone: Optional[str] = None

@app.post("/api/coWrite")
async def co_write(req: CoWriteRequest):
    """AI-assisted co-writing"""
    if not req.text or not req.text.strip():
        raise HTTPException(status_code=400, detail="Text prompt cannot be empty")

    try:
        response = await generate_ai_response(req.text, req.tone)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

# -------------------------
# 🤝 Human + AI Co-Creation
# -------------------------
@app.post("/api/human-ai-coCreate", response_model=schemas.InteractionResponse)
async def human_ai_co_create(request: schemas.InteractionCreate, db: Session = Depends(get_db)):
    try:
        context = """
        Problem Statement:
        Innovative Solution for Human + AI: Co-Creation for the Future
        Tagline: Build with AI, not just for AI.

        Focus:
        Create tools or copilots that amplify human potential — 
        whether in creativity, productivity, or learning.

        Ideas:
          • AI that learns your coding style and suggests refactors.
          • Co-creative art, story, or design companions.
          • Personalized AI tutors that adapt to your pace and tone.

        Judging Focus: Innovation | Human-AI Interaction | Real-World Utility
        """

        prompt = f"""{context}

        Now, write a detailed and practical solution 
        in a {request.tone} tone based on this idea: "{request.text}"
        """

        response_text = await generate_ai_response(prompt, request.tone)
        entry = crud.create_interaction(db, request, response_text)

        return {
            "id": entry.id,
            "text": request.text,
            "tone": request.tone,
            "response": response_text,
            "created_at": entry.created_at,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -------------------------
# 📜 History
# -------------------------
@app.get("/api/history", response_model=list[schemas.InteractionResponse])
def get_history(db: Session = Depends(get_db)):
    return crud.get_all_interactions(db)

# -------------------------
# 🧠 System Status
# -------------------------
@app.get("/api/status")
async def status():
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {e}"

    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get("http://127.0.0.1:11434/api/tags")
            ollama_status = "ok" if r.status_code == 200 else f"error: {r.status_code}"
    except Exception as e:
        ollama_status = f"error: {e}"

    return {
        "database": db_status,
        "ollama": ollama_status,
        "model": os.getenv("LLM_MODEL", "tinyllama"),
    }

# -------------------------
# 🎨 AI Image Generator
# -------------------------
app.mount("/generated_images", StaticFiles(directory="backend/generated_images"), name="generated_images")

class ImagePrompt(BaseModel):
    prompt: str

@app.post("/api/generate-image")
async def create_image(data: ImagePrompt):
    """Generate image using JSON body."""
    image_url = generate_ai_image(data.prompt)
    return {"message": "Image generated successfully", "url": image_url}
