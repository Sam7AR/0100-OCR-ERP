import BucketView from '../components/BucketView'
import PageHeader from '../components/PageHeader'
import './UnfinishedInvoices.css'

function UnfinishedInvoices() {
  return (
    <section className="bucket-page">
      <PageHeader
        title="Facturas sin terminar"
        subtitle="Facturas que marcaste para resolver más tarde y aún faltan por completar."
      />
      <BucketView
        status="unfinished"
        emptyTitle="No hay facturas sin terminar"
        emptyDescription="Las facturas que marques para resolver más tarde aparecerán aquí."
      />
    </section>
  )
}

export default UnfinishedInvoices
