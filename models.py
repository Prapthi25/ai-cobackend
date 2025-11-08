from sqlalchemy import Column, Integer, String, Text, DateTime, func
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    tone = Column(String(50), nullable=False)
    response = Column(Text, nullable=False)
    user_email = Column(String(120))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
