from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db
from app.controllers import auth_controller, reservation_controller, location_controller, room_controller


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown (se necessário)


app = FastAPI(
    title="Sistema de Reserva de Salas API",
    version="1.0.0",
    description="API RESTful para gerenciamento de reservas de salas de reunião",
    lifespan=lifespan
)

# Configurar CORS para permitir acesso do frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir controllers
app.include_router(auth_controller.router)
app.include_router(reservation_controller.router)
app.include_router(location_controller.router)
app.include_router(room_controller.router)


@app.get("/")
async def root():
    return {
        "message": "Sistema de Reserva de Salas API",
        "version": "1.0.0",
        "docs": "/docs"
    }

