"""Almacenamiento SQLite de resultados OCR."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import UTC, datetime

from agent.invoice_extractor.schemas import InvoiceExtraction

_SCHEMA = """
CREATE TABLE IF NOT EXISTS facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_original TEXT NOT NULL,
    status TEXT NOT NULL,
    proveedor TEXT,
    rif TEXT,
    numero_factura TEXT,
    fecha TEXT,
    json_data TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def init_db(db_path: str) -> None:
    """Crea el directorio padre si hace falta y la tabla `facturas` si no existe."""
    parent = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(_SCHEMA)
        conn.commit()


def save_invoice(db_path: str, archivo: str, status: str, json_data: dict) -> int:
    """Guarda una factura como una fila en SQLite y devuelve su id."""
    init_db(db_path)

    factura = json_data.get("factura", {})
    proveedor = factura.get("proveedor") or ""
    rif = factura.get("rif") or ""
    numero = factura.get("numero_factura") or ""
    fecha = factura.get("fecha") or ""

    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO facturas
                (archivo_original, status, proveedor, rif, numero_factura, fecha, json_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                archivo,
                status,
                proveedor,
                rif,
                numero,
                fecha,
                json.dumps(json_data, ensure_ascii=False),
                _now(),
            ),
        )
        conn.commit()
        return int(cur.lastrowid or 0)


def save_result(
    db_path: str,
    archivo: str,
    status: str,
    result: InvoiceExtraction | None,
    error: str | None = None,
) -> int:
    """Guarda el resultado OCR de un archivo, construyendo el JSON limpio."""
    from agent.invoice_extractor.mapper import to_clean_json

    json_data = to_clean_json(archivo, result, error=error)
    return save_invoice(db_path, archivo, status, json_data)


def count_invoices(db_path: str) -> int:
    """Cuenta las filas de facturas guardadas en la base."""
    with sqlite3.connect(db_path) as conn:
        return int(conn.execute("SELECT COUNT(*) FROM facturas").fetchone()[0])
