import { Link } from 'react-router-dom'
import './UnfinishedInvoices.css'

function UnfinishedInvoices() {
  return (
    <section className="placeholder">
      <h1 className="placeholder-title">Facturas sin terminar</h1>
      <p className="placeholder-text">
        Este módulo está en desarrollo. Aquí verás las facturas que marcaste
        para resolver más tarde.
      </p>
      <Link to="/" className="placeholder-back">
        Volver al menú principal
      </Link>
    </section>
  )
}

export default UnfinishedInvoices
