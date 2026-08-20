import BucketView from '../components/BucketView'
import PageHeader from '../components/PageHeader'
import './UnresolvedInvoices.css'

function UnresolvedInvoices() {
  return (
    <section className="bucket-page">
      <PageHeader
        title="Facturas no resueltas"
        subtitle="Facturas cuyos campos el OCR no pudo leer y requieren captura manual."
      />
      <BucketView
        status="unresolved"
        emptyTitle="No hay facturas no resueltas"
        emptyDescription="Cuando el OCR no pueda leer algún campo, la factura aparecerá aquí."
      />
    </section>
  )
}

export default UnresolvedInvoices
