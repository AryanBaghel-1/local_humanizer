from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from docx import Document

from app.config import INPUT_DIRECTORY, MAX_UPLOAD_SIZE_BYTES, OUTPUT_DIRECTORY
from app.services.document import read_docx_file, read_text_file, save_uploaded_file, write_docx_file, write_text_file
from app.services.humanizer import HumanizerService
from app.services.ollama import OllamaService

router = APIRouter()


@router.get("/api/models")
def list_models():
    try:
        models = OllamaService().list_models()
        return {"models": models}
    except Exception:
        return {"models": []}


@router.post("/api/humanize")
async def humanize_text(payload: dict):
    text = (payload or {}).get("text", "").strip()
    model = (payload or {}).get("model") or "mistral:latest"
    style = (payload or {}).get("style") or "natural"

    if not text:
        raise HTTPException(status_code=400, detail="Input text is empty. Add some content and try again.")

    try:
        service = HumanizerService()
        response = service.process_text(text=text, model=model, style=style)
        return response
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - user-facing catch-all
        raise HTTPException(status_code=500, detail="The request could not be completed. Please try again.") from exc


@router.post("/api/humanize/file")
async def humanize_file(
    file: UploadFile = File(...),
    model: str = Form("mistral:latest"),
    style: str = Form("natural"),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file was uploaded.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".txt", ".docx"}:
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload a .txt or .docx file.")

    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File is too large for processing.")

    try:
        saved_path = save_uploaded_file(file.filename, content, INPUT_DIRECTORY)
        if suffix == ".txt":
            source_text = read_text_file(saved_path)
        else:
            source_text = read_docx_file(saved_path)

        service = HumanizerService()
        response = service.process_text(text=source_text, model=model, style=style)
        response["source_text"] = source_text
        return response
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Could not process the uploaded file. Please check the file and try again.") from exc


@router.post("/api/export/txt")
async def export_txt(payload: dict):
    text = (payload or {}).get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="No text to export.")

    file_name = "humanized_output.txt"
    output_path = OUTPUT_DIRECTORY / file_name
    write_text_file(output_path, text)
    return Response(content=text.encode("utf-8"), media_type="text/plain", headers={"Content-Disposition": f"attachment; filename={file_name}"})


@router.post("/api/export/docx")
async def export_docx(payload: dict):
    text = (payload or {}).get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="No text to export.")

    file_name = "humanized_output.docx"
    output_path = OUTPUT_DIRECTORY / file_name
    write_docx_file(output_path, text)

    doc = Document()
    for paragraph in text.split("\n\n"):
        clean = paragraph.strip()
        if clean:
            doc.add_paragraph(clean)

    buffer = __import__("io").BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return Response(content=buffer.getvalue(), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers={"Content-Disposition": f"attachment; filename={file_name}"})
