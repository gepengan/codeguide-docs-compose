# Backend Structure Document

This document outlines the backend setup for our Document Management System (DMS). It covers the architecture, database, APIs, hosting, infrastructure, security, and maintenance in clear, everyday language.

## 1. Backend Architecture

We use a decoupled, container-based design where each major piece runs in its own Docker container. This approach:

- Separates concerns: frontend, API, background tasks, and database each do one job.
- Makes scaling easier: you can add more API or worker containers when load increases.
- Helps keep the code clean and maintainable.

Key frameworks and patterns:

- FastAPI for the backend service, following an API-first design with OpenAPI documentation.
- Pydantic models for data validation and clear request/response contracts.
- Celery for asynchronous, long-running tasks (e.g., OCR or thumbnail generation).
- Docker Compose to orchestrate all services with a single configuration file.

How this supports our goals:

- Scalability: Add more API or worker containers as demand grows.
- Maintainability: Clear separation means developers can work independently on each service.
- Performance: Lightweight FastAPI and asynchronous tasks keep responses fast.

## 2. Database Management

We store structured data in PostgreSQL and use Redis as a message broker and cache.

Database technology:

- PostgreSQL (relational SQL database) for users, documents, and task metadata.
- Alembic for version-controlled database migrations.

Data storage and access:

- SQLAlchemy or the built-in FastAPI async driver to talk to PostgreSQL.
- Redis for queuing Celery tasks and optionally caching frequent queries.
- Shared Docker volumes for raw file storage (input) and processed output files.

Best practices:

- Keep database credentials in environment variables, not in code.
- Version‐control all schema changes with Alembic migration scripts.
- Use indexes on fields that are commonly searched (e.g., document status, creation date).

## 3. Database Schema

### Human-Readable Overview

We have three main tables:

1. **users**: Stores user credentials and profiles.
2. **documents**: Tracks each file’s metadata, file paths, and processing status.
3. **processing_tasks**: Logs each asynchronous job related to a document.

### SQL Schema (PostgreSQL)

```sql
-- 1. Users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Documents
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    file_name TEXT NOT NULL,
    input_path TEXT NOT NULL,
    output_path TEXT,
    status TEXT NOT NULL DEFAULT 'pending', -- e.g., pending, processing, completed, failed
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Processing Tasks
CREATE TABLE processing_tasks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id),
    celery_task_id TEXT NOT NULL,
    task_type TEXT NOT NULL,        -- e.g., 'ocr', 'thumbnail'
    status TEXT NOT NULL,           -- e.g., 'queued', 'started', 'success', 'failure'
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    error_message TEXT
);
```

## 4. API Design and Endpoints

We use a RESTful style under `/api/v1/`. FastAPI automatically generates documentation and lets us split routes into modules.

Key endpoints:

- **Auth**
  - POST `/api/v1/auth/register` : Create a new user account.
  - POST `/api/v1/auth/login` : Authenticate and get a JWT token.

- **Documents**
  - GET `/api/v1/documents` : List all documents for the authenticated user.
  - POST `/api/v1/documents` : Upload a new document file and create a record.
  - GET `/api/v1/documents/{id}` : Get metadata for a single document.
  - GET `/api/v1/documents/{id}/download` : Download the processed file.
  - DELETE `/api/v1/documents/{id}` : Remove a document and its records.

- **Task Status**
  - GET `/api/v1/documents/{id}/status` : Check processing status (pending, processing, done).

How it fits together:

- The Laravel/Filament frontend calls these endpoints using JWT tokens.
- FastAPI validates input via Pydantic and returns clear JSON responses.
- When a document is uploaded, the API enqueues a Celery task and immediately returns a “pending” status.

## 5. Hosting Solutions

We host all containers in a cloud environment (AWS, DigitalOcean, etc.) or on-premises servers. Options include:

- **Docker Compose on a VM**: Simple to set up, good for small to medium loads.
- **Container Service (e.g., AWS ECS/Fargate)**: Managed service, auto-scaling, and integration with RDS and ElastiCache.

Benefits of our choice:

- Reliability: Using managed database (RDS) and cache (ElastiCache) reduces operational overhead.
- Scalability: Easily add more API or worker tasks in ECS or on multiple VMs.
- Cost-effectiveness: Pay only for what you use, with predictable monthly bills.

## 6. Infrastructure Components

- **Load Balancer**: Distributes API requests across multiple FastAPI containers.
- **Redis**: Acts as both a message broker for Celery and an optional caching layer.
- **CDN (e.g., Cloudflare / AWS CloudFront)**: Serves static assets (CSS, JS) and large files quickly worldwide.
- **Reverse Proxy (Nginx)**: Routes `/api/` traffic to FastAPI, handles TLS termination.
- **Shared Volumes**: Docker volumes or cloud‐backed file shares (e.g., AWS EFS) for input/output folders.

These components work together to:

- Balance traffic and prevent any single container from being overloaded.
- Speed up content delivery to end users.
- Provide a unified file storage location for all services.

## 7. Security Measures

We protect user data and comply with regulations through:

- **Authentication & Authorization**
  - JWT tokens for stateless, secure API access.
  - Role‐based checks in FastAPI endpoints.
- **Encryption**
  - TLS/SSL for all HTTP traffic.
  - AES-256 encryption at rest for database and file storage (managed by the cloud provider).
- **Input Validation**
  - Pydantic schemas prevent invalid data from entering the system.
- **Secret Management**
  - Environment variables stored securely (e.g., AWS Secrets Manager).
- **Rate Limiting & Logging**
  - Simple rate limiting on sensitive endpoints to prevent abuse.
  - Structured logs for monitoring and forensic analysis.

## 8. Monitoring and Maintenance

To keep the backend healthy:

- **Monitoring Tools**
  - Prometheus & Grafana for metrics (CPU, memory, request latency).
  - Sentry or Datadog for error tracking in FastAPI and Celery.
- **Logging**
  - Centralized log aggregation (e.g., ELK stack or CloudWatch) with JSON formatting.
- **Maintenance Practices**
  - Scheduled database backups and automated restore tests.
  - Regular dependency updates and security patching via CI/CD.
  - Health check endpoints (`/healthz`) for container restarts.

## 9. Conclusion and Overall Backend Summary

Our backend is a modern, API-first system built with FastAPI, PostgreSQL, Celery, and Docker. It’s designed to be:

- **Scalable**: Add more containers as needed without downtime.
- **Maintainable**: Clear service boundaries make updates and bug fixes easier.
- **Performant**: Asynchronous task processing and caching keep the UI responsive.
- **Secure**: Industry-standard encryption, token-based auth, and input validation.

This setup aligns perfectly with our goal of a robust, user-friendly Document Management System. By leveraging containerization and cloud infrastructure, we ensure reliability, cost control, and rapid feature delivery.