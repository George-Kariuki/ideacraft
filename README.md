# IdeateCraft Backend

Backend API service for IdeateCraft.

## Development Journey

This README documents the complete development journey, showing how we built the application step by step. Follow along to understand each stage of development.

---

## Stage A: Initial Setup & Core API

### Setup

Install dependencies:

```bash
poetry install
```

### Environment Variables

Create a `.env` file (optional, defaults provided):

```bash
DATABASE_URL=sqlite:///./ideatecraft.db
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=*
```

- `DATABASE_URL`: Database connection string (default: `sqlite:///./ideatecraft.db`)
- `SECRET_KEY`: JWT secret key (default: `dev-secret-key-change-in-production`)
- `JWT_ALGORITHM`: JWT algorithm (default: `HS256`)
- `JWT_EXPIRATION_HOURS`: Token expiration in hours (default: `24`)
- `CORS_ORIGINS`: Comma-separated list of allowed origins (default: `*`)

### Running the API (Local Development)

Start the development server:

```bash
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- `http://localhost:8000`
- `http://127.0.0.1:8000`

API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Testing

Run tests:

```bash
poetry run pytest -q
```

Tests use a temporary SQLite database (`test.db`) that is created and cleaned up automatically.

---

## Stage B: Docker Infrastructure & PostgreSQL

### Docker Setup

Copy environment variables:

```bash
cp .env.example .env
```

Edit `.env` if needed. The example file includes all necessary variables for both local and Docker development.

### Running with Docker Compose

Build and start all services:

```bash
docker-compose up --build
```

View logs:

```bash
docker-compose logs -f api
```

Stop services:

```bash
docker-compose down
```

Reset volumes (removes database data):

```bash
docker-compose down -v
```

### Accessing the API with Docker

The API runs automatically when you start Docker Compose. Access it via:

- **Direct API**: `http://localhost:8000` (bypasses gateway)
- **Via Gateway**: `http://localhost/api` (recommended)

All endpoints are accessible under `/api/` prefix when using the gateway:
- `http://localhost/api/health`
- `http://localhost/api/auth/register`
- `http://localhost/api/ideas`
- etc.

### Testing with Docker (Optional)

To run tests against the Docker PostgreSQL database:

```bash
docker-compose up -d db
export DATABASE_URL=postgresql://ideatecraft:ideatecraft@localhost:5432/ideatecraft_test
poetry run pytest -q
```

### Additional Environment Variables (Docker)

See `.env.example` for all available variables. Additional variables for Docker:

- `DATABASE_URL`: Database connection string
  - Local: `sqlite:///./ideatecraft.db`
  - Docker: `postgresql://ideatecraft:ideatecraft@db:5432/ideatecraft`
- `REDIS_URL`: Redis connection URL (default: `redis://localhost:6379/0`)
- `MEILI_URL`: Meilisearch server URL (default: `http://localhost:7700`)
- `MEILI_MASTER_KEY`: Meilisearch master key (default: `masterKey`)
- `POSTGRES_USER`: PostgreSQL username (default: `ideatecraft`)
- `POSTGRES_PASSWORD`: PostgreSQL password (default: `ideatecraft`)
- `POSTGRES_DB`: PostgreSQL database name (default: `ideatecraft`)
- `POSTGRES_PORT`: PostgreSQL port (default: `5432`)
- `NGINX_PORT`: Nginx gateway port (default: `80`)

---

## API Endpoints

### Health & Info

- `GET /` - API info
- `GET /health` - Health check

### Authentication

All auth endpoints use JWT tokens. The API issues both **access tokens** (short-lived) and **refresh tokens** (long-lived) for secure session management.

- `POST /auth/register` - Register a new user
  - Body: `{"email": "user@example.com", "password": "password123"}`
  - Returns: `{"access_token": "...", "refresh_token": "...", "token_type": "bearer", "user_id": "..."}`

