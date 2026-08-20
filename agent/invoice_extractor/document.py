"""Preparacion y conversion de documentos (imagen o PDF) para Gemini."""

from __future__ import annotations

import base64
import io

from PIL import Image, ImageOps

# Configuracion de normalizacion de imagen
MAX_DIMENSION = 2048


def _normalize_image(img: Image.Image) -> Image.Image:
    """Normaliza orientacion, dimensiones y formato de una imagen."""
    img = ImageOps.exif_transpose(img)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((MAX_DIMENSION, MAX_DIMENSION))
    return img


def _img_to_b64(img: Image.Image) -> tuple[str, str]:
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("ascii"), "image/jpeg"


def load_document(path: str) -> tuple[str, str, str]:
    """Carga una factura desde un archivo.

    Devuelve (image_base64, mime_type, text_content).
    Para imagenes se usa la imagen normalizada (text_content vacio).
    Para PDFs se extrae el texto de la factura (image_base64 vacio).
    """
    lower = path.lower()
    if lower.endswith(".pdf"):
        return _load_pdf(path)
    return _load_image(path)


def _load_image(path: str) -> tuple[str, str, str]:
    with Image.open(path) as img:
        normalized = _normalize_image(img)
    b64, mime = _img_to_b64(normalized)
    return b64, mime, ""


def _load_pdf(path: str) -> tuple[str, str, str]:
    from pypdf import PdfReader

    reader = PdfReader(path)
    text = _pdf_text(reader)
    if not text:
        raise ValueError(f"No se pudo extraer texto del PDF: {path}")
    # Una sola factura por ejecucion: texto de todas las paginas como contenido
    return "", "", text


def _pdf_text(reader) -> str:
    parts: list[str] = []
    for page in reader.pages:
        try:
            t = page.extract_text()
            if t:
                parts.append(t)
        except Exception:
            continue
    return "\n".join(parts)
