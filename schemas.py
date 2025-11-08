from pydantic import BaseModel, EmailStr
from datetime import datetime

# --- User Schemas ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


# --- Interaction Schemas ---
class InteractionCreate(BaseModel):
    text: str
    tone: str

class InteractionResponse(BaseModel):
    id: int
    text: str
    tone: str
    response: str
    created_at: datetime

    class Config:
        from_attributes = True
