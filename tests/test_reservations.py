"""
Testes de CRUD de reservas (atualizados para usar room_id)
"""
import pytest
from fastapi import status
from datetime import datetime, timedelta, timezone


class TestReservations:
    """Testes para endpoints de reservas"""
    
    def test_create_reservation_success(self, client, auth_headers, test_room):
        """Testa criação de reserva com sucesso"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["room_id"] == test_room.id
        assert "id" in data
        assert "responsavel_id" in data
        assert "room" in data
        assert data["room"]["name"] == "Sala 1"
    
    def test_create_reservation_with_coffee(self, client, auth_headers, test_room2):
        """Testa criação de reserva com café"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room2.id,
                "data_inicio": tomorrow.replace(hour=14, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=16, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": True,
                "quantidade_cafe": 10,
                "descricao_cafe": "Café expresso e água"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["cafe"] is True
        assert data["quantidade_cafe"] == 10
        assert data["descricao_cafe"] == "Café expresso e água"
    
    def test_create_reservation_missing_fields(self, client, auth_headers):
        """Testa criação de reserva com campos faltando"""
        response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                # Faltando room_id, data_inicio, data_fim
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_reservation_invalid_dates(self, client, auth_headers, test_room):
        """Testa criação de reserva com data de fim anterior à data de início"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
        response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "data de início deve ser anterior" in response.json()["detail"].lower()
    
    def test_create_reservation_time_conflict(self, client, auth_headers, test_room):
        """Testa criação de reserva com conflito de horário"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=2)
        # Criar primeira reserva
        response1 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response1.status_code == status.HTTP_201_CREATED
        
        # Tentar criar reserva conflitante
        response2 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=11, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=13, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        # Pode retornar 400 ou 409 (Conflict) dependendo do tipo de erro
        assert response2.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_409_CONFLICT]
        assert "conflito" in response2.json()["detail"].lower() or "já existe" in response2.json()["detail"].lower()
    
    def test_create_reservation_no_conflict_different_room(self, client, auth_headers, test_room, test_room2):
        """Testa que reservas no mesmo horário mas em salas diferentes não conflitam"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=3)
        # Criar primeira reserva
        response1 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response1.status_code == status.HTTP_201_CREATED
        
        # Criar reserva no mesmo horário mas sala diferente
        response2 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room2.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response2.status_code == status.HTTP_201_CREATED
    
    def test_get_reservations(self, client, auth_headers, test_room):
        """Testa listagem de reservas com paginação"""
        # Criar algumas reservas
        tomorrow = datetime.now(timezone.utc) + timedelta(days=4)
        for i in range(3):
            client.post(
                "/api/reservations/",
                headers=auth_headers,
                json={
                    "room_id": test_room.id,
                    "data_inicio": (tomorrow + timedelta(hours=i*2)).replace(minute=0, second=0, microsecond=0).isoformat(),
                    "data_fim": (tomorrow + timedelta(hours=i*2+2)).replace(minute=0, second=0, microsecond=0).isoformat(),
                    "cafe": False
                }
            )
        
        response = client.get("/api/reservations/", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # Agora retorna objeto paginado
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) >= 3
        assert data["total"] >= 3
    
    def test_get_reservation_by_id(self, client, auth_headers, test_room):
        """Testa obter reserva por ID"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=5)
        # Criar reserva
        create_response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        reservation_id = create_response.json()["id"]
        
        # Obter reserva
        response = client.get(f"/api/reservations/{reservation_id}", headers=auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == reservation_id
        assert data["room"]["name"] == "Sala 1"
    
    def test_get_reservation_not_found(self, client, auth_headers):
        """Testa obter reserva inexistente"""
        response = client.get("/api/reservations/99999", headers=auth_headers)
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_reservation_success(self, client, auth_headers, test_room, test_room2):
        """Testa atualização de reserva com sucesso"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=6)
        # Criar reserva
        create_response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        reservation_id = create_response.json()["id"]
        
        # Atualizar reserva
        response = client.put(
            f"/api/reservations/{reservation_id}",
            headers=auth_headers,
            json={
                "room_id": test_room2.id
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["room_id"] == test_room2.id
    
    def test_update_reservation_time_conflict(self, client, auth_headers, test_room):
        """Testa atualização de reserva que criaria conflito"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=7)
        # Criar duas reservas
        response1 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        reservation_id1 = response1.json()["id"]
        
        response2 = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=14, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=16, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        reservation_id2 = response2.json()["id"]
        
        # Tentar atualizar segunda reserva para conflitar com a primeira
        response = client.put(
            f"/api/reservations/{reservation_id2}",
            headers=auth_headers,
            json={
                "data_inicio": tomorrow.replace(hour=11, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=13, minute=0, second=0, microsecond=0).isoformat()
            }
        )
        # Pode retornar 400 ou 409 (Conflict) dependendo do tipo de erro
        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_409_CONFLICT]
        assert "conflito" in response.json()["detail"].lower() or "já existe" in response.json()["detail"].lower()
    
    def test_delete_reservation_success(self, client, auth_headers, test_room):
        """Testa exclusão de reserva com sucesso"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=9)
        # Criar reserva
        create_response = client.post(
            "/api/reservations/",
            headers=auth_headers,
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        reservation_id = create_response.json()["id"]
        
        # Deletar reserva
        response = client.delete(f"/api/reservations/{reservation_id}", headers=auth_headers)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # Verificar que foi deletada
        get_response = client.get(f"/api/reservations/{reservation_id}", headers=auth_headers)
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_create_reservation_unauthorized(self, client, test_room):
        """Testa criação de reserva sem autenticação"""
        tomorrow = datetime.now(timezone.utc) + timedelta(days=11)
        response = client.post(
            "/api/reservations/",
            json={
                "room_id": test_room.id,
                "data_inicio": tomorrow.replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
                "data_fim": tomorrow.replace(hour=12, minute=0, second=0, microsecond=0).isoformat(),
                "cafe": False
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

