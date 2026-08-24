"""Tests unitarios del procesamiento batch concurrente (sin red)."""

from __future__ import annotations

import asyncio
import os

from agent.invoice_extractor.batch import (
    collect_files,
    collect_images_from_directory,
    process_invoices_batch,
)
from agent.invoice_extractor.schemas import InvoiceExtraction


def _fake_files(n: int) -> list[str]:
    return [f"/tmp/factura_{i}.jpg" for i in range(n)]


def _result(completo: bool) -> InvoiceExtraction:
    return InvoiceExtraction(completo=completo)


def test_concurrency_limit_respected():
    """Nunca debe haber mas de max_concurrency extracciones simultaneas."""
    active = 0
    max_active = 0
    lock = asyncio.Lock()

    async def extract_one(path: str) -> InvoiceExtraction:
        nonlocal active, max_active
        async with lock:
            active += 1
            max_active = max(max_active, active)
        await asyncio.sleep(0.02)
        async with lock:
            active -= 1
        return _result(True)

    report = process_invoices_batch(_fake_files(6), max_concurrency=2, extract_one=extract_one)
    assert report.total == 6
    assert max_active <= 2
    assert report.success == 6


def test_failure_isolation():
    """Un fallo en una factura no detiene el resto del lote."""
    async def extract_one(path: str) -> InvoiceExtraction:
        if "2" in path:
            raise RuntimeError("boom")
        await asyncio.sleep(0.01)
        return _result(True)

    report = process_invoices_batch(_fake_files(5), max_concurrency=3, extract_one=extract_one)
    assert report.total == 5
    assert report.failed == 1
    assert report.success == 4
    failed = [it for it in report.items if it.status == "failed"]
    assert len(failed) == 1
    assert "2" in failed[0].archivo
    assert "boom" in (failed[0].error or "")


def test_status_counts():
    """Conteo de estados success/incomplete/failed por factura."""
    async def extract_one(path: str) -> InvoiceExtraction:
        i = int(path.rsplit("_", 1)[1].split(".")[0])
        if i == 0:
            return _result(True)
        if i == 1:
            return _result(False)
        raise RuntimeError(f"error {i}")

    report = process_invoices_batch(_fake_files(3), max_concurrency=2, extract_one=extract_one)
    assert report.total == 3
    assert report.success == 1
    assert report.incomplete == 1
    assert report.failed == 1


def test_collect_images_from_directory(tmp_path):
    for name in ("a.jpg", "b.PNG", "c.webp", "d.bmp"):
        (tmp_path / name).write_bytes(b"x")
    (tmp_path / "nota.pdf").write_bytes(b"%PDF")
    (tmp_path / "datos.txt").write_bytes(b"x")
    images, ignored = collect_images_from_directory(str(tmp_path))
    assert sorted(os.path.basename(p) for p in images) == ["a.jpg", "b.PNG", "c.webp", "d.bmp"]
    assert ignored == 2


def test_collect_images_from_directory_empty(tmp_path):
    images, ignored = collect_images_from_directory(str(tmp_path))
    assert images == []
    assert ignored == 0


def test_collect_files_only_images(tmp_path):
    (tmp_path / "f1.jpg").write_bytes(b"x")
    (tmp_path / "f2.pdf").write_bytes(b"%PDF")
    files = collect_files([str(tmp_path)])
    assert [os.path.basename(p) for p in files] == ["f1.jpg"]
