from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente do .env apenas se não estiverem definidas no sistema
# Isso prioriza variáveis de ambiente do Docker sobre o arquivo .env
load_dotenv(override=False)

# Ler DATABASE_URL - prioriza variável de ambiente do sistema (Docker) sobre .env
DATABASE_URL = os.environ.get("DATABASE_URL") or "postgresql://labtrans:labtrans123@localhost:5432/labtrans_db"

# Criar engine com configurações otimizadas
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verifica conexões antes de usar
    pool_recycle=300,     # Recicla conexões após 5 minutos
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def init_db():
    # Importar models para que sejam registrados no Base
    from app.models.user import User
    from app.models.reservation import Reservation
    from app.models.location import Location
    from app.models.room import Room
    Base.metadata.create_all(bind=engine)
    
    # Executar migração se necessário
    try:
        from app.migrations.migrate_reservations import migrate_reservations
        migrate_reservations()
    except Exception as e:
        print(f"⚠️  Aviso na migração: {e}")
    
    # Criar usuário admin padrão se não existir
    create_default_admin()
    
    # Criar locais e salas padrão se não existirem
    create_default_locations_and_rooms()


def create_default_admin():
    """Cria usuário admin padrão se não existir"""
    from app.models.user import User
    from app import auth
    from sqlalchemy import or_
    
    db = SessionLocal()
    try:
        # Verificar se o usuário admin já existe
        admin_user = db.query(User).filter(
            or_(User.email == "admin@admin.com", User.username == "admin")
        ).first()
        
        if not admin_user:
            # Criar usuário admin padrão
            hashed_password = auth.get_password_hash("12345678")
            admin_user = User(
                username="admin",
                email="admin@admin.com",
                full_name="Administrador",
                hashed_password=hashed_password,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
            print("✅ Usuário admin padrão criado: admin@admin.com / 12345678")
        else:
            print("ℹ️  Usuário admin já existe")
    except Exception as e:
        print(f"⚠️  Erro ao criar usuário admin: {e}")
        db.rollback()
    finally:
        db.close()


def create_default_locations_and_rooms():
    """Cria locais e salas padrão se não existirem"""
    from app.models.location import Location
    from app.models.room import Room
    
    db = SessionLocal()
    try:
        # Locais padrão
        default_locations = [
            {"name": "Auditório Principal", "description": "Auditório principal do prédio"},
            {"name": "Bloco A", "description": "Bloco A - Primeiro andar"},
            {"name": "Bloco B", "description": "Bloco B - Segundo andar"},
        ]
        
        # Salas padrão por local
        default_rooms = {
            "Auditório Principal": [
                {"name": "Sala 1", "description": "Sala de reunião pequena", "capacity": 10},
                {"name": "Sala 2", "description": "Sala de reunião média", "capacity": 20},
                {"name": "Sala 3", "description": "Sala de reunião grande", "capacity": 30},
            ],
            "Bloco A": [
                {"name": "Sala 10", "description": "Sala de reunião", "capacity": 15},
                {"name": "Sala 11", "description": "Sala de reunião", "capacity": 15},
                {"name": "Sala 12", "description": "Sala de reunião", "capacity": 15},
            ],
            "Bloco B": [
                {"name": "Sala 20", "description": "Sala de reunião", "capacity": 25},
                {"name": "Sala 21", "description": "Sala de reunião", "capacity": 25},
            ],
        }
        
        # Criar locais
        for loc_data in default_locations:
            location = db.query(Location).filter(Location.name == loc_data["name"]).first()
            if not location:
                location = Location(**loc_data)
                db.add(location)
                db.flush()  # Para obter o ID
                print(f"✅ Local criado: {location.name}")
            else:
                print(f"ℹ️  Local já existe: {location.name}")
            
            # Criar salas para este local
            if location.name in default_rooms:
                for room_data in default_rooms[location.name]:
                    room = db.query(Room).filter(
                        Room.name == room_data["name"],
                        Room.location_id == location.id
                    ).first()
                    if not room:
                        room = Room(
                            name=room_data["name"],
                            location_id=location.id,
                            description=room_data.get("description"),
                            capacity=room_data.get("capacity")
                        )
                        db.add(room)
                        print(f"  ✅ Sala criada: {room.name} em {location.name}")
        
        db.commit()
        print("✅ Locais e salas padrão criados com sucesso")
    except Exception as e:
        print(f"⚠️  Erro ao criar locais e salas padrão: {e}")
        db.rollback()
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

