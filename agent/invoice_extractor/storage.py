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
    tipo_doc TEXT,
    proveedor TEXT,
    rif TEXT,
    numero_factura TEXT,
    numero_documento TEXT,
    tipo_numero_documento TEXT,
    fecha TEXT,
    iva_total REAL,
    total_documento REAL,
    json_data TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

# Columnas que la tabla `facturas` debe tener con el esquema vigente.
REQUIRED_COLUMNS = [
    "archivo_original",
    "status",
    "tipo_doc",
    "proveedor",
    "rif",
    "numero_factura",
    "numero_documento",
    "tipo_numero_documento",
    "fecha",
    "iva_total",
    "total_documento",
    "json_data",
    "created_at",
]


def _now() -> str:
    return datetime.now(UTC).isoformat()


def init_db(db_path: str) -> None:
    """Crea el directorio padre si hace falta y la tabla `facturas` si no existe."""
    parent = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(parent, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(_SCHEMA)
        conn.commit()


def reset_db(db_path: str) -> None:
    """Recrea la base SQLite desde cero con el esquema vigente.

    Es una operacion destructiva: elimina la base existente (datos incluidos)
    y la vuelve a crear. No debe ejecutarse de forma automatica.
    """
    if os.path.exists(db_path):
        os.remove(db_path)
    init_db(db_path)


def get_columns(db_path: str) -> list[str]:
    """Devuelve las columnas de la tabla `facturas` mediante PRAGMA table_info."""
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
        return [r[1] for r in conn.execute("PRAGMA table_info(facturas)")]


def verify_schema(db_path: str) -> bool:
    """True si la tabla `facturas` tiene todas las columnas del esquema vigente."""
    return set(REQUIRED_COLUMNS).issubset(set(get_columns(db_path)))


def save_invoice(db_path: str, archivo: str, status: str, json_data: dict) -> int:
    """Guarda una factura como una fila en SQLite y devuelve su id."""
    init_db(db_path)

    factura = json_data.get("factura", {})
    tipo_doc = factura.get("tipo_doc") or ""
    proveedor = factura.get("proveedor") or ""
    rif = factura.get("rif") or ""
    numero = factura.get("numero_factura") or ""
    numero_doc = factura.get("numero_documento") or ""
    tipo_numero_doc = factura.get("tipo_numero_documento") or ""
    fecha = factura.get("fecha") or ""
    iva_total = factura.get("iva_total")
    total_documento = factura.get("total_documento")

    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO facturas
                (archivo_original, status, tipo_doc, proveedor, rif, numero_factura, numero_documento,
                 tipo_numero_documento, fecha, iva_total, total_documento, json_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                archivo,
                status,
                tipo_doc,
                proveedor,
                rif,
                numero,
                numero_doc,
                tipo_numero_doc,
                fecha,
                iva_total,
                total_documento,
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
