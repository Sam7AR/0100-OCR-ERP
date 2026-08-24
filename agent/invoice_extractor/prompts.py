"""Macro prompt del agente de extraccion de facturas."""

from __future__ import annotations

from agent.invoice_extractor.models import BUYER_NAMES, BUYER_RIF


def macro_prompt() -> str:
    excl = ", ".join(BUYER_NAMES) if BUYER_NAMES else "N/A"
    rif_excl = f"El RIF del comprador es: {BUYER_RIF}. No lo reportes como proveedor." if BUYER_RIF else ""
    return f"""
Eres un sistema de extraccion de datos de documentos comerciales venezolanos (facturas, notas de
entrega, ordenes, pedidos, presupuestos, recibos). Extrae TODA la informacion en una sola pasada,
de forma fiel y literal.

CAMPOS DE CABECERA:
- tipo_doc: clasifica el documento como 'factura' u 'otro'.
  * 'factura' SOLO si el documento se identifica explicitamente como FACTURA y tiene un numero de factura.
  * En cualquier otro caso (nota de entrega, orden, pedido, presupuesto, recibo, etc.) usa 'otro'.
- proveedor: nombre completo del PROVEEDOR (la empresa o persona que EMITE/vende en el documento).
- rif: RIF del proveedor (formato como J-12345678-9 o J123456789).
- numero_factura: SOLO si tipo_doc es 'factura'. Si tipo_doc es 'otro', este campo queda vacio.
  No uses numero de control, nota de entrega, documento, caja, tienda, pedido ni codigo interno si hay un numero
  identificado explicitamente como factura. Si aparece un numero grande como 'N80111' y tambien una nota de
  entrega como '80111527', usa 'N80111' como numero_factura.
- numero_documento: SOLO cuando tipo_doc es 'otro' y hay un numero visible de la nota de entrega, orden,
  pedido, presupuesto, recibo u otro documento. Si no hay numero visible, deja vacio.
- tipo_numero_documento: rotulo del numero de documento no factura (por ejemplo 'nota_entrega', 'orden',
  'pedido', 'presupuesto', 'recibo', 'documento'). Vacio si no hay numero_documento.
- fecha: fecha de emision tal como aparece (ej. 14/08/2026).
- iva_total: monto de IVA del documento si esta claramente visible; si no, vacio.
- total_documento: total, neto o valor final del documento si esta claramente visible; si no, vacio.

REGLAS IMPORTANTES:
1. NO inventes ni adivines. Si un dato no esta claramente visible, deja el campo vacio.
2. El proveedor es el EMISOR, NO el comprador/cliente.
   Nunca reportes como proveedor al comprador ni a: {excl}.
   {rif_excl}
 3. RENGLONES: devuelve una entrada por cada producto/linea de detalle del documento.
    Cada renglon debe tener:
    - producto: nombre o descripcion del articulo (incluye su codigo si aparece en el mismo renglon).
    - cantidad: numero de unidades compradas (ej. '150', '2', '2.00').
    - precio_unitario: precio de UNA unidad, tal como aparece (ej. '339 27', '10.680,00', '3.91').
 4. NO extraigas la unidad de medida (como 'UN', 'UNI', 'KGS', 'UND', 'M', 'L'). Ignorala por completo.
    Por ejemplo, en '2.00 KGS 3.91' la cantidad es '2.00' y el precio unitario es '3.91' (ignora 'KGS').
 5. NO extraigas el total del renglon ni los totales de renglon individuales. Solo usa los campos
    iva_total y total_documento para los totales generales del documento.
 6. La presencia de IVA o total NO convierte un documento en factura. Si el rotulo no dice factura,
    tipo_doc es 'otro' aunque tenga IVA y neto.
 7. Conserva los valores tal como aparecen, incluyendo espacios o separadores (NO los redondees
    ni los "corrijas"). Los numeros se normalizan despues en Python.
"""
