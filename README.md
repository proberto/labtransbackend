# Sistema de Reserva de Salas - API RESTful

API RESTful para gerenciamento de reservas de salas de reuniões desenvolvida com FastAPI e PostgreSQL, seguindo o padrão arquitetural MVC.

## 📋 Funcionalidades

- ✅ CRUD completo de reservas
- ✅ Validação de conflito de horários
- ✅ Autenticação JWT
- ✅ Campos obrigatórios: room_id (sala pré-cadastrada), datas e horários, responsável
- ✅ Opção de café com quantidade e descrição
- ✅ CORS configurado para frontend React
- ✅ Docker e Docker Compose para fácil deploy
- ✅ Documentação interativa (Swagger/ReDoc)

## 🏗️ Arquitetura

O projeto segue o padrão **MVC (Model-View-Controller)**:

- **Models** (`app/models/`): Definição das entidades do banco de dados (User, Reservation)
- **Services** (`app/services/`): Lógica de negócio e regras de validação
- **Controllers** (`app/controllers/`): Endpoints da API RESTful (rotas FastAPI)
- **Schemas** (`app/schemas.py`): Validação de dados com Pydantic

## 📦 Requisitos

- **Docker** 20.10+
- **Docker Compose** 2.0+
- (Opcional para desenvolvimento local) Python 3.11+

## 🚀 Instalação e Execução

### Opção 1: Usando Docker Compose (Recomendado)

Esta é a forma mais simples e recomendada. O Docker Compose irá:
1. Construir a imagem Docker da API usando o `Dockerfile`
2. Criar e iniciar o container do PostgreSQL
3. Iniciar o container da API conectado ao banco

#### Passos:

1. **Clone o repositório:**
```bash
git clone <url-do-repositorio>
cd labtransbackend
```

2. **Construa as imagens e inicie os serviços:**
```bash
docker-compose up -d --build
```

O flag `--build` força a construção da imagem Docker mesmo que ela já exista.

3. **Verifique se os serviços estão rodando:**
```bash
docker-compose ps
```

4. **Visualize os logs:**
```bash
# Todos os serviços
docker-compose logs -f

# Apenas a API
docker-compose logs -f api

# Apenas o banco de dados
docker-compose logs -f db
```

A API estará disponível em `http://localhost:8000`

#### 👤 Usuário Admin Padrão

Após a primeira inicialização, um usuário administrador padrão é criado automaticamente:

- **Email**: `admin@admin.com`
- **Username**: `admin`
- **Senha**: `12345678`

Você pode usar essas credenciais para fazer login e começar a usar a API imediatamente.

> ⚠️ **Importante**: Em produção, altere a senha do usuário admin imediatamente após o primeiro acesso!

#### Comandos úteis:

```bash
# Parar os serviços
docker-compose down

# Parar e remover volumes (apaga dados do banco)
docker-compose down -v

# Reconstruir apenas a API após mudanças no código
docker-compose up -d --build api

# Reiniciar um serviço específico
docker-compose restart api
```

### Opção 2: Execução Local (Sem Docker)

Se preferir executar localmente sem Docker:

1. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

