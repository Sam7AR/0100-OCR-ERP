import { useCallback, useEffect, useState } from 'react'
import {
  fetchFacturas,
  updateFactura,
  type Factura,
  type FacturaInput,
  type FacturaStatus,
} from '../services/facturas'
import FacturaEditor from './FacturaEditor'
import FacturasTable from './FacturasTable'
import './BucketView.css'

interface BucketViewProps {
  status: FacturaStatus
  emptyTitle: string
  emptyDescription: string
}

function BucketView({ status, emptyTitle, emptyDescription }: BucketViewProps) {
  const [facturas, setFacturas] = useState<Factura[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [selected, setSelected] = useState<Factura | null>(null)
  const [saving, setSaving] = useState(false)
  const [notice, setNotice] = useState<string | null>(null)

  const runLoad = useCallback(async () => {
    try {
      const all = await fetchFacturas()
      setFacturas(all.filter((f) => f.status === status))
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al cargar facturas')
    } finally {
      setLoading(false)
    }
  }, [status])

  useEffect(() => {
    // Carga inicial de datos desde el backend (sincronización con sistema externo).
    // oxlint-disable-next-line react/set-state-in-effect
    void runLoad()
  }, [runLoad])

  const retry = () => {
    setLoading(true)
    setError(null)
    void runLoad()
  }

  const handleSave = async (data: FacturaInput) => {
    if (!selected) return
    setSaving(true)
    setNotice(null)
    try {
      const updated = await updateFactura(selected.id, data)
      setFacturas((prev) =>
        prev.map((f) => (f.id === updated.id ? updated : f)),
      )
      setSelected(updated)
      setNotice('Cambios guardados.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Error al guardar')
    } finally {
      setSaving(false)
    }
  }

  const handleResolve = async (data: FacturaInput) => {
    if (!selected) return
    setSaving(true)
    setNotice(null)
    try {
      await updateFactura(selected.id, { ...data, status: 'resolved' })
      setFacturas((prev) => prev.filter((f) => f.id !== selected.id))
      setSelected(null)
      setNotice('Factura resuelta correctamente.')
    } catch (err) {
      setNotice(err instanceof Error ? err.message : 'Error al guardar')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return <div className="bucket-view-loading">Cargando facturas…</div>
  }

  if (error) {
    return (
      <div className="bucket-view-error">
        <p>{error}</p>
        <button type="button" onClick={retry}>
          Reintentar
        </button>
      </div>
    )
  }

  if (selected) {
    return (
      <FacturaEditor
        factura={selected}
        saving={saving}
        notice={notice}
        onBack={() => {
          setSelected(null)
          setNotice(null)
        }}
        onSave={handleSave}
        onResolve={handleResolve}
      />
    )
  }

  return (
    <div className="bucket-view">
      {notice && <p className="bucket-view-notice">{notice}</p>}
      <FacturasTable
        facturas={facturas}
        onEdit={(f) => setSelected(f)}
        emptyTitle={emptyTitle}
        emptyDescription={emptyDescription}
      />
    </div>
  )
}

export default BucketView
