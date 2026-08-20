import {
  getArchivoUrl,
  type Factura,
  type FacturaInput,
} from '../services/facturas'
import FacturaForm from './FacturaForm'
import InvoiceImageViewer from './InvoiceImageViewer'
import './FacturaEditor.css'

interface FacturaEditorProps {
  factura: Factura
  saving?: boolean
  notice?: string | null
  onBack: () => void
  onSave: (data: FacturaInput) => void
  onResolve: (data: FacturaInput) => void
}

function FacturaEditor({
  factura,
  saving,
  notice,
  onBack,
  onSave,
  onResolve,
}: FacturaEditorProps) {
  return (
    <section className="factura-editor">
      <header className="factura-editor-topbar">
        <button type="button" className="factura-editor-back" onClick={onBack}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M19 12H5" />
            <path d="m12 19-7-7 7-7" />
          </svg>
          Volver a la lista
        </button>
        <span className="factura-editor-file">{factura.archivoOriginal}</span>
        {notice && <span className="factura-editor-notice">{notice}</span>}
      </header>

      <div className="factura-editor-body">
        <aside className="factura-editor-form">
          <FacturaForm
            factura={factura}
            saving={saving}
            onSave={onSave}
            onResolve={onResolve}
          />
        </aside>
        <div className="factura-editor-viewer">
          <InvoiceImageViewer
            key={factura.id}
            src={factura.archivoPath ? getArchivoUrl(factura.id) : undefined}
            fileName={factura.archivoOriginal}
          />
        </div>
      </div>
    </section>
  )
}

export default FacturaEditor
