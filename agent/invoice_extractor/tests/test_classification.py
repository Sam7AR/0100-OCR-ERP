"""Tests unitarios de clasificacion de tipo de documento (sin red)."""

from __future__ import annotations

from agent.invoice_extractor.extractor import assemble
from agent.invoice_extractor.schemas import RawInvoice


def _invoice(**overrides) -> RawInvoice:
    base: dict = {
        "tipo_doc": "otro",
        "proveedor": "VALCRO LA YAGUARA",
        "rif": "J-30974689-8",
        "numero_factura": "",
        "numero_documento": "",
        "tipo_numero_documento": "",
        "fecha": "23/06/2026",
        "iva_total": "",
        "total_documento": "",
        "renglones": [],
    }
    base.update(overrides)
    return RawInvoice(**base)


def test_nota_entrega_classified_as_otro():
    raw = _invoice(
        tipo_doc="otro",
        numero_documento="80109443",
        tipo_numero_documento="nota_entrega",
        iva_total="20,40",
        total_documento="147,90",
    )
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "otro"
    assert res.header.numero_factura.value == ""
    assert res.header.numero_documento.value == "80109443"
    assert res.header.tipo_numero_documento.value == "nota_entrega"
    assert res.header.iva_total.normalized_value == 20.4
    assert res.header.total_documento.normalized_value == 147.9


def test_orden_classified_as_otro():
    raw = _invoice(
        tipo_doc="otro",
        numero_documento="00045898",
        tipo_numero_documento="orden",
    )
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "otro"
    assert res.header.numero_factura.value == ""
    assert res.header.numero_documento.value == "00045898"
    assert res.header.tipo_numero_documento.value == "orden"


def test_pedido_classified_as_otro():
    raw = _invoice(
        tipo_doc="otro",
        numero_documento="72851",
        tipo_numero_documento="pedido",
    )
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "otro"
    assert res.header.numero_factura.value == ""
    assert res.header.numero_documento.value == "72851"
    assert res.header.tipo_numero_documento.value == "pedido"


def test_presupuesto_without_number():
    raw = _invoice(tipo_doc="otro", total_documento="17542,00")
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "otro"
    assert res.header.numero_factura.value == ""
    assert res.header.numero_documento.value == ""
    assert res.header.tipo_numero_documento.value == ""
    assert res.header.total_documento.normalized_value == 17542.0


def test_factura_classified_as_factura():
    raw = _invoice(
        tipo_doc="factura",
        numero_factura="046268",
        iva_total="10.794,96",
        total_documento="78.263,46",
    )
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "factura"
    assert res.header.numero_factura.value == "046268"
    assert res.header.numero_documento.value == ""
    assert res.header.iva_total.normalized_value == 10794.96
    assert res.header.total_documento.normalized_value == 78263.46


def test_iva_does_not_make_document_a_factura():
    raw = _invoice(
        tipo_doc="otro",
        numero_documento="80109443",
        tipo_numero_documento="nota_entrega",
        iva_total="20,40",
        total_documento="147,90",
    )
    res = assemble(raw, "test")
    assert res.header.tipo_doc.value == "otro"
