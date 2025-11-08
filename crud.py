from sqlalchemy.orm import Session
from . import models, schemas
from .services.auth_service import hash_password, verify_password

def register_user(db: Session, data: schemas.UserCreate):
    if db.query(models.User).filter(models.User.email == data.email).first():
        return None
    user = models.User(
        username=data.username,
        email=data.email,
        password=hash_password(data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def login_user(db: Session, data: schemas.UserLogin):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.password):
        return None
    return user

def create_interaction(db: Session, request: schemas.InteractionCreate, response_text: str, email: str = None):
    entry = models.Interaction(text=request.text, tone=request.tone, response=response_text, user_email=email)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry

def get_user_history(db: Session, email: str):
    return db.query(models.Interaction).filter(models.Interaction.user_email == email).all()

def get_all_interactions(db: Session):
    return db.query(models.Interaction).order_by(models.Interaction.created_at.desc()).all()
