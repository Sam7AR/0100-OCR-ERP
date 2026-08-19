"""Esquemas Pydantic del agente de extraccion de facturas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class FieldResult(BaseModel):
    """Resultado de un campo individual de la factura."""

    value: str = Field(default="", description="Valor literal tal como aparece en la factura")
    normalized_value: float | None = Field(
        default=None, description="Valor numerico normalizado si el campo es numerico"
    )
    found: bool = Field(default=False, description="Si el campo fue encontrado en la factura")
    valid: bool = Field(default=False, description="Si el campo supero la validacion")
    evidence: str = Field(default="", description="Evidencia textual usada para extraer el campo")
    error: str = Field(default="", description="Error de validacion si lo hay")


class LineItem(BaseModel):
    """Un renglon de la factura."""

    producto: FieldResult = Field(default_factory=FieldResult)
    cantidad: FieldResult = Field(default_factory=FieldResult)
    precio_unitario: FieldResult = Field(default_factory=FieldResult)


class InvoiceHeader(BaseModel):
    """Campos de cabecera de la factura."""

    proveedor: FieldResult = Field(default_factory=FieldResult)
    rif: FieldResult = Field(default_factory=FieldResult)
    numero_factura: FieldResult = Field(default_factory=FieldResult)
    fecha: FieldResult = Field(default_factory=FieldResult)


class Diagnostics(BaseModel):
    """Diagnostico general de la extraccion."""

    campos_faltantes: list[str] = Field(default_factory=list)
    errores: list[str] = Field(default_factory=list)
    modelos_usados: list[str] = Field(default_factory=list)
    tiempo_total_ms: int = Field(default=0)
    modo: str = Field(default="single")


class InvoiceExtraction(BaseModel):
    """Resultado completo de la extraccion de una factura."""

    header: InvoiceHeader = Field(default_factory=InvoiceHeader)
    renglones: list[LineItem] = Field(default_factory=list)
    completo: bool = Field(default=False)
    diagnostico: Diagnostics = Field(default_factory=Diagnostics)


# ---------------------------------------------------------------------------
# Esquemas de salida cruda del modelo (una sola llamada)
# ---------------------------------------------------------------------------


class RawLineItem(BaseModel):
    """Salida cruda del modelo para un renglon (valores literales)."""

    producto: str = Field(default="", description="Nombre o descripcion del producto")
    cantidad: str = Field(default="", description="Cantidad tal como aparece")
    precio_unitario: str = Field(default="", description="Precio unitario tal como aparece")


class RawInvoice(BaseModel):
    """Salida cruda del modelo con toda la factura."""

    proveedor: str = Field(default="", description="Nombre del proveedor (emisor)")
    rif: str = Field(default="", description="RIF del proveedor")
    numero_factura: str = Field(default="", description="Numero de factura")
    fecha: str = Field(default="", description="Fecha de emision tal como aparece")
    renglones: list[RawLineItem] = Field(default_factory=list)
