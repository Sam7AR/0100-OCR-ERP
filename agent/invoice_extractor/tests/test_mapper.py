"""Tests unitarios del mapper JSON limpio (sin red)."""

from __future__ import annotations

from agent.invoice_extractor.mapper import to_clean_json
from agent.invoice_extractor.schemas import FieldResult, InvoiceExtraction, InvoiceHeader, LineItem


def _result() -> InvoiceExtraction:
    return InvoiceExtraction(
        header=InvoiceHeader(
            tipo_doc=FieldResult(value="factura", valid=True),
            proveedor=FieldResult(value="ELECTROCABLE BOLEITA C A", valid=True),
            rif=FieldResult(value="J-000704139", valid=True),
            numero_factura=FieldResult(value="046268", valid=True),
            fecha=FieldResult(value="2026-08-14", valid=True),
            iva_total=FieldResult(value="10.794,96", normalized_value=10794.96, valid=True),
            total_documento=FieldResult(value="78.263,46", normalized_value=78263.46, valid=True),
        ),
        renglones=[
            LineItem(
                producto=FieldResult(value="CONECTOR EMT"),
                cantidad=FieldResult(value="150", normalized_value=150.0, valid=True),
                precio_unitario=FieldResult(value="339 27", normalized_value=339.27, valid=True),
            ),
            LineItem(
                producto=FieldResult(value="ANILLO EMT"),
                cantidad=FieldResult(value="2.00", normalized_value=2.0, valid=True),
                precio_unitario=FieldResult(value="3.91", normalized_value=3.91, valid=True),
            ),
        ],
        completo=True,
    )


def test_clean_json_structure():
    d = to_clean_json("factura_001.jpeg", _result())
    assert set(d) == {"archivo_original", "factura", "proyectos", "renglones"}
    assert d["archivo_original"] == "factura_001.jpeg"
    assert d["proyectos"] == {}


def test_clean_json_factura_header():
    d = to_clean_json("factura_001.jpeg", _result())
    assert d["factura"] == {
        "tipo_doc": "factura",
        "proveedor": "ELECTROCABLE BOLEITA C A",
        "rif": "J-000704139",
        "numero_factura": "046268",
        "numero_documento": "",
        "tipo_numero_documento": "",
        "fecha": "2026-08-14",
        "iva_total": 10794.96,
        "total_documento": 78263.46,
    }


def test_clean_json_linea_and_detalle_proyecto():
    d = to_clean_json("factura_001.jpeg", _result())
    assert [r["linea"] for r in d["renglones"]] == [1, 2]
    assert all(r["detalle_proyecto"] == {} for r in d["renglones"])


def test_clean_json_numeric_fields():
    d = to_clean_json("factura_001.jpeg", _result())
    assert d["renglones"][0]["cantidad"] == 150.0
    assert d["renglones"][0]["precio_unitario"] == 339.27
    assert d["renglones"][1]["cantidad"] == 2.0
    assert d["renglones"][1]["precio_unitario"] == 3.91


def test_clean_json_null_when_not_normalized():
    item = LineItem(
        producto=FieldResult(value="X"),
        cantidad=FieldResult(value="150"),
        precio_unitario=FieldResult(value="no es numero"),
    )
    res = InvoiceExtraction(header=InvoiceHeader(), renglones=[item])
    d = to_clean_json("f.jpg", res)
    assert d["renglones"][0]["precio_unitario"] is None


def test_failed_json_minimal():
    d = to_clean_json("f.jpg", None, error="boom")
    assert d["archivo_original"] == "f.jpg"
    assert d["proyectos"] == {}
    assert d["renglones"] == []
    assert d["error"] == "boom"
