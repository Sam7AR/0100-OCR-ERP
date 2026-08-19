import { Link } from 'react-router-dom'
import './UploadInvoices.css'

function UploadInvoices() {
  return (
    <section className="placeholder">
      <h1 className="placeholder-title">Cargar facturas</h1>
      <p className="placeholder-text">
        Este módulo está en desarrollo. Pronto podrás subir las imágenes o PDFs
        con las facturas escaneadas o fotografiadas.
      </p>
      <Link to="/" className="placeholder-back">
        Volver al menú principal
      </Link>
    </section>
  )
}

export default UploadInvoices