- `POST /auth/login` - Login with email and password
  - Body: `{"email": "user@example.com", "password": "password123"}`
  - Returns: `{"access_token": "...", "refresh_token": "...", "token_type": "bearer", "user_id": "..."}`

- `POST /auth/refresh` - Exchange refresh token for new access token
  - Body: `{"refresh_token": "..."}`
  - Returns: `{"access_token": "...", "refresh_token": "...", "token_type": "bearer"}` (refresh token is rotated)
  - Rotates the refresh token for security (old token is invalidated, new one issued)

- `POST /auth/logout` - Revoke a refresh token
  - Body: `{"refresh_token": "..."}`
  - Returns: `204 No Content`
  - Revokes the provided refresh token (cannot be used to refresh again)

- `GET /auth/me` - Get current user info (requires authentication)
  - Headers: `Authorization: Bearer <access_token>`
  - Returns: `{"id": "...", "email": "...", "created_at": "..."}`

### Ideas

All idea endpoints require authentication via `Authorization: Bearer <token>` header.

- `POST /ideas` - Create a new idea
  - Body: `{"title": "Optional Title", "raw_text": "Idea content", "status": "pending"}`
  - Returns: Idea object
  - Status: `pending`, `in_progress`, `completed`, `archived` (default: `pending`)

- `GET /ideas` - List all ideas (owned + collaborated)
  - Returns: Array of idea objects

- `GET /ideas/{idea_id}` - Get a specific idea
  - Returns: Idea object
  - 403 if user doesn't own or collaborate on the idea

- `PUT /ideas/{idea_id}` - Update an idea
  - Body: `{"title": "Optional", "raw_text": "Optional", "status": "Optional"}`
  - Returns: Updated idea object
  - 403 if user is not owner or editor collaborator

- `DELETE /ideas/{idea_id}` - Delete an idea
  - Returns: 204 No Content
  - 403 if user is not the owner

### Collaborators

All collaborator endpoints require authentication.

- `POST /ideas/{idea_id}/collaborators` - Invite a collaborator (owner only)
  - Body: `{"collaborator_email": "collab@example.com", "role": "viewer" | "editor"}`
  - Returns: Collaboration object
  - 403 if user is not the idea owner

- `GET /ideas/{idea_id}/collaborators` - List collaborators
  - Returns: Array of collaboration objects
  - Accessible by owner and collaborators

### Search

- `GET /search?q=<query>` - Search ideas by title or raw_text
  - Requires authentication
  - Searches only ideas owned by or collaborated on by the user
  - Returns: Array of matching idea objects
  - Case-insensitive search

---

## Data Models

### User
- `id` (UUID)
- `email` (unique)
- `password_hash`
- `created_at`

### Idea
- `id` (UUID)
- `owner_id` (FK to User)
- `title` (nullable)
- `raw_text`
- `status` (enum: "pending", "in_progress", "completed", "archived")
- `created_at`
- `updated_at`

### Collaboration
- `id` (UUID)
- `idea_id` (FK to Idea)
- `collaborator_email`
- `role` (enum: "viewer", "editor")
- `created_at`

### RefreshToken
- `id` (UUID)
- `user_id` (FK to User)
- `token_hash` (hashed refresh token, unique, indexed)
- `created_at`
- `expires_at`
- `revoked_at` (nullable, set when token is revoked)
- `replaced_by_token_hash` (nullable, for token rotation tracking)
- `user_agent` (nullable, optional tracking)
- `ip_address` (nullable, optional tracking)

---

## Security

- Passwords are hashed using bcrypt
- **Access tokens**: Short-lived (default: 15 minutes) for API requests
- **Refresh tokens**: Long-lived (default: 14 days) stored hashed in database
- Refresh tokens are hashed using SHA-256 with a server-side pepper
- Token rotation: Refresh tokens are rotated on each refresh for security
- Token revocation: Refresh tokens can be revoked via logout endpoint
- All non-auth endpoints require Bearer token authentication
- Ownership checks ensure users can only access their own ideas unless they are collaborators
- Only idea owners can invite collaborators
- Only editors can update ideas (viewers can only read)
- Only owners can delete ideas

