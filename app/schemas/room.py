"""
Schemas para Room (Sala)
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class RoomBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    location_id: int
    description: Optional[str] = None
    capacity: Optional[int] = Field(None, ge=1)


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    location_id: Optional[int] = None
    description: Optional[str] = None
    capacity: Optional[int] = Field(None, ge=1)
    is_active: Optional[bool] = None


class RoomResponse(RoomBase):
    id: int
    is_active: bool
    location: "LocationResponse"

    class Config:
        from_attributes = True


# Resolver forward reference após todos os imports
from app.schemas.location import LocationResponse
RoomResponse.model_rebuild()

