# Document Management System (DMS)

A multi-container document management system built with Docker Compose, featuring Laravel/Filament frontend and FastAPI backend with Celery task processing.

## Architecture

This system simulates a document processing workflow that could be used with Synology NAS file shares:

- **Frontend**: Laravel with Filament v3 admin panel (Port 8000)
- **Backend**: FastAPI application (Port 8001)
- **Worker**: Celery task processor for async operations like OCR
- **Database**: PostgreSQL for data persistence
- **Cache**: Redis for caching and Celery message broker
- **Shared Storage**: Simulated NAS file shares via Docker volumes

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git

### Setup

1. **Clone and setup environment:**
   ```bash
   git clone <repository-url>
   cd document-management-system
   cp .env.example .env
   ```

2. **Build and start all services:**
   ```bash
   docker-compose up --build -d
   ```

3. **Check service status:**
   ```bash
   docker-compose ps
   ```

4. **View logs:**
   ```bash
   docker-compose logs -f
   ```

### Access Points

- **Frontend (Laravel/Filament)**: http://localhost:8000
- **Backend API**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs
- **Database**: localhost:5432
- **Redis**: localhost:6379

## Development Commands

### Docker Compose Commands

```bash
# Build all services
docker-compose build

# Start all services in background
docker-compose up -d

# Start with logs
docker-compose up

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild specific service
docker-compose build backend

# View logs for specific service
docker-compose logs -f backend
```

### Service Management

```bash
# Access backend container
docker-compose exec backend bash

# Access frontend container
docker-compose exec frontend bash

# Access database
docker-compose exec database psql -U dms_user -d dms_db

# Access Redis
docker-compose exec cache redis-cli
```

## Shared Storage

The system uses Docker named volumes to simulate NAS file shares:

- **input_folder**: `/app/shared/input` - Drop scanned PDFs here
- **output_folder**: `/app/shared/output` - Processed files appear here

### Adding Files for Processing

1. Copy files to the input volume:
   ```bash
   docker cp document.pdf dms-backend:/app/shared/input/
   ```

2. Process via API:
   ```bash
   curl -X POST http://localhost:8001/process/document.pdf
   ```

3. Check results:
   ```bash
   curl http://localhost:8001/files/output
   ```

## API Endpoints

### Backend API (FastAPI)

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /files/input` - List input files
- `GET /files/output` - List output files
- `POST /process/{filename}` - Process a file
- `GET /task/{task_id}` - Check task status
- `GET /docs` - Interactive API documentation

### Celery Tasks

Available background tasks:
- `process_document_ocr` - OCR processing
- `rename_document_based_on_content` - Smart renaming
- `batch_process_documents` - Process all input files

## Environment Variables

Key environment variables in `.env`:

```bash
# Database
POSTGRES_DB=dms_db
POSTGRES_USER=dms_user
POSTGRES_PASSWORD=dms_password

# Redis/Celery
REDIS_URL=redis://cache:6379/0
CELERY_BROKER_URL=redis://cache:6379/0

# Storage paths
INPUT_FOLDER_PATH=/app/shared/input
OUTPUT_FOLDER_PATH=/app/shared/output
```

## Service Dependencies

```
database (PostgreSQL)
    ↓
cache (Redis)
    ↓
backend (FastAPI) → worker (Celery)
    ↓
frontend (Laravel/Filament)
```

## Development Workflow

1. **File Upload**: Place PDFs in input folder
2. **API Request**: Frontend calls backend to process files
3. **Task Queue**: Backend queues OCR task to Celery
4. **Processing**: Worker performs OCR and file operations
5. **Results**: Processed files appear in output folder
6. **Notification**: Frontend can check task status and display results

## Monitoring

### Health Checks

- **Backend**: http://localhost:8001/health
- **Database**: Automatic Docker health check
- **Redis**: Automatic Docker health check

### Logs

Monitor different services:
```bash
# Backend API logs
docker-compose logs -f backend

# Worker processing logs
docker-compose logs -f worker

# Frontend web server logs
docker-compose logs -f frontend
```

## Production Considerations

For production deployment:

1. **Security**: Change default passwords and credentials
2. **Persistence**: Ensure proper volume backup strategies
3. **Scaling**: Consider multiple worker instances
4. **Monitoring**: Add proper logging and monitoring
5. **SSL**: Configure HTTPS termination
6. **Network**: Use private networks where appropriate

## Troubleshooting

### Common Issues

1. **Services not starting**: Check `docker-compose logs` for errors
2. **Database connection**: Ensure database is healthy first
3. **File permissions**: Check volume mount permissions
4. **Port conflicts**: Ensure ports 8000, 8001, 5432, 6379 are available

### Reset System

To completely reset the system:
```bash
docker-compose down -v
docker system prune -f
docker-compose up --build -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with `docker-compose up --build`
5. Submit a pull request

## License

This project is licensed under the MIT License.
