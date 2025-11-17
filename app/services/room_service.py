"""
Serviço para gerenciar Rooms (Salas)
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.room import Room
from app.models.location import Location
from app import schemas


class RoomService:
    @staticmethod
    def get_room(db: Session, room_id: int) -> Optional[Room]:
        return db.query(Room).filter(Room.id == room_id).first()
    
    @staticmethod
    def get_rooms(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        location_id: Optional[int] = None,
        active_only: bool = True
    ) -> List[Room]:
        query = db.query(Room)
        if active_only:
            query = query.filter(Room.is_active == True)
        if location_id:
            query = query.filter(Room.location_id == location_id)
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_room(db: Session, room: schemas.RoomCreate) -> Room:
        # Verificar se o local existe
        location = db.query(Location).filter(
            Location.id == room.location_id,
            Location.is_active == True
        ).first()
        if not location:
            raise ValueError("Local não encontrado ou inativo")
        
        # Verificar se já existe sala com mesmo nome no mesmo local
        existing = db.query(Room).filter(
            Room.name == room.name,
            Room.location_id == room.location_id
        ).first()
        if existing:
            raise ValueError("Já existe uma sala com este nome neste local")
        
        db_room = Room(**room.model_dump())
        db.add(db_room)
        db.commit()
        db.refresh(db_room)
        return db_room
    
    @staticmethod
    def update_room(
        db: Session,
        room_id: int,
        room_update: schemas.RoomUpdate
    ) -> Optional[Room]:
        db_room = RoomService.get_room(db, room_id)
        if not db_room:
            return None
        
        update_data = room_update.model_dump(exclude_unset=True)
        
        # Verificar se o local existe (se foi alterado)
        if "location_id" in update_data:
            location = db.query(Location).filter(
                Location.id == update_data["location_id"],
                Location.is_active == True
            ).first()
            if not location:
                raise ValueError("Local não encontrado ou inativo")
        
        # Verificar se o novo nome já existe no local (se foi alterado)
        if "name" in update_data or "location_id" in update_data:
            name = update_data.get("name", db_room.name)
            location_id = update_data.get("location_id", db_room.location_id)
            existing = db.query(Room).filter(
                Room.name == name,
                Room.location_id == location_id,
                Room.id != room_id
            ).first()
            if existing:
                raise ValueError("Já existe uma sala com este nome neste local")
        
        for field, value in update_data.items():
            setattr(db_room, field, value)
        
        db.commit()
        db.refresh(db_room)
        return db_room
    
    @staticmethod
    def delete_room(db: Session, room_id: int) -> Optional[Room]:
        db_room = RoomService.get_room(db, room_id)
        if not db_room:
            return None
        
        # Verificar se há reservas associadas
        if db_room.reservations:
            raise ValueError("Não é possível excluir sala com reservas associadas. Desative a sala ao invés de excluir.")
        
        db.delete(db_room)
        db.commit()
        return db_room

