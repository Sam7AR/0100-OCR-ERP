"""Mapper desde el resultado OCR hacia el JSON limpio de negocio."""

from __future__ import annotations

from agent.invoice_extractor.schemas import InvoiceExtraction


def to_clean_json(archivo: str, result: InvoiceExtraction | None, error: str | None = None) -> dict:
    """Convierte un resultado OCR a JSON limpio para negocio.

    Para resultados exitosos o incompletos construye `factura` y `renglones`.
    Para un resultado fallido devuelve un JSON minimo sin renglones.
    """
    if result is None:
        return _failed_json(archivo, error)

    renglones = []
    for i, item in enumerate(result.renglones, 1):
        renglones.append(
            {
                "linea": i,
                "producto": item.producto.value,
                "cantidad": item.cantidad.normalized_value,
                "precio_unitario": item.precio_unitario.normalized_value,
                "detalle_proyecto": {},
            }
        )

    return {
        "archivo_original": archivo,
        "factura": {
            "proveedor": result.header.proveedor.value,
            "rif": result.header.rif.value,
            "numero_factura": result.header.numero_factura.value,
            "fecha": result.header.fecha.value,
        },
        "proyectos": {},
        "renglones": renglones,
    }


def _failed_json(archivo: str, error: str | None) -> dict:
    return {
        "archivo_original": archivo,
        "factura": {
            "proveedor": "",
            "rif": "",
            "numero_factura": "",
            "fecha": "",
        },
        "proyectos": {},
        "renglones": [],
        "error": error or "",
    }
