from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import schemas, auth
from app.database import get_db
from app.services.auth_service import AuthService
import os

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if AuthService.get_user_by_username(db, user.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username já está em uso"
        )
    if AuthService.get_user_by_email(db, user.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já está em uso"
        )

    hashed_password = auth.get_password_hash(user.password)
    db_user = AuthService.create_user(
        db,
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name
    )
    return db_user


@router.post("/login", response_model=schemas.Token)
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Faz login e retorna token JWT.
    O token é armazenado em cookie HttpOnly (mais seguro) e também retornado no JSON (compatibilidade).
    """
    # OAuth2PasswordRequestForm usa 'username' como campo, mas aceita email também
    user = AuthService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username/Email ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Configurar cookie HttpOnly (mais seguro)
    # Em produção, use secure=True quando tiver HTTPS
    is_production = os.getenv("ENVIRONMENT", "development") == "production"
    
    response.set_cookie(
        key=auth.ACCESS_TOKEN_COOKIE_NAME,
        value=access_token,
        max_age=auth.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # Segundos
        httponly=True,  # Não acessível via JavaScript (proteção XSS)
        secure=is_production,  # Apenas HTTPS em produção
        samesite="lax",  # Proteção CSRF
        path="/"
    )
    
    # Retornar também no JSON para compatibilidade com frontends que usam localStorage/sessionStorage
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserResponse)
def read_users_me(current_user=Depends(auth.get_current_user)):
    return current_user


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout(response: Response):
    """
    Faz logout removendo o cookie HttpOnly.
    """
    response.delete_cookie(
        key=auth.ACCESS_TOKEN_COOKIE_NAME,
        path="/",
        samesite="lax"
    )
    return {"message": "Logout realizado com sucesso"}


@router.post("/forgot-password", response_model=schemas.MessageResponse, status_code=status.HTTP_200_OK)
def forgot_password(request: schemas.ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Solicita reset de senha.
    Gera um token de reset e armazena no banco de dados.
    
    Nota: Em produção, você deve enviar este token por email.
    Por enquanto, o token é retornado na resposta (apenas para desenvolvimento).
    """
    from datetime import datetime, timezone, timedelta
    
    user = AuthService.get_user_by_email(db, request.email)
    if not user:
        # Por segurança, não revelar se o email existe ou não
        return {"message": "Se o email existir, um link de reset será enviado"}
    
    # Gerar token de reset
    reset_token = auth.create_reset_token(
        data={"email": user.email, "user_id": user.id},
        expires_delta=timedelta(hours=1)
    )
    
    # Armazenar token no banco de dados
    user.reset_token = reset_token
    user.reset_token_expires = datetime.now(timezone.utc) + timedelta(hours=1)
    db.commit()
    
    # TODO: Em produção, enviar email com o token
    # Exemplo:
    # send_reset_email(user.email, reset_token)
    
    # Por enquanto, retornar o token na resposta (apenas para desenvolvimento/testes)
    # Em produção, remover esta linha e enviar apenas por email
    return {
        "message": f"Token de reset gerado. Em produção, será enviado por email. Token (dev): {reset_token}"
    }


@router.post("/reset-password", response_model=schemas.MessageResponse, status_code=status.HTTP_200_OK)
def reset_password(request: schemas.ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Reseta a senha usando o token recebido por email.
    """
    from datetime import datetime, timezone
    
    # Verificar token
    email = auth.verify_reset_token(request.token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido ou expirado"
        )
    
    # Buscar usuário
    user = AuthService.get_user_by_email(db, email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )
    
    # Verificar se o token armazenado no banco corresponde e não expirou
    if not user.reset_token or user.reset_token != request.token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token inválido"
        )
    
    if user.reset_token_expires and user.reset_token_expires < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token expirado"
        )
    
    # Atualizar senha
    user.hashed_password = auth.get_password_hash(request.new_password)
    user.reset_token = None
    user.reset_token_expires = None
    db.commit()
    
    return {"message": "Senha alterada com sucesso"}


@router.put("/change-password", response_model=schemas.MessageResponse, status_code=status.HTTP_200_OK)
def change_password(
    request: schemas.ChangePasswordRequest,
    current_user=Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Altera a senha do usuário logado.
    Requer a senha atual para confirmação.
    """
    # Verificar senha atual
    if not auth.verify_password(request.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Senha atual incorreta"
        )
    
    # Verificar se a nova senha é diferente da atual
    if auth.verify_password(request.new_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A nova senha deve ser diferente da senha atual"
        )
    
    # Atualizar senha
    current_user.hashed_password = auth.get_password_hash(request.new_password)
    db.commit()
    
    return {"message": "Senha alterada com sucesso"}

