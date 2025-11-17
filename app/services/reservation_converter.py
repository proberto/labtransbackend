"""
Serviço para converter formatos de reserva (compatibilidade)
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.services.location_service import LocationService
from app.services.room_service import RoomService
from app.schemas.reservation_compat import ReservationCreateCompat
from app.schemas.reservation import ReservationCreate


class ReservationConverter:
    """Converte formatos de reserva para o formato padrão"""
    
    @staticmethod
    def convert_to_reservation_create(
        db: Session,
        reservation: ReservationCreateCompat
    ) -> ReservationCreate:
        """
        Converte ReservationCreateCompat para ReservationCreate.
        
        Aceita tanto room_id quanto (local + sala) e converte para room_id.
        """
        # Se room_id foi fornecido, usar diretamente
        if reservation.room_id:
            room_id = reservation.room_id
        # Se local e sala foram fornecidos, buscar o room_id
        elif reservation.local and reservation.sala:
            room_id = ReservationConverter._find_room_id_by_name(
                db, reservation.local, reservation.sala
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="É necessário fornecer 'room_id' OU ('local' + 'sala')"
            )
        
        # Criar objeto ReservationCreate com room_id
        return ReservationCreate(
            room_id=room_id,
            data_inicio=reservation.data_inicio,
            data_fim=reservation.data_fim,
            cafe=reservation.cafe,
            quantidade_cafe=reservation.quantidade_cafe,
            descricao_cafe=reservation.descricao_cafe
        )
    
    @staticmethod
    def _find_room_id_by_name(db: Session, local_name: str, sala_name: str) -> int:
        """Busca room_id pelo nome do local e da sala"""
        # Buscar local
        locations = LocationService.get_locations(db, active_only=True)
        location = next((loc for loc in locations if loc.name == local_name), None)
        if not location:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Local '{local_name}' não encontrado"
            )
        
        # Buscar sala no local
        rooms = RoomService.get_rooms(db, location_id=location.id, active_only=True)
        room = next((r for r in rooms if r.name == sala_name), None)
        if not room:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sala '{sala_name}' não encontrada no local '{local_name}'"
            )
        
        return room.id

