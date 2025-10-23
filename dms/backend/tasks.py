from celery import Celery
from celery_app import celery_app
import os
import shutil
from typing import Dict, Any

@celery_app.task
def process_document_ocr(file_path: str) -> Dict[str, Any]:
    """
    Process a document through OCR and save the results.

    Args:
        file_path: Path to the file to process

    Returns:
        Dictionary with processing results
    """
    try:
        input_path = os.getenv("INPUT_FOLDER_PATH", "/app/shared/input")
        output_path = os.getenv("OUTPUT_FOLDER_PATH", "/app/shared/output")

        filename = os.path.basename(file_path)

        # Check if file exists
        if not os.path.exists(file_path):
            return {
                "error": f"File not found: {file_path}",
                "status": "failed"
            }

        # Simulate OCR processing (in real implementation, use OCR libraries)
        # This is where you would integrate with Tesseract, PaddleOCR, etc.
        processed_text = f"OCR processed text for {filename}"

        # Create output filename (could be renamed based on content)
        output_filename = f"processed_{filename.replace('.pdf', '.txt')}"
        output_file_path = os.path.join(output_path, output_filename)

        # Write processed text to output file
        with open(output_file_path, 'w', encoding='utf-8') as f:
            f.write(processed_text)

        # Optionally move original file to processed folder
        # processed_folder = os.path.join(input_path, "processed")
        # os.makedirs(processed_folder, exist_ok=True)
        # shutil.move(file_path, os.path.join(processed_folder, filename))

        return {
            "file": filename,
            "status": "completed",
            "output_file": output_filename,
            "extracted_text": processed_text[:200] + "..." if len(processed_text) > 200 else processed_text,
            "message": "Document processed successfully"
        }

    except Exception as e:
        return {
            "file": os.path.basename(file_path) if file_path else "unknown",
            "status": "failed",
            "error": str(e),
            "message": "Document processing failed"
        }

@celery_app.task
def rename_document_based_on_content(file_path: str, extracted_name: str) -> Dict[str, Any]:
    """
    Rename a document based on extracted content.

    Args:
        file_path: Original file path
        extracted_name: New name based on content analysis

    Returns:
        Dictionary with renaming results
    """
    try:
        input_path = os.getenv("INPUT_FOLDER_PATH", "/app/shared/input")
        output_path = os.getenv("OUTPUT_FOLDER_PATH", "/app/shared/output")

        filename = os.path.basename(file_path)
        file_extension = os.path.splitext(filename)[1]

        # Create new filename
        new_filename = f"{extracted_name}{file_extension}"
        new_file_path = os.path.join(output_path, new_filename)

        # Copy file to output with new name
        shutil.copy2(file_path, new_file_path)

        return {
            "original_file": filename,
            "new_file": new_filename,
            "status": "completed",
            "message": f"Document renamed from {filename} to {new_filename}"
        }

    except Exception as e:
        return {
            "original_file": os.path.basename(file_path) if file_path else "unknown",
            "status": "failed",
            "error": str(e),
            "message": "Document renaming failed"
        }

@celery_app.task
def batch_process_documents() -> Dict[str, Any]:
    """
    Process all documents in the input folder.

    Returns:
        Dictionary with batch processing results
    """
    try:
        input_path = os.getenv("INPUT_FOLDER_PATH", "/app/shared/input")

        if not os.path.exists(input_path):
            return {
                "status": "failed",
                "error": f"Input directory not found: {input_path}"
            }

        # Get list of files to process
        files = [f for f in os.listdir(input_path)
                if os.path.isfile(os.path.join(input_path, f)) and not f.startswith('.')]

        if not files:
            return {
                "status": "completed",
                "files_found": 0,
                "message": "No files to process"
            }

        # Queue individual processing tasks
        task_ids = []
        for filename in files:
            file_path = os.path.join(input_path, filename)
            task = process_document_ocr.delay(file_path)
            task_ids.append(task.id)

        return {
            "status": "queued",
            "files_found": len(files),
            "task_ids": task_ids,
            "message": f"Queued {len(files)} files for processing"
        }

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e),
            "message": "Batch processing failed"
        }