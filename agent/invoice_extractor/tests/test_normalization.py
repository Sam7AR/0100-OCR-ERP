"""Tests unitarios de la normalizacion numerica de renglones (sin red)."""

from __future__ import annotations

from agent.invoice_extractor.extractor import assemble
from agent.invoice_extractor.schemas import RawInvoice, RawLineItem


def _raw(precio: str, cantidad: str = "2.00") -> RawInvoice:
    return RawInvoice(
        proveedor="ELECTROCABLE BOLEITA C A",
        rif="J-000704139",
        numero_factura="046268",
        fecha="14/08/2026",
        renglones=[RawLineItem(producto="PRODUCTO", cantidad=cantidad, precio_unitario=precio)],
    )


def test_normalized_value_formats():
    """Precio unitario normalizado a float para distintos formatos."""
    for raw_text, expected in [("339 27", 339.27), ("10.680,00", 10680.0), ("3.91", 3.91)]:
        result = assemble(_raw(raw_text), "modelo")
        assert result.renglones[0].precio_unitario.normalized_value == expected


def test_cantidad_normalized():
    """La cantidad se normaliza a float."""
    result = assemble(_raw("3.91", cantidad="2.00"), "modelo")
    assert result.renglones[0].cantidad.normalized_value == 2.0


def test_normalized_value_none_when_not_number():
    """Un valor no normalizable deja normalized_value en None."""
    result = assemble(_raw("no es numero"), "modelo")
    fr = result.renglones[0].precio_unitario
    assert fr.normalized_value is None
    assert not fr.valid
    assert fr.error


def test_value_preserves_original_text():
    """value conserva el texto literal tras la normalizacion."""
    result = assemble(_raw("339 27"), "modelo")
    assert result.renglones[0].precio_unitario.value == "339 27"