### Refresh Tokens and Token Hygiene

**What are refresh tokens and why they matter:**

Refresh tokens enable secure, long-lived sessions without requiring frequent re-authentication. This is especially important for mobile apps and Bubble frontends where users expect to stay logged in.

- **Access tokens** are short-lived (15 minutes) and used for API requests
- **Refresh tokens** are long-lived (14 days) and used to obtain new access tokens
- When an access token expires, the client uses the refresh token to get a new one
- This reduces the window of exposure if an access token is compromised

**Token Hygiene Best Practices:**

- **Never store raw refresh tokens in plain text** - They are hashed in the database
- **Revoke on logout** - Always call `/auth/logout` when users log out
- **Token rotation** - Each refresh invalidates the old token and issues a new one, reducing replay attack risk
- **Multiple devices** - Users can have multiple active refresh tokens (one per device)
- **Automatic cleanup** - Expired tokens are not usable (check `expires_at`)

**Bubble Integration Guidance:**

1. **Store tokens securely**:
   - Store `access_token` and `refresh_token` in Bubble's secure storage
   - Never expose refresh tokens in client-side code or logs

2. **Token usage flow**:
   - Use `access_token` in the `Authorization: Bearer <token>` header for all API requests
   - If you receive a `401 Unauthorized` response:
     - Call `POST /auth/refresh` with the `refresh_token`
     - Update your stored `access_token` and `refresh_token` with the new values
     - Retry the original request with the new `access_token`

3. **Logout handling**:
   - Always call `POST /auth/logout` with the `refresh_token` when users log out
   - Clear both tokens from client storage

4. **Example implementation pattern**:
   ```javascript
   // Pseudo-code for Bubble workflow
   function makeApiRequest(endpoint, data) {
     let response = api.call(endpoint, {
       headers: { "Authorization": "Bearer " + access_token },
       data: data
     });
     
     if (response.status == 401) {
       // Token expired, refresh it
       let refreshResponse = api.call("/auth/refresh", {
         data: { refresh_token: refresh_token }
       });
       access_token = refreshResponse.access_token;
       refresh_token = refreshResponse.refresh_token;
       
       // Retry original request
       response = api.call(endpoint, {
         headers: { "Authorization": "Bearer " + access_token },
         data: data
       });
     }
     
     return response;
   }
   ```

---

## Architecture

- **Framework**: FastAPI
- **ORM**: SQLModel (SQLAlchemy-based)
- **Database**: SQLite (local dev), PostgreSQL (Docker)
- **Authentication**: JWT with python-jose
- **Password Hashing**: bcrypt
- **CORS**: Configurable via environment variables

---

## Infrastructure Services

### Nginx (API Gateway)

Nginx acts as a reverse proxy and API gateway, routing all requests from `/api/*` to the FastAPI application. This provides:

- Single entry point for all API requests
- Request routing and load balancing capabilities
- Header forwarding (Host, X-Forwarded-For, X-Forwarded-Proto)
- Future-ready for SSL termination and rate limiting

Access the API via `http://localhost/api` when using Docker Compose.

### PostgreSQL

PostgreSQL is a powerful, open-source relational database system. In this project:

- Used as the production database in Docker environments
- Provides ACID compliance and advanced features
- Version 16-alpine for minimal image size
- Data persisted in Docker volumes

Local development uses SQLite for simplicity, while Docker uses PostgreSQL for production-like testing.

### Redis

Redis is an in-memory data structure store used as a cache and message broker. In this project:

- Available for future caching implementations
- Ready for session storage and rate limiting
- Can be used for Celery task queue (next stage)

Currently configured but not actively used. Will be integrated in future stages.

### Meilisearch

Meilisearch provides an intuitive search-as-you-type experience with typo tolerance and instant results. In this project:

- Service is running and configured
- Master key authentication enabled
- Ready for integration in the next stage to replace basic SQLite search

