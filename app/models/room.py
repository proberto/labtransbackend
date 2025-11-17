"""
Modelo para Salas (ex: Sala 1, Sala 2, etc.)
"""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    description = Column(String, nullable=True)
    capacity = Column(Integer, nullable=True)  # Capacidade de pessoas
    is_active = Column(Boolean, default=True)
    
    # Relacionamentos
    location = relationship("Location", back_populates="rooms")
    reservations = relationship("Reservation", back_populates="room")

