# Testing Docker Setup

## Check Service Status

Check if all services are running:

```bash
docker-compose ps
```

All services should show "Up" status. If any show "unhealthy", check logs:

```bash
docker-compose logs <service-name>
```

## Test API Endpoints

### Via Nginx Gateway (Recommended)

All endpoints are accessible under `/api/` prefix:

```bash
# Health check
curl http://localhost/api/health

# API info
curl http://localhost/api/

# Register user
curl -X POST http://localhost/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'

# Login
curl -X POST http://localhost/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

### Direct API Access (Bypass Gateway)

```bash
# Health check
curl http://localhost:8000/health

# API info
curl http://localhost:8000/
```

## View Logs

View logs for all services:

```bash
docker-compose logs -f
```

View logs for specific service:

```bash
docker-compose logs -f api
docker-compose logs -f db
docker-compose logs -f nginx
```

## Check Database

Connect to PostgreSQL:

```bash
docker-compose exec db psql -U ideatecraft -d ideatecraft
```

Then run SQL queries:

```sql
\dt  -- List tables
SELECT * FROM users;
SELECT * FROM ideas;
```

## Test Services Individually

### Redis

```bash
docker-compose exec redis redis-cli ping
# Should return: PONG
```

### Meilisearch

```bash
curl http://localhost:7700/health
# Should return: {"status":"available"}
```

### PostgreSQL

```bash
docker-compose exec db pg_isready -U ideatecraft
# Should return: postgresql://ideatecraft@localhost:5432/postgres:5432 - accepting connections
```

## Access Swagger UI

- Via Gateway: http://localhost/api/docs
- Direct: http://localhost:8000/docs

## Common Issues

### Services Not Starting

1. Check Docker is running: `docker ps`
2. Check logs: `docker-compose logs`
3. Restart services: `docker-compose restart`

### Database Connection Issues

1. Check database is healthy: `docker-compose ps db`
2. Check database logs: `docker-compose logs db`
3. Verify DATABASE_URL in api service: `docker-compose exec api env | grep DATABASE_URL`

### Meilisearch Health Check Failing

The healthcheck has been updated to use `curl` instead of `wget`. If it still fails:

1. Check Meilisearch logs: `docker-compose logs meilisearch`
2. Try accessing directly: `curl http://localhost:7700/health`
3. Restart the service: `docker-compose restart meilisearch`

