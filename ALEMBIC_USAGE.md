# Alembic Usage Guide

## Quick Start

### Running Migrations Locally (SQLite)

```bash
# Apply all pending migrations
poetry run alembic upgrade head

# Check current migration version
poetry run alembic current

# View migration history
poetry run alembic history
```

### Running Migrations in Docker (PostgreSQL)

```bash
# Option 1: Run migrations inside the API container
docker-compose exec api poetry run alembic upgrade head

# Option 2: Run migrations locally against Docker PostgreSQL
export DATABASE_URL=postgresql://ideatecraft:ideatecraft@localhost:5432/ideatecraft
poetry run alembic upgrade head
```

## Creating New Migrations

When you modify models in `app/db/models.py`:

```bash
# Generate a new migration
poetry run alembic revision --autogenerate -m "description of changes"

# Review the generated migration file in alembic/versions/
# Then apply it
poetry run alembic upgrade head
```

## Rolling Back Migrations

```bash
# Rollback one migration
poetry run alembic downgrade -1

# Rollback to a specific revision
poetry run alembic downgrade <revision_id>

# Rollback all migrations
poetry run alembic downgrade base
```

## Important Notes

1. **Always review auto-generated migrations** - Alembic may not detect all changes correctly
2. **Test migrations in development first** - Never run untested migrations in production
3. **Keep DB_AUTO_CREATE=false in production** - Use migrations for all schema changes
4. **Commit migration files** - Migration files should be version controlled

## Troubleshooting

### "Target database is not up to date"
This means there are pending migrations. Run `alembic upgrade head`.

### "Can't locate revision identified by..."
The database has a migration version that doesn't exist in your codebase. This can happen if:
- You're on a different branch
- Migration files were deleted
- Database is out of sync

Solution: Check `alembic current` and compare with `alembic history`.

