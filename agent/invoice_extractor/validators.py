"""Normalizadores y validadores de campos."""

from __future__ import annotations

import re
from datetime import datetime

from agent.invoice_extractor.models import BUYER_NAMES

# Campos obligatorios de renglon
REQUIRED_ROW_FIELDS = ["producto", "cantidad", "precio_unitario"]

# Valores cerrados de tipo de documento
TIPO_DOC_VALUES = {"factura", "otro"}


def parse_number(text: str) -> float | None:
    """Normaliza un numero de una factura venezolana.

    Maneja separadores: coma decimal, punto decimal, y espacio como separador
    de centimos ('339 27' -> 339.27, '16578 00' -> 16578.0) o de miles
    ('1 657 800' -> 1657800.0).
    """
    t = text.strip()
    t = t.replace("\u00a0", " ")
    t = (
        t.replace("$", "")
        .replace("USD", "")
        .replace("usd", "")
        .replace("Bs", "")
        .replace("bs", "")
        .replace("%", "")
    )
    t = t.strip()
    if not t:
        return None

    # Coma y punto juntos: punto = miles, coma = decimales
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".")
        try:
            return float(t)
        except ValueError:
            return None

    # Coma decimal (sola)
    if "," in t:
        parts = t.split(",")
        if len(parts) == 2 and parts[1].isdigit():
            try:
                return float(parts[0].replace(" ", "") + "." + parts[1])
            except ValueError:
                return None

    # Punto decimal (solo un punto, formato estandar)
    if "." in t:
        try:
            return float(t.replace(" ", ""))
        except ValueError:
            return None

    # Espacio como separador: ultima parte de 2 digitos = centimos
    parts = t.split()
    if len(parts) >= 2 and len(parts[-1]) == 2:
        integer = "".join(parts[:-1])
        try:
            return float(integer) + float(parts[-1]) / 100
        except ValueError:
            return None

    # De lo contrario quitar espacios (miles)
    t = t.replace(" ", "")
    try:
        return float(t)
    except ValueError:
        return None


def parse_date(text: str) -> str | None:
    """Normaliza una fecha a formato ISO (YYYY-MM-DD). Devuelve None si no es interpretable."""
    t = text.strip()
    if not t:
        return None
    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%Y-%m-%d",
        "%d/%m/%y",
        "%d-%m-%y",
        "%Y/%m/%d",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(t, fmt).date().isoformat()
        except ValueError:
            continue
    # Formato con hora "14/08/2026 12:01:42"
    m = re.search(r"(\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4})", t)
    if m:
        return parse_date(m.group(1))
    return None


def looks_like_number(text: str) -> bool:
    return parse_number(text) is not None


def is_buyer(name: str) -> bool:
    """True si el nombre corresponde a un comprador conocido (no proveedor)."""
    n = name.strip().upper()
    for buyer in BUYER_NAMES:
        if buyer and buyer in n:
            return True
    return False


def validate_field(campo: str, value: str) -> tuple[bool, str]:
    """Valida un campo. Devuelve (es_valido, feedback).

    Un valor vacio (no encontrado) no es un error de formato, se trata aparte.
    """
    if value == "":
        return True, ""
    if campo in ("cantidad", "precio_unitario", "iva_total", "total_documento"):
        if not looks_like_number(value):
            return False, f"'{value}' no es un numero valido. Revisa el separador (p. ej. '339 27' = 339.27)."
    elif campo == "tipo_doc":
        if value not in TIPO_DOC_VALUES:
            return False, f"'{value}' no es un tipo de documento valido (solo 'factura' u 'otro')."
    elif campo == "fecha":
        if parse_date(value) is None:
            return False, f"'{value}' no parece una fecha valida. Revisa el formato."
    elif campo == "proveedor":
        if is_buyer(value):
            return False, f"'{value}' es un comprador conocido, no el proveedor. Busca el emisor de la factura."
    return True, ""


def _val(item, field: str) -> str:
    """Obtiene el value de un campo desde un dict o un objeto Pydantic."""
    if isinstance(item, dict):
        return str(item.get(field, {}).get("value", "")) if item.get(field) else ""
    return str(getattr(getattr(item, field), "value", ""))


def is_row_incomplete(item) -> bool:
    """True si el renglon le falta algun campo obligatorio (producto, cantidad, precio_unitario)."""
    for field in REQUIRED_ROW_FIELDS:
        if not _val(item, field):
            return True
    return False
