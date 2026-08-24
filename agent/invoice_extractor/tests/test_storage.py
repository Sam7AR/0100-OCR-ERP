"""Tests unitarios del almacenamiento SQLite (sin red)."""

from __future__ import annotations

import sqlite3

from agent.invoice_extractor.mapper import to_clean_json
from agent.invoice_extractor.storage import (
    count_invoices,
    get_columns,
    reset_db,
    save_invoice,
    save_result,
    verify_schema,
)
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
            "SELECT archivo_original, status, tipo_doc, proveedor, rif, numero_factura, numero_documento, "
            "tipo_numero_documento, fecha, iva_total, total_documento, json_data, created_at "
            "FROM facturas"
        ).fetchone()
    assert row[0] == "factura_001.jpeg"
    assert row[1] == "success"
    assert row[2] == "factura"
    assert row[3] == "ELECTROCABLE BOLEITA C A"
    assert row[4] == "J-000704139"
    assert row[5] == "046268"
    assert row[6] == ""
    assert row[7] == ""
    assert row[8] == "2026-08-14"
    assert row[9] == 10794.96
    assert row[10] == 78263.46
    assert "archivo_original" in row[11]
    assert row[12]


def test_reset_db_removes_data_and_recreates_schema(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    json_data = to_clean_json("factura_001.jpeg", _result())
    save_invoice(db, "factura_001.jpeg", "success", json_data)
    assert count_invoices(db) == 1
    reset_db(db)
    assert count_invoices(db) == 0
    assert verify_schema(db)


def test_verify_schema_after_init(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    reset_db(db)
    assert verify_schema(db)


def test_get_columns_include_new_fields(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    reset_db(db)
    cols = get_columns(db)
    for expected in (
        "tipo_doc",
        "numero_documento",
        "tipo_numero_documento",
        "iva_total",
        "total_documento",
        "json_data",
    ):
        assert expected in cols


def test_save_result_failed_without_aborting(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    save_result(db, "bad.jpg", "failed", None, error="boom")
    assert count_invoices(db) == 1
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT status, json_data FROM facturas").fetchone()
    assert row[0] == "failed"
    assert "error" in row[1]


def test_save_invoice_enriched_json(tmp_path):
    db = str(tmp_path / "facturas.sqlite")
    json_data = to_clean_json("factura_001.jpeg", _result())
    save_invoice(db, "factura_001.jpeg", "success", json_data)
    with sqlite3.connect(db) as conn:
        row = conn.execute("SELECT json_data FROM facturas").fetchone()
    stored = __import__("json").loads(row[0])
    factura = stored["factura"]
    assert factura["tipo_doc"] == "factura"
    assert factura["numero_documento"] == ""
    assert factura["tipo_numero_documento"] == ""
    assert factura["iva_total"] == 10794.96
    assert factura["total_documento"] == 78263.46
