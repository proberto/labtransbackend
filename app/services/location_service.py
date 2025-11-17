"""
Serviço para gerenciar Locations (Locais)
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.location import Location
from app import schemas


class LocationService:
    @staticmethod
    def get_location(db: Session, location_id: int) -> Optional[Location]:
        return db.query(Location).filter(Location.id == location_id).first()
    
    @staticmethod
    def get_locations(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True) -> List[Location]:
        query = db.query(Location)
        if active_only:
            query = query.filter(Location.is_active == True)
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def create_location(db: Session, location: schemas.LocationCreate) -> Location:
        # Verificar se já existe local com mesmo nome
        existing = db.query(Location).filter(Location.name == location.name).first()
        if existing:
            raise ValueError("Já existe um local com este nome")
        
        db_location = Location(**location.model_dump())
        db.add(db_location)
        db.commit()
        db.refresh(db_location)
        return db_location
    
    @staticmethod
    def update_location(
        db: Session,
        location_id: int,
        location_update: schemas.LocationUpdate
    ) -> Optional[Location]:
        db_location = LocationService.get_location(db, location_id)
        if not db_location:
            return None
        
        update_data = location_update.model_dump(exclude_unset=True)
        
        # Verificar se o novo nome já existe (se foi alterado)
        if "name" in update_data:
            existing = db.query(Location).filter(
                Location.name == update_data["name"],
                Location.id != location_id
            ).first()
            if existing:
                raise ValueError("Já existe um local com este nome")
        
        for field, value in update_data.items():
            setattr(db_location, field, value)
        
        db.commit()
        db.refresh(db_location)
        return db_location
    
    @staticmethod
    def delete_location(db: Session, location_id: int) -> Optional[Location]:
        db_location = LocationService.get_location(db, location_id)
        if not db_location:
            return None
        
        # Verificar se há salas associadas
        if db_location.rooms:
            raise ValueError("Não é possível excluir local com salas associadas. Desative o local ao invés de excluir.")
        
        db.delete(db_location)
        db.commit()
        return db_location

