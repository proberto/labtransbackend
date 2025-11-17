from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from typing import List, Optional
from app.models.reservation import Reservation
from app import schemas
from app.utils.datetime_utils import normalize_to_utc


class ReservationService:
    @staticmethod
    def get_reservation(db: Session, reservation_id: int) -> Optional[Reservation]:
        return db.query(Reservation).filter(Reservation.id == reservation_id).first()

    @staticmethod
    def get_reservations(db: Session, skip: int = 0, limit: int = 100) -> List[Reservation]:
        return db.query(Reservation).offset(skip).limit(limit).all()
    
    @staticmethod
    def count_reservations(db: Session) -> int:
        """Retorna o total de reservas no banco"""
        return db.query(Reservation).count()

    @staticmethod
    def check_time_conflict(
        db: Session,
        room_id: int,
        data_inicio: datetime,
        data_fim: datetime,
        exclude_id: Optional[int] = None
    ) -> bool:
        """
        Verifica se há conflito de horário para a mesma sala.
        
        Dois intervalos conflitam se:
        - O início da nova reserva está dentro de uma reserva existente
        - O fim da nova reserva está dentro de uma reserva existente
        - A nova reserva engloba completamente uma reserva existente
        - Uma reserva existente engloba completamente a nova reserva
        
        Fórmula: (inicio_nova < fim_existente) AND (fim_nova > inicio_existente)
        """
        # Normalizar datetimes para UTC
        data_inicio = normalize_to_utc(data_inicio)
        data_fim = normalize_to_utc(data_fim)
        
        # Verificar conflitos usando a fórmula padrão de sobreposição de intervalos
        # Dois intervalos se sobrepõem se: inicio1 < fim2 AND fim1 > inicio2
        query = db.query(Reservation).filter(
            and_(
                Reservation.room_id == room_id,
                Reservation.data_inicio < data_fim,
                Reservation.data_fim > data_inicio
            )
        )

        if exclude_id:
            query = query.filter(Reservation.id != exclude_id)

        return query.first() is not None

    @staticmethod
    def create_reservation(
        db: Session,
        reservation: schemas.ReservationCreate,
        responsavel_id: int
    ) -> Reservation:
        # Verificar se a sala existe
        from app.models.room import Room
        room = db.query(Room).filter(Room.id == reservation.room_id, Room.is_active == True).first()
        if not room:
            raise ValueError("Sala não encontrada ou inativa")
        
        if ReservationService.check_time_conflict(
            db, reservation.room_id, reservation.data_inicio, reservation.data_fim
        ):
            raise ValueError("Já existe uma reserva para esta sala no horário especificado")

        if reservation.data_inicio >= reservation.data_fim:
            raise ValueError("A data de início deve ser anterior à data de fim")

        db_reservation = Reservation(
            room_id=reservation.room_id,
            data_inicio=reservation.data_inicio,
            data_fim=reservation.data_fim,
            cafe=reservation.cafe,
            quantidade_cafe=reservation.quantidade_cafe,
            descricao_cafe=reservation.descricao_cafe,
            responsavel_id=responsavel_id
        )
        db.add(db_reservation)
        db.commit()
        db.refresh(db_reservation)
        return db_reservation

    @staticmethod
    def update_reservation(
        db: Session,
        reservation_id: int,
        reservation_update: schemas.ReservationUpdate,
        responsavel_id: int
    ) -> Optional[Reservation]:
        db_reservation = ReservationService.get_reservation(db, reservation_id)
        if not db_reservation:
            return None

        if db_reservation.responsavel_id != responsavel_id:
            raise ValueError("Você não tem permissão para editar esta reserva")

        update_data = reservation_update.model_dump(exclude_unset=True)

        # Verificar conflito se sala ou horário foram alterados
        room_id = update_data.get("room_id", db_reservation.room_id)
        data_inicio = update_data.get("data_inicio", db_reservation.data_inicio)
        data_fim = update_data.get("data_fim", db_reservation.data_fim)
        
        # Verificar se a sala existe (se foi alterada)
        if "room_id" in update_data:
            from app.models.room import Room
            room = db.query(Room).filter(Room.id == room_id, Room.is_active == True).first()
            if not room:
                raise ValueError("Sala não encontrada ou inativa")

        if ReservationService.check_time_conflict(
            db, room_id, data_inicio, data_fim, exclude_id=reservation_id
        ):
            raise ValueError("Já existe uma reserva para esta sala no horário especificado")

        if data_inicio >= data_fim:
            raise ValueError("A data de início deve ser anterior à data de fim")

        for field, value in update_data.items():
            setattr(db_reservation, field, value)

        db.commit()
        db.refresh(db_reservation)
        return db_reservation

    @staticmethod
    def delete_reservation(
        db: Session,
        reservation_id: int,
        responsavel_id: int
    ) -> Optional[Reservation]:
        db_reservation = ReservationService.get_reservation(db, reservation_id)
        if not db_reservation:
            return None

        if db_reservation.responsavel_id != responsavel_id:
            raise ValueError("Você não tem permissão para excluir esta reserva")

        db.delete(db_reservation)
        db.commit()
        return db_reservation