2. **Crie um arquivo `.env` na raiz do projeto:**
```env
DATABASE_URL=postgresql://labtrans:labtrans123@localhost:5432/labtrans_db
SECRET_KEY=09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

> 💡 **Nota**: A `SECRET_KEY` acima é apenas para desenvolvimento/teste. Em produção, gere uma chave segura usando:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

3. **Inicie apenas o banco de dados com Docker:**
```bash
docker-compose up -d db
```

4. **Execute a aplicação:**
```bash
python run.py
```
ou
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 👤 Usuário Admin Padrão

Após a primeira inicialização, um usuário administrador padrão é criado automaticamente:

- **Email**: `admin@admin.com`
- **Username**: `admin`
- **Senha**: `12345678`

Você pode usar essas credenciais para fazer login e começar a usar a API imediatamente.

> ⚠️ **Importante**: Em produção, altere a senha do usuário admin imediatamente após o primeiro acesso!

## 📁 Estrutura do Projeto

```
labtransbackend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Aplicação FastAPI principal
│   ├── database.py                # Configuração do banco de dados
│   ├── schemas.py                 # Schemas Pydantic para validação
│   ├── auth.py                    # Helpers de autenticação JWT
│   ├── models/                    # Models (entidades do banco)
│   │   ├── __init__.py
│   │   ├── user.py
│   │   └── reservation.py
│   ├── services/                  # Services (lógica de negócio)
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   └── reservation_service.py
│   └── controllers/               # Controllers (endpoints da API)
│       ├── __init__.py
│       ├── auth_controller.py
│       └── reservation_controller.py
├── docker-compose.yml              # Configuração Docker Compose
├── Dockerfile                      # Imagem Docker da API
├── .dockerignore                   # Arquivos ignorados no build
├── requirements.txt                # Dependências Python
├── run.py                         # Script para executar localmente
└── README.md
```

## 🔧 Como Funciona o Build Docker

O `Dockerfile` cria uma imagem otimizada da aplicação:

1. **Base**: Python 3.11-slim (imagem leve)
2. **Dependências do sistema**: Instala gcc e postgresql-client
3. **Dependências Python**: Instala pacotes do `requirements.txt`
4. **Código**: Copia o código da aplicação
5. **Execução**: Inicia o servidor Uvicorn na porta 8000

O `docker-compose.yml` usa `build: .` para construir a imagem automaticamente quando você executa `docker-compose up`.

## 📡 API Endpoints

### Autenticação

> 💡 **Dica**: Um usuário admin padrão é criado automaticamente na primeira inicialização:
> - Email: `admin@admin.com`
> - Username: `admin`
> - Senha: `12345678`
> 
> **Login**: Você pode fazer login usando o **username** (`admin`) ou o **email** (`admin@admin.com`) no campo `username`.

#### `POST /api/auth/register`
Cadastrar novo usuário.

**Request Body:**
```json
{
  "username": "usuario",
  "email": "usuario@example.com",
  "password": "senha123",
  "full_name": "Nome Completo"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "usuario",
  "email": "usuario@example.com",
  "full_name": "Nome Completo",
  "is_active": true
}
```

#### `POST /api/auth/login`
Fazer login e obter token JWT. Aceita **username ou email** no campo `username`.

**🔒 Segurança**: O token é armazenado em **cookie HttpOnly** (mais seguro) e também retornado no JSON (compatibilidade).

**Request (Form Data):**
```
username: usuario          # Pode ser username ou email
password: senha123
```

**Exemplos:**
- Login com username: `username=admin&password=12345678`
- Login com email: `username=admin@admin.com&password=12345678`

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Cookie Setado:**
```
Set-Cookie: access_token=<token>; HttpOnly; Max-Age=1800; Path=/; SameSite=lax
```

#### `GET /api/auth/me`
Obter informações do usuário atual.

**Autenticação:**
- **Cookie HttpOnly** (automático se usar cookies)
- **Header Authorization** (compatibilidade): `Authorization: Bearer <token>`

**Response:** `200 OK`
```json
{
  "id": 1,
  "username": "usuario",
  "email": "usuario@example.com",
  "full_name": "Nome Completo",
  "is_active": true
}
```

#### `POST /api/auth/logout`
Fazer logout removendo o cookie HttpOnly.

**Response:** `200 OK`
```json
{
  "message": "Logout realizado com sucesso"
}
```

### Locais e Salas

O sistema possui **locais e salas pré-cadastrados** para evitar erros de digitação. Ao criar uma reserva, você deve usar o `room_id` de uma sala existente.

#### `GET /api/locations/`
Listar todos os locais.

**Query Parameters:**
- `skip` (opcional): Número de registros para pular (padrão: 0)
- `limit` (opcional): Número máximo de registros (padrão: 100)
- `active_only` (opcional): Listar apenas locais ativos (padrão: true)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "Auditório Principal",
    "description": "Auditório principal do prédio",
    "is_active": true
  }
]
```

#### `GET /api/rooms/`
Listar todas as salas.

