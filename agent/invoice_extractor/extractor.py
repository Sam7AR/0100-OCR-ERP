"""Extractor de facturas en una sola llamada a Gemini."""

from __future__ import annotations

import time

from langchain_core.messages import HumanMessage

from agent.invoice_extractor.models import MODEL_FLASH, flash_llm
from agent.invoice_extractor.prompts import macro_prompt
from agent.invoice_extractor.schemas import (
    Diagnostics,
    FieldResult,
    InvoiceExtraction,
    InvoiceHeader,
    LineItem,
    RawInvoice,
)
from agent.invoice_extractor.validators import (
    is_buyer,
    is_row_incomplete,
    parse_date,
    parse_number,
    validate_field,
)


def _message(image_base64: str, mime_type: str, invoice_text: str, prompt: str) -> HumanMessage:
    if image_base64:
        return HumanMessage(
            content=[
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime_type};base64,{image_base64}"},
                },
                {"type": "text", "text": prompt},
            ]
        )
    return HumanMessage(content=f"{invoice_text}\n\n---\n{prompt}")


def _field(value: str) -> FieldResult:
    return FieldResult(value=value.strip(), found=bool(value.strip()))


def _validate_header_field(campo: str, fr: FieldResult, errores: list[str], faltantes: list[str]) -> FieldResult:
    if fr.value == "":
        faltantes.append(campo)
        return fr
    if campo == "proveedor" and is_buyer(fr.value):
        errores.append(f"proveedor: '{fr.value}' es un comprador conocido, no el proveedor")
        fr = fr.model_copy(update={"error": "parece ser comprador"})
        return fr
    ok, msg = validate_field(campo, fr.value)
    if ok:
        return fr.model_copy(update={"valid": True})
    errores.append(f"{campo}: {msg}")
    return fr.model_copy(update={"error": msg})


def assemble(raw: RawInvoice, modelo: str) -> InvoiceExtraction:
    """Convierte la salida cruda del modelo en el resultado validado."""
    errores: list[str] = []
    faltantes: list[str] = []

    # Cabecera
    header = InvoiceHeader()

    # Clasificacion conservadora: factura solo si hay evidencia explicita de factura.
    tipo_raw = raw.tipo_doc.strip().lower()
    if "factura" in tipo_raw:
        tipo_doc = "factura"
    else:
        tipo_doc = "otro"
    header.tipo_doc = FieldResult(value=tipo_doc, found=True, valid=True)

    header.proveedor = _validate_header_field("proveedor", _field(raw.proveedor), errores, faltantes)
    header.rif = _validate_header_field("rif", _field(raw.rif), errores, faltantes)

    if tipo_doc == "factura":
        header.numero_factura = _validate_header_field("numero_factura", _field(raw.numero_factura), errores, faltantes)
        header.numero_documento = FieldResult()
        header.tipo_numero_documento = FieldResult()
    else:
        header.numero_factura = FieldResult()
        num_doc = _field(raw.numero_documento)
        if num_doc.value:
            num_doc = num_doc.model_copy(update={"valid": True})
        header.numero_documento = num_doc
        tipo_num = _field(raw.tipo_numero_documento)
        if tipo_num.value:
            tipo_num = tipo_num.model_copy(update={"valid": True})
        header.tipo_numero_documento = tipo_num

    fecha_fr = _field(raw.fecha)
    if fecha_fr.value == "":
        faltantes.append("fecha")
    else:
        iso = parse_date(fecha_fr.value)
        if iso:
            fecha_fr = fecha_fr.model_copy(update={"value": iso, "valid": True})
        else:
            errores.append(f"fecha: '{fecha_fr.value}' no es una fecha valida")
            fecha_fr = fecha_fr.model_copy(update={"error": "fecha no valida"})
    header.fecha = fecha_fr

    for campo in ("iva_total", "total_documento"):
        fr = _field(getattr(raw, campo))
        if fr.value:
            num = parse_number(fr.value)
            fr = fr.model_copy(update={"normalized_value": num})
            ok, msg = validate_field(campo, fr.value)
            if ok and num is not None:
                fr = fr.model_copy(update={"valid": True})
            else:
                errores.append(f"{campo}: {msg or 'no es un numero valido'}")
                fr = fr.model_copy(update={"error": msg or "no es un numero valido"})
        setattr(header, campo, fr)

    # Renglones
    renglones: list[LineItem] = []
    for i, raw_item in enumerate(raw.renglones, 1):
        item = LineItem(
            producto=_field(raw_item.producto),
            cantidad=_field(raw_item.cantidad),
            precio_unitario=_field(raw_item.precio_unitario),
        )
        for campo in ("producto", "cantidad", "precio_unitario"):
            fr = getattr(item, campo)
            if campo in ("cantidad", "precio_unitario") and fr.value:
                num = parse_number(fr.value)
                fr = fr.model_copy(update={"normalized_value": num})
                setattr(item, campo, fr)
            ok, msg = validate_field(campo, fr.value)
            if fr.value == "":
                continue
            if ok:
                setattr(item, campo, fr.model_copy(update={"valid": True}))
            else:
                errores.append(f"renglon {i} {campo}: {msg}")
                setattr(item, campo, fr.model_copy(update={"error": msg}))
        if is_row_incomplete(item):
            faltantes.append(f"renglon {i} (campos obligatorios)")
        renglones.append(item)

    if not renglones:
        faltantes.append("renglones (ninguno detectado)")

    completo = not faltantes and not errores

    diagnostico = Diagnostics(
        campos_faltantes=faltantes,
        errores=errores,
        modelos_usados=[modelo],
        modo="single",
    )
    return InvoiceExtraction(
        header=header,
        renglones=renglones,
        completo=completo,
        diagnostico=diagnostico,
    )


def extract_invoice(
    image_base64: str,
    mime_type: str = "image/jpeg",
    invoice_text: str = "",
) -> InvoiceExtraction:
    """Ejecuta una unica llamada a Gemini y devuelve la factura extraida y validada."""
    start = time.monotonic()
    llm = flash_llm()
    structured = llm.with_structured_output(RawInvoice, method="json_schema")
    msg = _message(image_base64, mime_type, invoice_text, macro_prompt())
    raw: RawInvoice = structured.invoke([msg])
    result = assemble(raw, MODEL_FLASH)
    result.diagnostico.tiempo_total_ms = int((time.monotonic() - start) * 1000)
    return result


async def extract_invoice_async(
    image_base64: str,
    mime_type: str = "image/jpeg",
    invoice_text: str = "",
) -> InvoiceExtraction:
    """Variante asincrona de `extract_invoice` con la misma logica."""
    start = time.monotonic()
    llm = flash_llm()
    structured = llm.with_structured_output(RawInvoice, method="json_schema")
    msg = _message(image_base64, mime_type, invoice_text, macro_prompt())
    raw: RawInvoice = await structured.ainvoke([msg])
    result = assemble(raw, MODEL_FLASH)
    result.diagnostico.tiempo_total_ms = int((time.monotonic() - start) * 1000)
    return result
