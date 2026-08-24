"""Procesamiento batch concurrente de facturas en el servidor."""

from __future__ import annotations

import asyncio
import os
import time
from collections.abc import Awaitable, Callable

from pydantic import BaseModel, Field

from agent.invoice_extractor.document import load_document
from agent.invoice_extractor.extractor import extract_invoice_async
from agent.invoice_extractor.models import MAX_EXTRACTION_CONCURRENCY
from agent.invoice_extractor.schemas import InvoiceExtraction

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def collect_files(paths: list[str]) -> list[str]:
    """Recolecta imagenes de facturas a partir de archivos o carpetas.

    Solo se consideran imagenes con extension soportada; PDFs y otros
    archivos no imagen se ignoran.
    """
    files: list[str] = []
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                full = os.path.join(p, name)
                if os.path.isfile(full) and _is_image(name):
                    files.append(full)
        elif _is_image(p):
            files.append(p)
    return files


def collect_images_from_directory(directory: str) -> tuple[list[str], int]:
    """Recolecta las imagenes directas de un directorio y cuenta los ignorados.

    Devuelve (imagenes, cantidad_de_archivos_no_imagen_ignorados).
    """
    images: list[str] = []
    ignored = 0
    for name in sorted(os.listdir(directory)):
        full = os.path.join(directory, name)
        if not os.path.isfile(full):
            continue
        if _is_image(name):
            images.append(full)
        else:
            ignored += 1
    return images, ignored


def _is_image(name: str) -> bool:
    return os.path.splitext(name)[1].lower() in IMAGE_EXTS


class BatchResult(BaseModel):
    """Resultado de una factura dentro de un lote."""

    archivo: str = Field(description="Nombre del archivo de factura")
    status: str = Field(description="Estado: success, incomplete o failed")
    resultado: InvoiceExtraction | None = Field(default=None, description="Extraccion si hubo")
    error: str | None = Field(default=None, description="Error si fallo")


class BatchReport(BaseModel):
    """Reporte de un lote completo de facturas."""

    total: int = Field(default=0)
    success: int = Field(default=0)
    incomplete: int = Field(default=0)
    failed: int = Field(default=0)
    tiempo_total_ms: int = Field(default=0)
    items: list[BatchResult] = Field(default_factory=list)


ExtractOne = Callable[[str], Awaitable[InvoiceExtraction]]


async def _default_extract_one(path: str) -> InvoiceExtraction:
    image_b64, mime, text = load_document(path)
    return await extract_invoice_async(image_b64, mime, invoice_text=text)


async def _process_batch(
    paths: list[str],
    max_concurrency: int,
    extract_one: ExtractOne,
) -> BatchReport:
    sem = asyncio.Semaphore(max_concurrency)
    start = time.monotonic()

    async def run(path: str, idx: int) -> tuple[int, BatchResult]:
        async with sem:
            try:
                result = await extract_one(path)
                result.diagnostico.modo = "batch"
                status = "success" if result.completo else "incomplete"
                return idx, BatchResult(archivo=os.path.basename(path), status=status, resultado=result)
            except Exception as exc:  # noqa: BLE001
                return idx, BatchResult(archivo=os.path.basename(path), status="failed", error=str(exc))

    results = await asyncio.gather(*(run(p, i) for i, p in enumerate(paths)))
    items = [item for _, item in sorted(results, key=lambda pair: pair[0])]

    report = BatchReport(
        total=len(items),
        success=sum(1 for it in items if it.status == "success"),
        incomplete=sum(1 for it in items if it.status == "incomplete"),
        failed=sum(1 for it in items if it.status == "failed"),
        tiempo_total_ms=int((time.monotonic() - start) * 1000),
        items=items,
    )
    return report


def process_invoices_batch(
    paths: list[str],
    max_concurrency: int | None = None,
    extract_one: ExtractOne | None = None,
) -> BatchReport:
    """Procesa varias facturas en paralelo con un limite de concurrencia.

    `max_concurrency` limita las extracciones simultaneas (default
    `MAX_EXTRACTION_CONCURRENCY`). Un fallo en una factura no aborta el lote.
    """
    concurrency = max_concurrency if max_concurrency is not None else MAX_EXTRACTION_CONCURRENCY
    concurrency = max(1, concurrency)
    extractor = extract_one or _default_extract_one
    files = collect_files(paths)
    return asyncio.run(_process_batch(files, concurrency, extractor))
