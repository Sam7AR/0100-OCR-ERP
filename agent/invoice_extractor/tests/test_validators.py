"""Tests unitarios de normalizadores y validadores (sin red)."""

from __future__ import annotations

from agent.invoice_extractor.validators import (
    is_buyer,
    is_row_incomplete,
    parse_date,
    parse_number,
    validate_field,
)


def test_parse_number_space_decimal():
    assert parse_number("339 27") == 339.27
    assert parse_number("16578 00") == 16578.0


def test_parse_number_space_thousands():
    assert parse_number("1 657 800") == 1657800.0


def test_parse_number_comma_decimal():
    assert parse_number("50890,50") == 50890.5
    assert parse_number("3,91") == 3.91


def test_parse_number_comma_and_dot():
    assert parse_number("10.680,00") == 10680.0
    assert parse_number("1.234,56") == 1234.56


def test_parse_number_plain():
    assert parse_number("150") == 150.0
    assert parse_number("0.39") == 0.39


def test_parse_number_currency_stripped():
    assert parse_number("Bs. 10.680,00") == 10680.0


def test_parse_number_empty_none():
    assert parse_number("") is None
    assert parse_number("abc") is None


def test_parse_date_formats():
    assert parse_date("14/08/2026") == "2026-08-14"
    assert parse_date("2026-08-14") == "2026-08-14"
    assert parse_date("14/08/2026 12:01:42") == "2026-08-14"


def test_parse_date_invalid():
    assert parse_date("not a date") is None
    assert parse_date("") is None


def test_is_buyer():
    assert is_buyer("CERO CIEN INGENIERIA") is True
    assert is_buyer("FREDDY TIRADO") is True
    assert is_buyer("ELECTROCABLE BOLEITA C A") is False


def test_validate_field_number():
    ok, _ = validate_field("cantidad", "339 27")
    assert ok
    ok2, _ = validate_field("precio_unitario", "no es numero")
    assert not ok2


def test_validate_field_buyer_as_provider():
    ok, fb = validate_field("proveedor", "CERO CIEN INGENIERIA")
    assert not ok
    assert "comprador" in fb


def test_validate_tipo_doc_closed_values():
    assert validate_field("tipo_doc", "factura") == (True, "")
    assert validate_field("tipo_doc", "otro") == (True, "")
    ok, msg = validate_field("tipo_doc", "presupuesto")
    assert not ok
    assert "factura" in msg and "otro" in msg


def test_validate_iva_total_and_total():
    assert validate_field("iva_total", "20,40") == (True, "")
    assert validate_field("total_documento", "147,90") == (True, "")
    ok, _ = validate_field("iva_total", "no es numero")
    assert not ok


def test_is_row_incomplete():
    complete = {
        "producto": {"value": "X"},
        "cantidad": {"value": "1"},
        "precio_unitario": {"value": "2"},
    }
    assert not is_row_incomplete(complete)
    missing_precio = dict(complete, precio_unitario={"value": ""})
    assert is_row_incomplete(missing_precio)
