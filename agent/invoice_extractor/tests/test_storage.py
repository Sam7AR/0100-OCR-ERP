"""Tests unitarios del almacenamiento SQLite (sin red)."""

from __future__ import annotations

import sqlite3

from agent.invoice_extractor.mapper import to_clean_json
from agent.invoice_extractor.storage import count_invoices, save_invoice, save_result
from agent.invoice_extractor.tests.test_mapper import _result


def test_save_invoice_creates_row_and_count(tmp_path):
    db = str(tmp_path / "data" / "facturas.sqlite")
    json_data = to_clean_json("factura_001.jpeg", _result())
    save_invoice(db, "factura_001.jpeg", "success", json_data)
    save_invoice(db, "factura_002.jpeg", "success", json_data)
    assert count_invoices(db) == 2


def test_save_invoice_columns(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    json_data = to_clean_json("factura_001.jpeg", _result())
    save_invoice(db, "factura_001.jpeg", "success", json_data)
    with sqlite3.connect(db) as conn:
        row = conn.execute(
            "SELECT archivo_original, status, proveedor, rif, numero_factura, fecha, json_data, created_at "
            "FROM facturas"
        ).fetchone()
    assert row[0] == "factura_001.jpeg"
    assert row[1] == "success"
    assert row[2] == "ELECTROCABLE BOLEITA C A"
    assert row[3] == "J-000704139"
    assert row[4] == "046268"
    assert row[5] == "2026-08-14"
    assert "archivo_original" in row[6]
    assert row[7]


def test_save_result_failed_without_aborting(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    save_result(db, "bad.jpg", "failed", None, error="boom")
    assert count_invoices(db) == 1
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT status, json_data FROM facturas").fetchone()
    assert row[0] == "failed"
    assert "error" in row[1]
