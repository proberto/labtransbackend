"""
Utilitários para manipulação de datetime
"""
from datetime import datetime, timezone


def normalize_to_utc(dt: datetime) -> datetime:
    """
    Normaliza um datetime para UTC.
    
    Se o datetime não tiver timezone, assume UTC.
    Se tiver timezone, converte para UTC.
    """
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

