"""Tests de extraccion real contra golden outputs (requieren API Gemini).

Marcados como 'integration': no corren con `pytest` normal, solo con
`pytest -m integration`.
"""

from __future__ import annotations

import json
import os
import re

import pytest

from agent.invoice_extractor.document import load_document
from agent.invoice_extractor.extractor import extract_invoice
from agent.invoice_extractor.validators import parse_number

pytestmark = pytest.mark.integration

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
EJEMPLOS = os.path.join(BASE, "ejemplos_facturas")
GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")

CASES = [
    ("WhatsApp Image 2026-08-14 at 1.28.26 PM.jpeg", "factura_1_28_26.json"),
    ("WhatsApp Image 2026-08-14 at 1.29.20 PM.jpeg", "factura_1_29_20.json"),
    ("WhatsApp Image 2026-08-14 at 1.29.34 PM.jpeg", "factura_1_29_34.json"),
]


def _golden(path: str) -> dict:
    with open(os.path.join(GOLDEN, path)) as f:
        return json.load(f)


def _has_api() -> bool:
    return bool(os.getenv("GEMINI_API_KEY"))


def _assert_provider_not_buyer(provider: str) -> None:
    buyers = ("CERO CIEN", "FREDDY TIRADO", "FREDDY ACUÑA")
    assert not any(b in provider.upper() for b in buyers), f"Proveedor erroneo (comprador): {provider}"


def _assert_rif_close(got: str, expected: str) -> None:
    """Compara RIF tolerando los digitos intermedios, que suelen ser dificiles de leer."""
    got_n = got.replace(" ", "")
    exp_n = expected.replace(" ", "")
    assert got_n, "RIF vacio"
    assert got_n[0] == exp_n[0], f"RIF: letra inicial distinta: {got_n} vs {exp_n}"
    assert got_n[:8] == exp_n[:8], f"RIF: esperado {exp_n}, obtenido {got_n}"
    assert got_n[-1] == exp_n[-1], f"RIF: digito de control distinto: {got_n} vs {exp_n}"


def _digits(text: str) -> str:
    return re.sub(r"\D", "", text)


def _product_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"[A-Z0-9/]+", text.upper()) if len(t) >= 3}


def _assert_invoice_number_close(got: str, expected: str) -> None:
    got_d = _digits(got)
    exp_d = _digits(expected)
    assert got_d, f"Numero factura vacio: {got}"
    assert got_d == exp_d, f"Numero factura: esperado {expected}, obtenido {got}"


def _assert_product_close(got: str, expected: str) -> None:
    got_tokens = _product_tokens(got)
    exp_tokens = _product_tokens(expected)
    assert got_tokens, f"Producto vacio: {got}"
    overlap = len(got_tokens & exp_tokens) / max(1, len(exp_tokens))
    assert overlap >= 0.7, f"Producto: esperado {expected}, obtenido {got}"


@pytest.mark.skipif(not _has_api(), reason="GEMINI_API_KEY no configurada")
@pytest.mark.parametrize("img,golden", CASES)
def test_extraction_matches_golden(img: str, golden: str) -> None:
    img_path = os.path.join(EJEMPLOS, img)
    if not os.path.exists(img_path):
        pytest.skip(f"No existe ejemplo: {img_path}")
    b64, mime, text = load_document(img_path)
    result = extract_invoice(b64, mime, invoice_text=text)
    expected = _golden(golden)

    # Cabecera: comparar normalizado
    assert result.header.tipo_doc.value == expected["tipo_doc"], (
        f"tipo_doc: esperado {expected['tipo_doc']}, obtenido {result.header.tipo_doc.value}"
    )
    _assert_provider_not_buyer(result.header.proveedor.value)
    assert expected["proveedor"].upper() in result.header.proveedor.value.upper(), (
        f"Proveedor: esperado {expected['proveedor']}, obtenido {result.header.proveedor.value}"
    )
    rif = result.header.rif.value.replace(" ", "")
    _assert_rif_close(rif, expected["rif"])
    assert result.header.fecha.value == expected["fecha"], (
        f"Fecha: esperado {expected['fecha']}, obtenido {result.header.fecha.value}"
    )
    _assert_invoice_number_close(result.header.numero_factura.value, expected["numero_factura"])

    # Renglones: producto, cantidad y precio unitario
    assert len(result.renglones) == len(expected["renglones"]), (
        f"Renglones: esperado {len(expected['renglones'])}, obtenido {len(result.renglones)}"
    )
    for i, (got, exp) in enumerate(zip(result.renglones, expected["renglones"], strict=True)):
        cant = parse_number(got.cantidad.value)
        prec = parse_number(got.precio_unitario.value)
        _assert_product_close(got.producto.value, exp["producto"])
        assert cant is not None and abs(cant - exp["cantidad"]) < 1e-6, (
            f"renglon {i} cantidad: esperado {exp['cantidad']}, obtenido {got.cantidad.value}"
        )
        assert prec is not None and abs(prec - exp["precio_unitario"]) < 1e-6, (
            f"renglon {i} precio: esperado {exp['precio_unitario']}, obtenido {got.precio_unitario.value}"
        )
