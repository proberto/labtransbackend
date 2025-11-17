from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app import schemas, auth
from app.models.user import User
from app.database import get_db
from app.services.reservation_service import ReservationService
from app.services.reservation_converter import ReservationConverter
from app.schemas.pagination import PaginatedResponse
from app.utils.error_handler import handle_service_error
import math

router = APIRouter(prefix="/api/reservations", tags=["reservations"])


@router.post("/", response_model=schemas.ReservationResponse, status_code=status.HTTP_201_CREATED)
def create_reservation(
    reservation: schemas.ReservationCreateCompat,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Criar nova reserva.
    Aceita tanto o formato novo (room_id) quanto o formato antigo (local + sala) para compatibilidade.
    """
    try:
        # Converter formato compatível para formato padrão
        reservation_data = ReservationConverter.convert_to_reservation_create(db, reservation)
        
        # Criar reserva
        return ReservationService.create_reservation(db, reservation_data, current_user.id)
    except HTTPException:
        raise
    except ValueError as e:
        raise handle_service_error(e)


@router.get("/", response_model=PaginatedResponse[schemas.ReservationResponse])
def read_reservations(
    page: int = Query(1, ge=1, description="Número da página (começa em 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Itens por página (máximo 100)"),
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Lista todas as reservas com paginação.
    
    Retorna informações sobre paginação incluindo:
    - items: Lista de reservas da página atual
    - total: Total de reservas
    - page: Página atual
    - page_size: Itens por página
    - total_pages: Total de páginas
    - has_next: Se existe próxima página
    - has_previous: Se existe página anterior
    """
    # Calcular skip baseado na página
    skip = (page - 1) * page_size
    
    # Buscar reservas e total
    reservations = ReservationService.get_reservations(db, skip=skip, limit=page_size)
    total = ReservationService.count_reservations(db)
    
    # Calcular metadados de paginação
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    has_next = page < total_pages
    has_previous = page > 1
    
    return PaginatedResponse(
        items=reservations,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=has_next,
        has_previous=has_previous
    )


@router.get("/{reservation_id}", response_model=schemas.ReservationResponse)
def read_reservation(
    reservation_id: int,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    reservation = ReservationService.get_reservation(db, reservation_id)
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reserva não encontrada"
        )
    return reservation


@router.put("/{reservation_id}", response_model=schemas.ReservationResponse)
def update_reservation(
    reservation_id: int,
    reservation: schemas.ReservationUpdate,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    try:
        db_reservation = ReservationService.update_reservation(
            db, reservation_id, reservation, current_user.id
        )
        if not db_reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reserva não encontrada"
            )
        return db_reservation
    except ValueError as e:
        raise handle_service_error(e)


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reservation(
    reservation_id: int,
    current_user: User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    try:
        db_reservation = ReservationService.delete_reservation(
            db, reservation_id, current_user.id
        )
        if not db_reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reserva não encontrada"
            )
        return None
    except ValueError as e:
        raise handle_service_error(e)

