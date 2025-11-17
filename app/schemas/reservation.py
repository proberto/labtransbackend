"""
Schemas para Reservation
"""
from pydantic import BaseModel, Field, field_serializer, field_validator
from datetime import datetime, timezone
from typing import Optional
# Forward references para evitar import circular
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.schemas.user import UserResponse
    from app.schemas.room import RoomResponse


class ReservationBase(BaseModel):
    room_id: int
    data_inicio: datetime
    data_fim: datetime
    cafe: bool = False
    quantidade_cafe: Optional[int] = Field(None, ge=0)
    descricao_cafe: Optional[str] = None

    @field_validator('data_inicio', 'data_fim', mode='before')
    @classmethod
    def parse_datetime(cls, v):
        """
        Converte datetime para UTC.
        Se vier sem timezone, assume que é UTC (padrão para APIs REST).
        O frontend deve enviar com timezone se quiser especificar hora local.
        """
        if isinstance(v, str):
            # Tentar parsear a string
            try:
                # Se tem Z ou timezone, parsear normalmente
                if 'Z' in v or '+' in v or (v.count('-') > 2 and ':' in v and v.rfind('-') > v.rfind(':')):
                    # Tem timezone explícito
                    dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
                else:
                    # Sem timezone - assumir UTC (padrão para APIs)
                    dt = datetime.fromisoformat(v)
                    dt = dt.replace(tzinfo=timezone.utc)
            except Exception as e:
                # Fallback: tentar parsear e assumir UTC
                dt = datetime.fromisoformat(v)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
        elif isinstance(v, datetime):
            dt = v
            # Se não tem timezone, assumir UTC
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        else:
            return v
        
        # Garantir que está em UTC
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc)
        else:
            dt = dt.replace(tzinfo=timezone.utc)
        
        return dt


class ReservationCreate(ReservationBase):
    pass


class ReservationUpdate(BaseModel):
    room_id: Optional[int] = None
    data_inicio: Optional[datetime] = None
    data_fim: Optional[datetime] = None
    cafe: Optional[bool] = None
    quantidade_cafe: Optional[int] = Field(None, ge=0)
    descricao_cafe: Optional[str] = None


class ReservationResponse(ReservationBase):
    id: int
    responsavel_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    responsible: "UserResponse"
    room: "RoomResponse"

    @field_serializer('data_inicio', 'data_fim', 'created_at', 'updated_at')
    def serialize_datetime(self, value: Optional[datetime], _info) -> Optional[str]:
        """Serializa datetime para ISO 8601 com timezone"""
        if value is None:
            return None
        if isinstance(value, datetime):
            # Garantir que está em UTC e formatar como ISO 8601
            if value.tzinfo is None:
                # Se não tem timezone, assumir UTC
                value = value.replace(tzinfo=timezone.utc)
            return value.isoformat()
        return str(value)

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


# Resolver forward references após todos os imports
from app.schemas.user import UserResponse
from app.schemas.room import RoomResponse
ReservationResponse.model_rebuild()

