export type FacturaStatus = 'pending' | 'unresolved' | 'unfinished' | 'resolved'

export interface Factura {
  id: number
  archivoOriginal: string
  archivoPath: string | null
  status: string
  proveedor: string | null
  rif: string | null
  numeroFactura: string | null
  fecha: string | null
  jsonData: string
  createdAt: string
}

export interface FacturaInput {
  proveedor?: string | null
  rif?: string | null
  numeroFactura?: string | null
  fecha?: string | null
  status?: string
}

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:3000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: init?.body ? { 'Content-Type': 'application/json' } : undefined,
  })

  if (!res.ok) {
    let detail = ''
    try {
      const body = (await res.json()) as { message?: string | string[] }
      detail = Array.isArray(body.message)
        ? body.message.join(', ')
        : (body.message ?? '')
    } catch {
      detail = ''
    }
    throw new Error(`Error ${res.status}${detail ? `: ${detail}` : ''}`)
  }

  if (res.status === 204) return undefined as T
  return (await res.json()) as T
}

export function fetchFacturas(): Promise<Factura[]> {
  return request<Factura[]>('/facturas')
}

export function fetchFactura(id: number): Promise<Factura> {
  return request<Factura>(`/facturas/${id}`)
}

export function updateFactura(id: number, data: FacturaInput): Promise<Factura> {
  return request<Factura>(`/facturas/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  })
}

export function createFactura(data: FacturaInput): Promise<Factura> {
  return request<Factura>('/facturas', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function uploadFacturas(files: File[]): Promise<Factura[]> {
  const formData = new FormData()
  for (const file of files) {
    formData.append('files', file)
  }

  const res = await fetch(`${API_BASE}/facturas/upload`, {
    method: 'POST',
    body: formData,
  })

  if (!res.ok) {
    let detail = ''
    try {
      const body = (await res.json()) as { message?: string | string[] }
      detail = Array.isArray(body.message)
        ? body.message.join(', ')
        : (body.message ?? '')
    } catch {
      detail = ''
    }
    throw new Error(`Error ${res.status}${detail ? `: ${detail}` : ''}`)
  }

  return (await res.json()) as Factura[]
}

export function getArchivoUrl(id: number): string {
  return `${API_BASE}/facturas/${id}/archivo`
}
