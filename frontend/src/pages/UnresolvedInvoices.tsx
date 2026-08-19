import { Link } from 'react-router-dom'
import './UnresolvedInvoices.css'

function UnresolvedInvoices() {
  return (
    <section className="placeholder">
      <h1 className="placeholder-title">Facturas no resueltas</h1>
      <p className="placeholder-text">
        Este módulo está en desarrollo. Aquí verás las facturas cuyos campos el
        OCR no pudo leer y que requieren captura manual.
      </p>
      <Link to="/" className="placeholder-back">
        Volver al menú principal
      </Link>
    </section>
  )
}

export default UnresolvedInvoices
