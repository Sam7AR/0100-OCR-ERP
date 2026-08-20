import { useState } from 'react'
import type { Factura, FacturaInput } from '../services/facturas'
import './FacturaForm.css'

interface FacturaFormProps {
  factura: Factura
  saving?: boolean
  onSave: (data: FacturaInput) => void
  onResolve: (data: FacturaInput) => void
}

type FieldKey = 'proveedor' | 'rif' | 'numeroFactura' | 'fecha'

interface FieldDef {
  key: FieldKey
  label: string
  placeholder: string
  type?: string
}

const FIELDS: FieldDef[] = [
  { key: 'proveedor', label: 'Proveedor', placeholder: 'Nombre del proveedor' },
  { key: 'rif', label: 'RIF', placeholder: 'J-12345678-9' },
  { key: 'numeroFactura', label: 'Número de factura', placeholder: '000123' },
  { key: 'fecha', label: 'Fecha', placeholder: 'YYYY-MM-DD', type: 'date' },
]

function FacturaForm({ factura, saving, onSave, onResolve }: FacturaFormProps) {
  const [values, setValues] = useState<Record<FieldKey, string>>({
    proveedor: factura.proveedor ?? '',
    rif: factura.rif ?? '',
    numeroFactura: factura.numeroFactura ?? '',
    fecha: factura.fecha ?? '',
  })

  const setField = (key: FieldKey, value: string) =>
    setValues((prev) => ({ ...prev, [key]: value }))

  const allFilled = FIELDS.every((f) => values[f.key].trim() !== '')

  const buildPayload = (): FacturaInput => ({
    proveedor: values.proveedor.trim() || null,
    rif: values.rif.trim() || null,
    numeroFactura: values.numeroFactura.trim() || null,
    fecha: values.fecha.trim() || null,
  })

  return (
    <form
      className="factura-form"
      onSubmit={(e) => {
        e.preventDefault()
        onSave(buildPayload())
      }}
    >
      <div className="factura-form-fields">
        {FIELDS.map((f) => {
          const empty = values[f.key].trim() === ''
          return (
            <label className="factura-form-field" key={f.key}>
              <span className="factura-form-label">
                {f.label}
                {empty && <span className="factura-form-missing">falta</span>}
              </span>
              <input
                className={
                  empty ? 'factura-form-input is-missing' : 'factura-form-input'
                }
                type={f.type ?? 'text'}
                value={values[f.key]}
                placeholder={f.placeholder}
                onChange={(e) => setField(f.key, e.target.value)}
              />
            </label>
          )
        })}
      </div>

      <div className="factura-form-actions">
        <button
          type="submit"
          className="factura-form-btn factura-form-btn-secondary"
          disabled={saving}
        >
          Guardar
        </button>
        <button
          type="button"
          className="factura-form-btn factura-form-btn-primary"
          disabled={saving || !allFilled}
          onClick={() => onResolve(buildPayload())}
        >
          Guardar y resolver
        </button>
      </div>
    </form>
  )
}

export default FacturaForm
