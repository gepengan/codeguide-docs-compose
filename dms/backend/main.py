from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import os
import redis
from celery import Celery
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="Document Management System API",
    description="FastAPI backend for document processing and management",
    version="1.0.0"
)

# Celery configuration
celery_app = Celery(
    "worker",
    broker=os.getenv("CELERY_BROKER_URL", "redis://cache:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://cache:6379/0")
)

# Redis client
redis_client = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://cache:6379/0"))

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Document Management System API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint for Docker health checks"""
    try:
        # Test Redis connection
        redis_client.ping()

        # Test Celery connection
        celery_app.control.inspect().stats()

        return {
            "status": "healthy",
            "redis": "connected",
            "celery": "connected"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

@app.get("/files/input")
async def list_input_files():
    """List files in the input directory"""
    input_path = os.getenv("INPUT_FOLDER_PATH", "/app/shared/input")
    try:
        files = os.listdir(input_path)
        return {"input_files": files, "count": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading input directory: {str(e)}")

@app.get("/files/output")
async def list_output_files():
    """List files in the output directory"""
    output_path = os.getenv("OUTPUT_FOLDER_PATH", "/app/shared/output")
    try:
        files = os.listdir(output_path)
        return {"output_files": files, "count": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading output directory: {str(e)}")

# Celery task example for OCR processing
@celery_app.task
def process_document_ocr(file_path: str):
    """Example Celery task for OCR processing"""
    # This would integrate with OCR libraries in a real implementation
    return {
        "file": file_path,
        "status": "processed",
        "extracted_text": "Sample OCR text processing result"
    }

@app.post("/process/{filename}")
async def process_file(filename: str):
    """Trigger document processing via Celery"""
    input_path = os.getenv("INPUT_FOLDER_PATH", "/app/shared/input")
    file_path = os.path.join(input_path, filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File {filename} not found in input directory")

    # Queue the OCR processing task
    task = process_document_ocr.delay(file_path)

    return {
        "message": f"File {filename} queued for processing",
        "task_id": task.id,
        "status": "queued"
    }

@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """Check status of a Celery task"""
    result = celery_app.AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)