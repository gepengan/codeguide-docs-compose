flowchart TD
    Frontend[Laravel Filament Admin Panel] -->|API request| Backend[FastAPI Backend API]
    Backend -->|Query metadata| Database[PostgreSQL Database]
    Backend -->|Enqueue processing task| Cache[Redis Message Broker]
    Cache -->|Deliver task| Worker[Celery Worker]
    Worker -->|Read file from input\nshared volume| InputFolder[Input Folder Volume]
    Worker -->|Write result to output\nshared volume| OutputFolder[Output Folder Volume]
    Worker -->|Update processing status| Database
    Backend -->|Return response| Frontend