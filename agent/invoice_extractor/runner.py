"""CLI del agente de extraccion de facturas (modo single y batch)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

from agent.invoice_extractor.batch import BatchReport, collect_images_from_directory, process_invoices_batch
from agent.invoice_extractor.document import load_document
from agent.invoice_extractor.extractor import extract_invoice
from agent.invoice_extractor.schemas import InvoiceExtraction
from agent.invoice_extractor.storage import reset_db, save_result


def _field_str(fr) -> str:
    if not fr.value:
        return "''"
    status = "OK" if fr.valid else "?"
    return f"'{fr.value}' [{status}]"


def _print_result(path: str, result: InvoiceExtraction) -> None:
    print("\n" + "=" * 60)
    print(f"DOCUMENTO: {os.path.basename(path)}")
    print("-" * 60)
    print(f"tipo_doc:             {_field_str(result.header.tipo_doc)}")
    print(f"proveedor:            {_field_str(result.header.proveedor)}")
    print(f"rif:                  {_field_str(result.header.rif)}")
    print(f"numero_factura:       {_field_str(result.header.numero_factura)}")
    print(f"numero_documento:     {_field_str(result.header.numero_documento)}")
    print(f"tipo_numero_documento:{_field_str(result.header.tipo_numero_documento)}")
    print(f"fecha:                {_field_str(result.header.fecha)}")
    print(f"iva_total:            {_field_str(result.header.iva_total)}")
    print(f"total_documento:      {_field_str(result.header.total_documento)}")
    print(f"renglones: {len(result.renglones)}")
    for i, item in enumerate(result.renglones, 1):
        print(f"  {i}. {item.producto.value} | cant={item.cantidad.value} "
              f"| p.u.={item.precio_unitario.value}")
    print(f"completo: {result.completo}")
    if result.diagnostico.campos_faltantes:
        print("faltantes: " + ", ".join(result.diagnostico.campos_faltantes))
    if result.diagnostico.errores:
        print("errores:")
        for e in result.diagnostico.errores:
            print(f"  - {e}")
    print(f"modelos: {', '.join(sorted(set(result.diagnostico.modelos_usados)))}")
    print(f"tiempo: {result.diagnostico.tiempo_total_ms} ms")
    print("=" * 60)


def _log(path: str, modo: str, result: InvoiceExtraction, t0: float) -> None:
    elapsed = time.monotonic() - t0
    print(
        f"[LOG] modo={modo} archivo={os.path.basename(path)} "
        f"tiempo={elapsed:.2f}s completo={result.completo} "
        f"modelos={','.join(sorted(set(result.diagnostico.modelos_usados))) or '-'} "
        f"faltantes={len(result.diagnostico.campos_faltantes)} "
        f"errores={len(result.diagnostico.errores)}"
    )


def process_file(path: str, modo: str = "single") -> InvoiceExtraction:
    image_b64, mime, text = load_document(path)
    result = extract_invoice(image_b64, mime, invoice_text=text)
    result.diagnostico.modo = modo
    _print_result(path, result)
    return result


def _run_files(args: argparse.Namespace, files: list[str]) -> int:
    modo = "batch" if len(files) > 1 else "single"
    t0 = time.monotonic()

    if modo == "batch":
        report: BatchReport = process_invoices_batch(files)
        if args.save_sqlite:
            for item in report.items:
                save_result(args.save_sqlite, item.archivo, item.status, item.resultado, error=item.error)
            print(f"[SAVED] {len(report.items)} factura(s) en {args.save_sqlite}")
        if args.json:
            print(json.dumps(report.model_dump(), ensure_ascii=False, indent=2))
        else:
            for item in report.items:
                if item.status == "failed":
                    print(f"[ERROR] {item.archivo}: {item.error}", file=sys.stderr)
                elif item.resultado is not None:
                    _print_result(item.archivo, item.resultado)
        print(
            f"\n[RESUMEN] total={report.total} success={report.success} "
            f"incomplete={report.incomplete} failed={report.failed} "
            f"tiempo total={time.monotonic() - t0:.2f}s"
        )
        return 0

    results: list[dict] = []
    for path in files:
        try:
            image_b64, mime, text = load_document(path)
            result = extract_invoice(image_b64, mime, invoice_text=text)
            result.diagnostico.modo = modo
            if args.save_sqlite:
                status = "success" if result.completo else "incomplete"
                save_result(args.save_sqlite, os.path.basename(path), status, result)
            if args.json:
                results.append(
                    {"archivo": os.path.basename(path), "resultado": result.model_dump()}
                )
            else:
                _print_result(path, result)
                _log(path, modo, result, t0)
        except Exception as exc:  # noqa: BLE001
            print(f"[ERROR] {os.path.basename(path)}: {exc}", file=sys.stderr)
            if args.save_sqlite:
                save_result(args.save_sqlite, os.path.basename(path), "failed", None, error=str(exc))

    if args.save_sqlite:
        print(f"[SAVED] {len(files)} factura(s) en {args.save_sqlite}")
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\n[RESUMEN] {len(files)} factura(s), modo={modo}, tiempo total={time.monotonic() - t0:.2f}s")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agente de extraccion de documentos desde un directorio de imagenes")
    parser.add_argument("directorio", help="Directorio con imagenes de documentos")
    parser.add_argument("--json", action="store_true", help="Emitir JSON en lugar de formato legible")
    parser.add_argument("--save-sqlite", metavar="PATH", help="Guardar resultados en una base SQLite")
    parser.add_argument(
        "--reset-sqlite",
        action="store_true",
        help="Recrear la base SQLite antes de guardar (destructivo). Requiere --save-sqlite.",
    )
    args = parser.parse_args(argv)

    if args.reset_sqlite and not args.save_sqlite:
        print("Error: --reset-sqlite requiere --save-sqlite PATH.", file=sys.stderr)
        return 1

    directorio = args.directorio
    if not os.path.isdir(directorio):
        print(
            f"Error: '{directorio}' no es un directorio. Debes entregar un directorio de imagenes.",
            file=sys.stderr,
        )
        return 1

    files, ignored = collect_images_from_directory(directorio)
    print(f"[INFO] imagenes={len(files)} ignorados={ignored}")
    if not files:
        print("No se encontraron imagenes en el directorio.", file=sys.stderr)
        return 0

    if args.reset_sqlite:
        reset_db(args.save_sqlite)
        print(f"[RESET] base SQLite recreada: {args.save_sqlite}")

    return _run_files(args, files)


if __name__ == "__main__":
    raise SystemExit(main())