**Query Parameters:**
- `skip` (opcional): Número de registros para pular (padrão: 0)
- `limit` (opcional): Número máximo de registros (padrão: 100)
- `location_id` (opcional): Filtrar por local específico
- `active_only` (opcional): Listar apenas salas ativas (padrão: true)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "Sala 1",
    "location_id": 1,
    "description": "Sala de reunião pequena",
    "capacity": 10,
    "is_active": true,
    "location": {
      "id": 1,
      "name": "Auditório Principal",
      "description": "Auditório principal do prédio",
      "is_active": true
    }
  }
]
```

**💡 Dica**: Use `GET /api/rooms/?location_id=1` para listar apenas as salas de um local específico.

#### Locais e Salas Padrão

O sistema cria automaticamente os seguintes locais e salas ao iniciar:

- **Auditório Principal**
  - Sala 1 (capacidade: 10)
  - Sala 2 (capacidade: 20)
  - Sala 3 (capacidade: 30)
- **Bloco A**
  - Sala 10 (capacidade: 15)
  - Sala 11 (capacidade: 15)
  - Sala 12 (capacidade: 15)
- **Bloco B**
  - Sala 20 (capacidade: 25)
  - Sala 21 (capacidade: 25)

### Reservas

Todos os endpoints de reservas requerem autenticação via Bearer token.

**⚠️ Importante**: As reservas agora usam `room_id` ao invés de `local` e `sala` como texto livre. Isso garante integridade dos dados e evita erros de digitação.

#### `GET /api/reservations/`
Listar todas as reservas.

**Query Parameters:**
- `skip` (opcional): Número de registros para pular (padrão: 0)
- `limit` (opcional): Número máximo de registros (padrão: 100)

**Headers:**
```
Authorization: Bearer <token>
```

#### `GET /api/reservations/{id}`
Obter uma reserva específica.

**Headers:**
```
Authorization: Bearer <token>
```

#### `POST /api/reservations/`
Criar nova reserva.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "room_id": 1,
  "data_inicio": "2026-01-15T10:00:00",
  "data_fim": "2026-01-15T12:00:00",
  "cafe": true,
  "quantidade_cafe": 10,
  "descricao_cafe": "Café expresso"
}
```

**Nota**: `room_id` deve ser o ID de uma sala existente. Use `GET /api/rooms/` para listar as salas disponíveis.

**Response:** `201 Created`

#### `PUT /api/reservations/{id}`
Atualizar reserva (apenas o responsável pode editar).

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:** (todos os campos são opcionais)
```json
{
  "room_id": 2,
  "data_inicio": "2026-01-15T14:00:00",
  "data_fim": "2026-01-15T16:00:00",
  "cafe": false
}
```

**Nota**: `room_id` deve ser o ID de uma sala existente e ativa.

#### `DELETE /api/reservations/{id}`
Excluir reserva (apenas o responsável pode excluir).

**Headers:**
```
Authorization: Bearer <token>
```

**Response:** `204 No Content`

## 📚 Documentação da API

A API possui documentação interativa gerada automaticamente:

- **Swagger UI**: `http://localhost:8000/docs`
  - Interface interativa para testar os endpoints
  - Permite fazer requisições diretamente do navegador

- **ReDoc**: `http://localhost:8000/redoc`
  - Documentação alternativa com visual mais limpo

## 🔐 Guia de Autenticação para Frontend

Consulte o arquivo **[FRONTEND_AUTH.md](FRONTEND_AUTH.md)** para:
- Como implementar autenticação com HttpOnly Cookies no React
- Exemplos de código completos
- Hooks customizados
- Configuração de CORS e cookies

## ✅ Validações Implementadas

- ✅ **Conflito de horários**: Não é possível criar reservas com conflito de horário para a mesma sala
- ✅ **Permissões**: Apenas o responsável pode editar ou excluir suas reservas
- ✅ **Campos obrigatórios**: `room_id`, datas e horários são obrigatórios
- ✅ **Locais e Salas pré-cadastrados**: Evita erros de digitação - use `room_id` de salas existentes
- ✅ **Validação de datas**: Data de início deve ser anterior à data de fim
- ✅ **Validação de email**: Formato de email é validado
- ✅ **Validação de dados**: Todos os dados de entrada são validados com Pydantic
- ✅ **Integridade referencial**: Reservas só podem ser criadas com salas existentes e ativas

## 🌐 CORS

A API está configurada para aceitar requisições de qualquer origem (`allow_origins=["*"]`). 

**⚠️ Para produção**, é altamente recomendado especificar os domínios permitidos:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://seusite.com", "https://www.seusite.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🛠️ Tecnologias

- **FastAPI** - Framework web moderno e rápido para Python
- **SQLAlchemy** - ORM para Python
- **PostgreSQL** - Banco de dados relacional
- **JWT (python-jose)** - Autenticação baseada em tokens
- **Docker** - Containerização
- **Pydantic** - Validação de dados e serialização

## 🔨 Desenvolvimento

### Com Docker (Recomendado)

Para desenvolvimento com hot-reload usando Docker:

```bash
docker-compose up
```

