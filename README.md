# LemoNotes

A notes, journal, and to-do application built with FastAPI following hexagonal/clean architecture principles.

## Features

- **Notes Management**: Create, read, update, delete notes with Markdown support
- **Tagging System**: Organize notes with tags
- **Multi-tenancy**: Secure tenant isolation
- **File Storage**: Support for attachments and exports (MinIO/S3)
- **Authentication**: OIDC integration with Keycloak
- **Clean Architecture**: Hexagonal architecture with clear separation of concerns
- **Async Support**: Built with FastAPI and SQLAlchemy 2 async
- **Type Safety**: Full type hints with Pydantic 2

## Architecture

The application follows hexagonal/clean architecture principles:

```
app/
├── notes/
│   ├── domain/          # Business entities, value objects, ports, errors
│   ├── application/     # Use cases, DTOs, application services
│   ├── infra/           # Database, external services, implementations
│   └── api/             # HTTP API, routers, dependencies
├── common/              # Shared settings and utilities
└── main.py              # FastAPI application entry point
```

### Key Principles

- **Domain Independence**: Domain layer has no external dependencies
- **Dependency Inversion**: Infrastructure implements domain interfaces
- **Port-Adapter Pattern**: Clear boundaries between layers
- **Immutable Entities**: Domain entities are immutable by default
- **Rich Domain Model**: Business logic in domain entities and services

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- PostgreSQL (or use Docker Compose)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd lemonotes
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy environment configuration:
```bash
cp .env.example .env
```

5. Start infrastructure services:
```bash
docker-compose up -d postgres minio
```

6. Run database migrations:
```bash
alembic upgrade head
```

7. Start the development server:
```bash
python main.py
```

The API will be available at `http://localhost:7100`.

### API Documentation

- **Interactive docs**: `http://localhost:7100/docs`
- **ReDoc**: `http://localhost:7100/redoc`
- **Health check**: `http://localhost:7100/healthz`

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test categories
pytest -m unit
pytest -m integration
```

### Code Quality

```bash
# Lint and format
ruff check .
ruff format .

# Type checking
mypy app/
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Configuration

Configuration is managed through environment variables. See `.env.example` for all available options.

### Key Settings

- `DATABASE_URL`: PostgreSQL connection string
- `OIDC_SERVER_URL`: Keycloak server URL
- `MINIO_ENDPOINT`: Object storage endpoint (optional)

### Development vs Production

The application automatically detects the environment based on the `ENVIRONMENT` variable:

- `development`: Uses dev auth service, enables debug features
- `production`: Requires proper OIDC configuration, enhanced security

## API Usage

### Authentication

All API endpoints require authentication. In development mode, any token is accepted.

```bash
curl -H "Authorization: Bearer your-token" http://localhost:7100/api/v1/notes/
```

### Basic Operations

```bash
# Create a note
curl -X POST http://localhost:7100/api/v1/notes/ \
  -H "Authorization: Bearer token" \
  -H "Content-Type: application/json" \
  -d '{"title": "My Note", "body_md": "# Hello World", "tags": ["example"]}'

# Get a note
curl http://localhost:7100/api/v1/notes/{note-id} \
  -H "Authorization: Bearer token"
```

## Deployment

### Docker

```bash
# Build image
docker build -t lemonotes .

# Run with environment
docker run -p 7100:7100 --env-file .env lemonotes
```

### Infrastructure

The `docker-compose.yml` includes all necessary services:

- **PostgreSQL**: Primary database
- **MinIO**: S3-compatible object storage
- **Keycloak**: OIDC authentication provider
- **Redis**: Caching (for future use)

## Future Enhancements

This is the initial implementation focusing on the core architecture. Future enhancements may include:

- **Microservices**: Split into separate services
- **Event Sourcing**: Add event-driven architecture
- **CQRS**: Separate read/write models
- **NoSQL**: MongoDB integration
- **Real-time**: WebSocket support
- **Mobile**: React Native app
- **AI Features**: Smart tagging, content suggestions

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes following the architecture principles
4. Add tests for new functionality
5. Ensure all tests pass and code quality checks succeed
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

This project is licensed under the GPLv3 - see the LICENSE file for details.
