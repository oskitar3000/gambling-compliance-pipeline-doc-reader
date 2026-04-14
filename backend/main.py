import os
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from analyzer import analyze_document
from exporter import export_as_excel, export_as_json
from extractor import extract_text
from schemas import DOCUMENT_SCHEMAS, ExportRequest

app = FastAPI(
    title="Gambling Compliance Pipeline API",
    description="AI-powered extraction of structured data from gambling compliance documents.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE_MB = 20
MAX_FILE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/extract")
async def extract(
    file: UploadFile = File(...),
    doc_type: str = Form(...),
):
    """
    Accept a PDF or image upload and return extracted compliance data as JSON.

    - **file**: PDF or image file (PNG, JPG, TIFF, etc.)
    - **doc_type**: One of kyc | source_of_funds | risk_report | affiliate_contract | sar
    """
    if doc_type not in DOCUMENT_SCHEMAS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type '{doc_type}'. "
            f"Valid options: {list(DOCUMENT_SCHEMAS.keys())}",
        )

    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the {MAX_FILE_SIZE_MB} MB size limit.",
        )

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        text = extract_text(file_bytes, file.filename or "upload")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    try:
        extracted = analyze_document(text, doc_type)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {exc}",
        )

    return extracted


@app.post("/api/export/excel")
def export_excel(body: ExportRequest):
    """
    Convert previously extracted data to an Excel (.xlsx) file download.

    - **data**: The JSON object returned by /api/extract
    - **doc_type**: The same document type used during extraction
    """
    if body.doc_type not in DOCUMENT_SCHEMAS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type '{body.doc_type}'.",
        )

    try:
        xlsx_bytes = export_as_excel(body.data, body.doc_type)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Excel export failed: {exc}")

    filename = f"{body.doc_type}_extraction.xlsx"
    return Response(
        content=xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