The current search endpoint uses basic database queries. Meilisearch integration will provide advanced search capabilities.

### Docker & Docker Compose

Docker containerizes the application for consistent development and deployment. Docker Compose orchestrates multiple services:

- **api**: FastAPI application
- **db**: PostgreSQL database
- **redis**: Redis cache
- **meilisearch**: Search engine
- **nginx**: API gateway

All services communicate via a Docker network and include health checks for proper startup ordering.

---

## Project Structure

```
app/
  ├── main.py              # FastAPI app, routers, CORS, lifespan
  ├── core/
  │   ├── config.py        # Configuration from environment
  │   ├── security.py      # JWT and password utilities
  │   └── deps.py          # FastAPI dependencies (get_current_user, get_db)
  ├── db/
  │   ├── session.py       # DB session, engine, init_db
  │   └── models.py        # SQLModel models (User, Idea, Collaboration)
  ├── api/
  │   ├── router.py        # Main API router
  │   └── routes/
  │       ├── auth.py      # Register, login, me endpoints
  │       ├── ideas.py     # Ideas CRUD endpoints
  │       ├── collaborators.py  # Collaborator invite/list
  │       └── search.py    # Search endpoint
  └── schemas/
      ├── auth.py          # Auth request/response schemas
      ├── ideas.py         # Idea request/response schemas
      └── collaborators.py  # Collaborator request/response schemas

tests/
  ├── conftest.py          # Test fixtures and DB setup
  ├── test_main.py         # Health check tests
  ├── test_auth.py         # Auth endpoint tests
  ├── test_ideas.py        # Ideas CRUD tests
  ├── test_collaborators.py  # Collaborator tests
  └── test_search.py       # Search tests

docker/
  └── nginx/
      └── nginx.conf       # Nginx gateway configuration
```

---

## Testing the API

### Using cURL

**Register a user:**

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

Response includes both `access_token` and `refresh_token`:
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer",
  "user_id": "..."
}
```

**Login:**

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

**Refresh access token:**

```bash
# Save refresh_token from login/register response
REFRESH_TOKEN="your_refresh_token_here"

curl -X POST http://127.0.0.1:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d "{\"refresh_token\": \"$REFRESH_TOKEN\"}"
```

Response includes new tokens (old refresh token is invalidated):
```json
{
  "access_token": "...",
  "refresh_token": "...",
  "token_type": "bearer"
}
```

**Logout (revoke refresh token):**

```bash
curl -X POST http://127.0.0.1:8000/auth/logout \
  -H "Content-Type: application/json" \
  -d "{\"refresh_token\": \"$REFRESH_TOKEN\"}"
```

Returns `204 No Content` on success.

**Create an idea (using access token):**

```bash
# Save access_token from login/register/refresh response
ACCESS_TOKEN="your_access_token_here"

curl -X POST http://127.0.0.1:8000/ideas \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{"title": "My Idea", "raw_text": "This is my idea"}'
```

### Using Swagger UI

1. Navigate to `http://127.0.0.1:8000/docs` (local) or `http://localhost/api/docs` (via gateway)
2. Click "Authorize" button
3. Enter your token (from register/login)
4. Test endpoints directly in the browser

### Using Postman

Import the provided Postman collection:
- `IdeateCraft_API.postman_collection.json`
- `IdeateCraft_Environment.postman_environment.json`

The collection includes all endpoints with auto-saved tokens and IDs.

---

## Stage C: Database Migrations with Alembic

### What is Alembic?

Alembic is a popular database migration tool for Python applications, tightly integrated with the SQLAlchemy library. It provides version control for your database schema, allowing you to evolve your database structure over time without losing data.

### Why Database Migrations Matter

**Why auto-creating tables is dangerous in production:**
- Auto-creating tables on startup can lead to data loss if the schema changes
- No version control means you can't track what changed or when
- Multiple environments (dev, staging, prod) can drift out of sync
- Rollbacks become impossible without manual intervention

