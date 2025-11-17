"""
Modelo para Locais (ex: Auditório Principal, Bloco A, etc.)
"""
from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Relacionamento com salas
    rooms = relationship("Room", back_populates="location", cascade="all, delete-orphan")

