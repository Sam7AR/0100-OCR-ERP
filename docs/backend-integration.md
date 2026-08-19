# OCR Agent, SQLite and Prisma Handoff

This branch packages the Python OCR agent so the backend developer can integrate it with the NestJS backend, Prisma ORM and the existing React/Vite frontend.

## Architecture

```text
Frontend React/Vite
        |
        v
NestJS API/backend
        |
        v
Prisma ORM
        |
        v
SQLite data/facturas.sqlite
        ^
        |
Python OCR agent writes extracted invoices
```

Responsibilities:
- Frontend: call backend endpoints only.
- Backend: validate requests, use Prisma, parse/stringify `json_data`, and call the OCR agent server-side when needed.
- Prisma: read/update the `facturas` table.
- SQLite: persist invoice rows locally for the MVP.
- Python OCR agent: extract invoices and populate SQLite.

Do not use Prisma, SQLite, `GEMINI_API_KEY`, or the OCR agent from browser/client code.

## Environment

Root OCR environment:

```bash
cp .env.example .env
```

Fill only local secrets in `.env`:

```env
GEMINI_API_KEY=real_key_here
MAX_EXTRACTION_CONCURRENCY=8
DATABASE_URL="file:./data/facturas.sqlite"
```

Backend Prisma environment:

```bash
cp backend/.env.example backend/.env
```

Default Prisma value:

```env
DATABASE_URL="file:../../data/facturas.sqlite"
```

`backend/prisma/schema.prisma` is under `backend/prisma/`, so the relative SQLite path points back to the repo-level `data/facturas.sqlite`.

## Run OCR and Create SQLite

The OCR agent creates the SQLite file and the `facturas` table automatically when saving results.

From the repo root:

```bash
sudo docker compose -f docker-compose.ocr.yml run --rm app uv run python -m agent.invoice_extractor.runner --save-sqlite data/facturas.sqlite <carpeta_o_archivos_de_facturas>
```

Example with a local folder that is not committed:

```bash
sudo docker compose -f docker-compose.ocr.yml run --rm app uv run python -m agent.invoice_extractor.runner --save-sqlite data/facturas.sqlite uploads/facturas
```

Do not commit `.env`, `data/facturas.sqlite`, uploaded invoices, or real invoice images.

This branch intentionally does not include real sample invoices. To smoke test OCR, place non-sensitive local samples under an ignored folder such as `uploads/facturas/`, run the command above, then verify `data/facturas.sqlite` locally. Remove generated data before committing.

## SQLite Contract

Table: `facturas`

```sql
CREATE TABLE IF NOT EXISTS facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo_original TEXT NOT NULL,
    status TEXT NOT NULL,
    proveedor TEXT,
    rif TEXT,
    numero_factura TEXT,
    fecha TEXT,
    json_data TEXT NOT NULL,
    created_at TEXT NOT NULL
);
```

Columns:
- `id`: SQLite autoincrement id.
- `archivo_original`: source filename.
- `status`: `success`, `incomplete`, or `failed`.
- `proveedor`: invoice supplier.
- `rif`: supplier tax id.
- `numero_factura`: invoice number.
- `fecha`: invoice date as text.
- `json_data`: clean business JSON stored as text.
- `created_at`: UTC ISO timestamp.

## `json_data` Shape

```json
{
  "archivo_original": "factura.jpeg",
  "factura": {
    "proveedor": "ELECTROCABLE BOLEITA C A",
    "rif": "J-000704139",
    "numero_factura": "046268",
    "fecha": "2026-08-14"
  },
  "proyectos": {
    "obra_boleita": {
      "pais": "",
      "estado": "",
      "ciudad": ""
    }
  },
  "renglones": [
    {
      "linea": 1,
      "producto": "001 E582508 CONECTOR EMT AL 3/4\" JIFU",
      "cantidad": 150.0,
      "precio_unitario": 339.27,
      "detalle_proyecto": {
        "obra_boleita": 100.0,
        "obra_chacaito": 50.0
      }
    }
  ]
}
```

Initial OCR output stores `proyectos: {}` and each `detalle_proyecto: {}`. Projects are added later by the backend without rerunning OCR.

## Prisma ORM

Prisma files live in the NestJS backend:

```text
backend/prisma/schema.prisma
backend/prisma.config.ts
backend/src/prisma.ts
```

Setup from `backend/`:

```bash
npm install
npm run prisma:validate
npm run prisma:generate
```

The Prisma model maps the existing SQLite table without changing column names in SQLite.

Example backend usage:

```ts
import { prisma } from './prisma';

const rows = await prisma.factura.findMany({
  orderBy: { id: 'desc' },
});

const invoice = rows[0];
const jsonData = JSON.parse(invoice.jsonData) as FacturaJson;
```

Updating `json_data`:

```ts
await prisma.factura.update({
  where: { id: facturaId },
  data: {
    jsonData: JSON.stringify(updatedJsonData),
  },
});
```

Suggested TypeScript type:

```ts
export type FacturaJson = {
  archivo_original: string;
  factura: {
    proveedor: string;
    rif: string;
    numero_factura: string;
    fecha: string;
  };
  proyectos: Record<string, {
    pais: string;
    estado: string;
    ciudad: string;
  }>;
  renglones: Array<{
    linea: number;
    producto: string;
    cantidad: number;
    precio_unitario: number;
    detalle_proyecto: Record<string, number>;
  }>;
};
```

## Recommended Backend Endpoints

Use NestJS controllers/services or another server-side API layer. Keep the frontend consuming HTTP only.

```http
GET /api/facturas
```

Return summarized rows for table/list views.

```http
GET /api/facturas/:id
```

Return one row plus parsed `json_data`.

```http
PATCH /api/facturas/:id/proyectos
```

Update `proyectos` and `renglones[].detalle_proyecto` inside `json_data`.

Suggested body:

```json
{
  "proyectos": {
    "obra_boleita": { "pais": "", "estado": "", "ciudad": "" },
    "obra_chacaito": { "pais": "", "estado": "", "ciudad": "" }
  },
  "renglones": [
    {
      "linea": 1,
      "detalle_proyecto": {
        "obra_boleita": 100.0,
        "obra_chacaito": 50.0
      }
    }
  ]
}
```

## Project Assignment Validation

For each line item:

```text
sum(detalle_proyecto.values()) <= cantidad
```

Example validation:

```ts
function validateProjectAssignments(data: FacturaJson) {
  for (const renglon of data.renglones) {
    const assigned = Object.values(renglon.detalle_proyecto).reduce(
      (total, value) => total + value,
      0,
    );

    if (assigned > renglon.cantidad) {
      throw new Error(
        `Linea ${renglon.linea}: asignado ${assigned} supera cantidad ${renglon.cantidad}`,
      );
    }
  }
}
```

## Deployment Notes

SQLite is acceptable for local development and a VPS-style MVP where the backend and data file live on the same machine.

SQLite is not recommended for persistent writes on Vercel/serverless deployments. If the app moves to serverless, migrate the storage layer to Postgres, MySQL, or Turso/LibSQL and keep the JSON/business contract stable where possible.

## Security Checklist

- Do not commit `.env`.
- Do not expose `GEMINI_API_KEY` to frontend code.
- Do not prefix secrets with `VITE_` or `NEXT_PUBLIC_`.
- Do not commit `data/facturas.sqlite` if it contains real data.
- Do not commit real invoice images or uploaded PDFs.
- Run OCR only from backend/server-side code.