**How migrations prevent data loss:**
- Migrations are versioned and tracked in your codebase
- Each migration can include data transformations alongside schema changes
- You can test migrations before applying them to production
- Rollbacks are as simple as running `alembic downgrade`

**Why this matters for scaling teams and long-lived apps:**
- Team members can see exactly what database changes were made
- New developers can set up their database with a single command
- Production deployments become predictable and reversible
- Schema changes are reviewed in pull requests alongside code changes

### Using Alembic in IdeateCraft

#### Initial Setup

The initial migration has already been generated. To create new migrations:

```bash
# Generate a new migration from model changes
poetry run alembic revision --autogenerate -m "description of changes"
```

#### Applying Migrations

**Local Development (SQLite):**
```bash
# Apply all pending migrations
poetry run alembic upgrade head

# Apply one migration at a time
poetry run alembic upgrade +1

# Rollback one migration
poetry run alembic downgrade -1

# Rollback all migrations
poetry run alembic downgrade base
```

**Docker/PostgreSQL:**
```bash
# Run migrations in the API container
docker-compose exec api poetry run alembic upgrade head

# Or run migrations locally against Docker PostgreSQL
export DATABASE_URL=postgresql://ideatecraft:ideatecraft@localhost:5432/ideatecraft
poetry run alembic upgrade head
```

#### Common Commands

- `alembic current` - Show current database revision
- `alembic history` - Show migration history
- `alembic show <revision>` - Show details of a specific migration
- `alembic upgrade head` - Apply all pending migrations
- `alembic downgrade -1` - Rollback the last migration

### DB_AUTO_CREATE Explained

**What it does:**
The `DB_AUTO_CREATE` environment variable controls whether tables are automatically created on application startup. When enabled, SQLModel will create all tables defined in your models if they don't exist.

**When to enable it:**
- **Local development only** - Set `DB_AUTO_CREATE=true` in your `.env` file for quick local testing
- **SQLite development** - Useful when you want to quickly reset your local database

**Why it should be false in production:**
- **Safety** - Prevents accidental schema changes in production
- **Control** - Forces you to use migrations for all schema changes
- **Consistency** - Ensures all environments use the same migration path
- **Auditability** - All schema changes are tracked in version control

**Configuration:**
```bash
# .env file
DB_AUTO_CREATE=false  # Production-safe default
DB_AUTO_CREATE=true   # Local development only
```

**Important:** Even with `DB_AUTO_CREATE=true`, you should still use Alembic migrations for any schema changes. Auto-create is only for initial local setup convenience.

### Running Migrations for Refresh Tokens

After pulling the latest code with refresh token support:

```bash
# Local development
poetry run alembic upgrade head

# Docker
docker-compose exec api poetry run alembic upgrade head
```

This will create the `refresh_tokens` table needed for token management.

### Celery

Celery is a distributed task queue that enables asynchronous job processing. It will be used for:

- Background task processing (e.g., AI idea analysis, email notifications)
- Scheduled tasks (e.g., periodic data cleanup)
- Long-running operations that shouldn't block API requests
- Integration with Redis as the message broker

This will allow the API to remain responsive while processing intensive operations in the background.

### Meilisearch Integration

The Meilisearch service is already running. The next step is to:

- Replace the current SQLite-based search with Meilisearch
- Index ideas for fast, typo-tolerant search
- Implement advanced search features (filtering, sorting, faceting)
- Provide instant search-as-you-type functionality

---

## Development Stages Summary

1. **Stage A**: Initial setup with Poetry, FastAPI, SQLite, JWT auth, and core REST APIs
2. **Stage B**: Docker Compose infrastructure with PostgreSQL, Redis, Meilisearch, and Nginx gateway
3. **Stage C**: Database migrations with Alembic - version-controlled schema management
4. **Stage D**: JWT refresh tokens with token hygiene - secure session management with rotation and revocation
5. **Next**: Celery integration for background tasks and Meilisearch search implementation
