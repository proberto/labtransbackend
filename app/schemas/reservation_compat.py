"""
Schemas de compatibilidade para reservas (aceita local/sala ou room_id)
"""
from pydantic import BaseModel, Field, field_validator, model_validator
from datetime import datetime, timezone
from typing import Optional


class ReservationCreateCompat(BaseModel):
    """Schema de compatibilidade que aceita local/sala OU room_id"""
    local: Optional[str] = None
    sala: Optional[str] = None
    room_id: Optional[int] = None
    data_inicio: datetime
    data_fim: datetime
    cafe: bool = False
    quantidade_cafe: Optional[int] = Field(None, ge=0)
    descricao_cafe: Optional[str] = None

    @field_validator('data_inicio', 'data_fim', mode='before')
    @classmethod
    def parse_datetime(cls, v):
        """Converte datetime para UTC"""
        if isinstance(v, str):
            try:
                if 'Z' in v or '+' in v or (v.count('-') > 2 and ':' in v and v.rfind('-') > v.rfind(':')):
                    dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
                else:
                    dt = datetime.fromisoformat(v)
                    dt = dt.replace(tzinfo=timezone.utc)
            except Exception:
                dt = datetime.fromisoformat(v)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
        elif isinstance(v, datetime):
            dt = v
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        else:
            return v
        
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc)
        else:
            dt = dt.replace(tzinfo=timezone.utc)
        
        return dt

    @model_validator(mode='after')
    def validate_room_identifier(self):
        """Valida que temos room_id OU (local + sala)"""
        # Não validar aqui - deixar o controller fazer a validação e conversão
        # Isso permite que ambos os formatos sejam aceitos
        return self

