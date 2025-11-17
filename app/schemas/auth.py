"""
Schemas para autenticação
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    """Schema para solicitar reset de senha"""
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Schema para resetar senha com token"""
    token: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, description="Nova senha (mínimo 8 caracteres)")


class ChangePasswordRequest(BaseModel):
    """Schema para alterar senha do usuário logado"""
    current_password: str = Field(..., min_length=1, description="Senha atual")
    new_password: str = Field(..., min_length=8, description="Nova senha (mínimo 8 caracteres)")


class MessageResponse(BaseModel):
    """Schema para respostas de mensagem"""
    message: str

