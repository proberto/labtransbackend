"""
Utilitários para tratamento de erros
"""
from fastapi import HTTPException, status
from typing import Callable, TypeVar, Any

T = TypeVar('T')


def handle_service_error(error: Exception, default_status: int = status.HTTP_400_BAD_REQUEST) -> HTTPException:
    """
    Converte exceções do service em HTTPException apropriadas.
    
    Args:
        error: Exceção lançada pelo service
        default_status: Status HTTP padrão se não for possível determinar
    
    Returns:
        HTTPException apropriada
    """
    error_msg = str(error).lower()
    
    # Mapear mensagens de erro para códigos HTTP
    if "permissão" in error_msg or "não tem permissão" in error_msg:
        return HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )
    elif "não encontrado" in error_msg or "não existe" in error_msg:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
    elif "já existe" in error_msg or "duplicado" in error_msg:
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )
    else:
        return HTTPException(
            status_code=default_status,
            detail=str(error)
        )

