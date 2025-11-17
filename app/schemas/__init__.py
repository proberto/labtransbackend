"""
Schemas do projeto
"""
# Importar schemas de user
from app.schemas.user import UserBase, UserCreate, UserResponse

# Importar schemas de autenticação
from app.schemas.auth import (
    Token,
    TokenData,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    ChangePasswordRequest,
    MessageResponse,
)

# Importar schemas de reservation
from app.schemas.reservation import (
    ReservationBase,
    ReservationCreate,
    ReservationUpdate,
    ReservationResponse,
)
from app.schemas.reservation_compat import ReservationCreateCompat

# Importar schemas de location e room
from app.schemas.location import LocationCreate, LocationUpdate, LocationResponse
from app.schemas.room import RoomCreate, RoomUpdate, RoomResponse

# Importar schemas de paginação
from app.schemas.pagination import PaginatedResponse

__all__ = [
    # User schemas
    "UserBase",
    "UserCreate",
    "UserResponse",
    # Auth schemas
    "Token",
    "TokenData",
    "ForgotPasswordRequest",
    "ResetPasswordRequest",
    "ChangePasswordRequest",
    "MessageResponse",
    # Reservation schemas
    "ReservationBase",
    "ReservationCreate",
    "ReservationCreateCompat",
    "ReservationUpdate",
    "ReservationResponse",
    # Location schemas
    "LocationCreate",
    "LocationUpdate", 
    "LocationResponse",
    # Room schemas
    "RoomCreate",
    "RoomUpdate",
    "RoomResponse",
    # Pagination schemas
    "PaginatedResponse",
]
