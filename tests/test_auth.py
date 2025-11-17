"""
Testes de autenticação
"""
import pytest
from fastapi import status


class TestAuth:
    """Testes para endpoints de autenticação"""
    
    def test_register_success(self, client):
        """Testa registro de novo usuário com sucesso"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "password123",
                "full_name": "New User"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "id" in data
        assert "hashed_password" not in data
    
    def test_register_duplicate_username(self, client, test_user):
        """Testa registro com username duplicado"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": test_user.username,
                "email": "different@example.com",
                "password": "password123",
                "full_name": "Different User"
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Username já está em uso" in response.json()["detail"]
    
    def test_register_duplicate_email(self, client, test_user):
        """Testa registro com email duplicado"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "differentuser",
                "email": test_user.email,
                "password": "password123",
                "full_name": "Different User"
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email já está em uso" in response.json()["detail"]
    
    def test_register_invalid_email(self, client):
        """Testa registro com email inválido"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "invalid-email",
                "password": "password123",
                "full_name": "New User"
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_login_success(self, client, test_user):
        """Testa login com credenciais válidas"""
        response = client.post(
            "/api/auth/login",
            data={
                "username": test_user.username,
                "password": "testpassword123"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        # Verificar se cookie foi setado
        assert "access_token" in response.cookies
    
    def test_login_with_email(self, client, test_user):
        """Testa login usando email ao invés de username"""
        response = client.post(
            "/api/auth/login",
            data={
                "username": test_user.email,
                "password": "testpassword123"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        assert "access_token" in response.json()
    
    def test_login_invalid_username(self, client):
        """Testa login com username inválido"""
        response = client.post(
            "/api/auth/login",
            data={
                "username": "nonexistent",
                "password": "password123"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Username/Email ou senha incorretos" in response.json()["detail"]
    
    def test_login_invalid_password(self, client, test_user):
        """Testa login com senha inválida"""
        response = client.post(
            "/api/auth/login",
            data={
                "username": test_user.username,
                "password": "wrongpassword"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Username/Email ou senha incorretos" in response.json()["detail"]
    
    def test_get_current_user(self, client, auth_headers, test_user):
        """Testa obter informações do usuário atual"""
        response = client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["username"] == test_user.username
        assert data["email"] == test_user.email
        assert data["id"] == test_user.id
    
    def test_get_current_user_unauthorized(self, client):
        """Testa obter usuário atual sem autenticação"""
        response = client.get("/api/auth/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_logout(self, client, auth_headers):
        """Testa logout"""
        response = client.post("/api/auth/logout", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        # Verificar se cookie foi removido
        assert "access_token" not in response.cookies or response.cookies.get("access_token") == ""

