import { useCallback, useEffect, useState } from 'react'
import {
  fetchFacturas,
  uploadFacturas,
  type Factura,
} from '../services/facturas'
import { formatSize } from '../utils/format'
import FileDropzone from '../components/FileDropzone'
import FacturasTable from '../components/FacturasTable'
import PageHeader from '../components/PageHeader'
import './UploadInvoices.css'

function UploadInvoices() {
  const [files, setFiles] = useState<File[]>([])
  const [message, setMessage] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [recent, setRecent] = useState<Factura[]>([])
  const [loadingRecent, setLoadingRecent] = useState(true)

  const loadRecent = useCallback(() => {
    setLoadingRecent(true)
    fetchFacturas()
      .then((all) => setRecent(all))
      .catch(() => {
        /* el listado es informativo; no bloquea la subida */
      })
      .finally(() => setLoadingRecent(false))
  }, [])

  useEffect(() => {
    // Carga inicial del listado (sincronización con el backend).
    // oxlint-disable-next-line react/set-state-in-effect
    loadRecent()
  }, [loadRecent])

  const totalSize = files.reduce((acc, f) => acc + f.size, 0)

  const handleSubmit = async () => {
    if (files.length === 0) return
    setUploading(true)
    setError(null)
    setMessage(null)
    try {
      const created = await uploadFacturas(files)
      setFiles([])
      setMessage(`${created.length} factura${created.length === 1 ? '' : 's'} subida${created.length === 1 ? '' : 's'}.`)
      loadRecent()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al subir las facturas')
    } finally {
      setUploading(false)
    }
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
          disabled={files.length === 0 || uploading}
          onClick={handleSubmit}
        >
          {uploading ? 'Subiendo…' : 'Subir facturas'}
        </button>
        {message && <p className="upload-message upload-message-ok">{message}</p>}
        {error && <p className="upload-message upload-message-error">{error}</p>}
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

