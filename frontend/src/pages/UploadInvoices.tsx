import { useEffect, useState } from 'react'
import { fetchFacturas, type Factura } from '../services/facturas'
import { formatSize } from '../utils/format'
import FileDropzone from '../components/FileDropzone'
import FacturasTable from '../components/FacturasTable'
import PageHeader from '../components/PageHeader'
import './UploadInvoices.css'

function UploadInvoices() {
  const [files, setFiles] = useState<File[]>([])
  const [message, setMessage] = useState<string | null>(null)
  const [recent, setRecent] = useState<Factura[]>([])
  const [loadingRecent, setLoadingRecent] = useState(true)

  useEffect(() => {
    let active = true
    fetchFacturas()
      .then((all) => {
        if (active) setRecent(all)
      })
      .catch(() => {
        /* el listado es informativo; no bloquea la subida */
      })
      .finally(() => {
        if (active) setLoadingRecent(false)
      })
    return () => {
      active = false
    }
  }, [])

  const totalSize = files.reduce((acc, f) => acc + f.size, 0)

  const handleSubmit = () => {
    setMessage(
      'La subida de archivos y el procesamiento OCR estarán disponibles cuando el backend lo implemente.',
    )
  }

  return (
    <section className="upload-page">
      <PageHeader
        title="Cargar facturas"
        subtitle="Sube las imágenes o PDFs con las facturas escaneadas o fotografiadas."
      />

      <FileDropzone onFilesChange={setFiles} />

      {files.length > 0 && (
        <div className="upload-summary">
          <span>
            {files.length} archivo{files.length === 1 ? '' : 's'} seleccionado
            {files.length === 1 ? '' : 's'}
          </span>
          <span>{formatSize(totalSize)}</span>
        </div>
      )}

      <div className="upload-actions">
        <button
          type="button"
          className="upload-submit"
          disabled={files.length === 0}
          onClick={handleSubmit}
        >
          Subir facturas
        </button>
        {message && <p className="upload-message">{message}</p>}
      </div>

      <div className="upload-recent">
        <h2 className="upload-recent-title">Facturas ya cargadas</h2>
        {loadingRecent ? (
          <p className="upload-recent-loading">Cargando…</p>
        ) : (
          <FacturasTable
            facturas={recent}
            emptyTitle="Aún no hay facturas cargadas"
            emptyDescription="Las facturas que subas aparecerán aquí después de ser procesadas."
          />
        )}
      </div>
    </section>
  )
}

export default UploadInvoices