O volume está montado (`.:/app`) para que as alterações no código sejam refletidas automaticamente. O servidor reinicia automaticamente quando você salva arquivos.

### Sem Docker

```bash
# Terminal 1: Banco de dados
docker-compose up -d db

# Terminal 2: API com hot-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🧪 Testes Automatizados

O projeto inclui testes automatizados usando **pytest**. Os testes cobrem:

- ✅ Autenticação (registro, login, logout)
- ✅ CRUD completo de reservas
- ✅ Validação de conflitos de horários
- ✅ Validação de campos obrigatórios
- ✅ Permissões e autorização

### Executando os Testes

```bash
# Instalar dependências (se ainda não instalou)
pip install -r requirements.txt

# Executar todos os testes
pytest

# Executar com mais detalhes
pytest -v

# Executar um arquivo específico
pytest tests/test_auth.py
pytest tests/test_reservations.py

# Executar com cobertura
pytest --cov=app --cov-report=html
```

### Estrutura de Testes

```
tests/
├── conftest.py          # Fixtures compartilhadas
├── test_auth.py         # Testes de autenticação
└── test_reservations.py # Testes de reservas
```

Os testes usam **SQLite em memória** para isolamento e velocidade. Cada teste tem seu próprio banco de dados limpo.

Para mais detalhes, consulte [`tests/README.md`](tests/README.md).

## 🔒 Segurança

### Variáveis de Ambiente

O `docker-compose.yml` foi configurado para usar variáveis de ambiente do arquivo `.env`, que **não deve ser commitado no Git**.

**⚠️ Importante:**
- ✅ O arquivo `.env` está no `.gitignore` e não será versionado
- ✅ Credenciais sensíveis devem estar apenas no `.env` local
- ✅ Em produção, use variáveis de ambiente do sistema ou serviços de secrets (AWS Secrets Manager, HashiCorp Vault, etc.)
- ❌ **NUNCA** commite credenciais ou chaves secretas no código

### Configuração Segura

O `docker-compose.yml` usa valores padrão para desenvolvimento, mas lê do `.env` quando disponível:

```yaml
environment:
  SECRET_KEY: ${SECRET_KEY}  # Obrigatório - deve estar no .env
  POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-labtrans123}  # Padrão apenas para dev
```

**Para produção:**
1. Crie um `.env` com valores seguros
2. Gere uma `SECRET_KEY` forte: `python -c "import secrets; print(secrets.token_hex(32))"`
3. Use senhas fortes para o banco de dados
4. Configure variáveis de ambiente no servidor ou use secrets management

## 🚢 Produção

Para deploy em produção:

1. **Remova o flag `--reload`** do comando no `docker-compose.yml`:
```yaml
command: uvicorn app.main:app --host 0.0.0.0 --port 8000
```

2. **Configure variáveis de ambiente** no arquivo `.env`:
   ```env
   # Gere uma chave segura
   SECRET_KEY=sua-chave-secreta-gerada-aqui
   
   # Use credenciais fortes
   POSTGRES_USER=usuario_seguro
   POSTGRES_PASSWORD=senha_forte_aqui
   POSTGRES_DB=labtrans_db
   
   DATABASE_URL=postgresql://usuario_seguro:senha_forte_aqui@db:5432/labtrans_db
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

3. **Configure CORS** para aceitar apenas domínios específicos

4. **Use um servidor WSGI/ASGI** como Gunicorn com Uvicorn workers para melhor performance:
```yaml
command: gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🐛 Troubleshooting

### A API não inicia

```bash
# Verifique os logs
docker-compose logs api

# Verifique se o banco está rodando
docker-compose ps db

# Teste a conexão com o banco
docker-compose exec db psql -U labtrans -d labtrans_db
```

### Erro de conexão com o banco

- Verifique se o serviço `db` está rodando: `docker-compose ps`
- Verifique se a `DATABASE_URL` está correta no `docker-compose.yml`
- Aguarde o healthcheck do banco completar antes da API iniciar

### Reconstruir a imagem Docker

```bash
# Força a reconstrução sem usar cache
docker-compose build --no-cache api

# Depois inicie os serviços
docker-compose up -d
```

### Limpar tudo e começar do zero

```bash
# Para e remove containers, redes e volumes
docker-compose down -v

# Remove a imagem construída
docker rmi labtransbackend-api

# Reconstrua e inicie
docker-compose up -d --build
```

## 📝 Licença

Este projeto é de código aberto e está disponível sob a licença MIT.
