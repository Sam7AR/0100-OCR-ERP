import type { Factura } from '../services/facturas'
import EmptyState from './EmptyState'
import './FacturasTable.css'

interface FacturasTableProps {
  facturas: Factura[]
  onEdit?: (factura: Factura) => void
  emptyTitle?: string
  emptyDescription?: string
}

const STATUS_META: Record<string, { label: string; className: string }> = {
  pending: { label: 'Pendiente', className: 'status-pending' },
  unresolved: { label: 'No resuelta', className: 'status-unresolved' },
  unfinished: { label: 'Sin terminar', className: 'status-unfinished' },
  resolved: { label: 'Resuelta', className: 'status-resolved' },
}

function StatusChip({ status }: { status: string }) {
  const meta = STATUS_META[status] ?? { label: status, className: 'status-unknown' }
  return <span className={`status-chip ${meta.className}`}>{meta.label}</span>
}

function FacturasTable({
  facturas,
  onEdit,
  emptyTitle,
  emptyDescription,
}: FacturasTableProps) {
  if (facturas.length === 0) {
    return (
      <EmptyState
        title={emptyTitle ?? 'No hay facturas'}
        description={emptyDescription}
      />
    )
  }

  return (
    <div className="facturas-table-wrap">
      <table className="facturas-table">
        <thead>
          <tr>
            <th>N.º factura</th>
            <th>Proveedor</th>
            <th>RIF</th>
            <th>Fecha</th>
            <th>Estado</th>
            {onEdit && <th className="facturas-table-action-col">Acción</th>}
          </tr>
        </thead>
        <tbody>
          {facturas.map((f) => (
            <tr key={f.id}>
              <td className={f.numeroFactura ? undefined : 'facturas-missing'}>
                {f.numeroFactura ?? '—'}
              </td>
              <td className={f.proveedor ? undefined : 'facturas-missing'}>
                {f.proveedor ?? '—'}
              </td>
              <td className={f.rif ? undefined : 'facturas-missing'}>
                {f.rif ?? '—'}
              </td>
              <td className={f.fecha ? undefined : 'facturas-missing'}>
                {f.fecha ?? '—'}
              </td>
              <td>
                <StatusChip status={f.status} />
              </td>
              {onEdit && (
                <td className="facturas-table-action-col">
                  <button
                    type="button"
                    className="facturas-edit-btn"
                    onClick={() => onEdit(f)}
                  >
                    Editar
                  </button>
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default FacturasTable
