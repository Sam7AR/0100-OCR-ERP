import { useNavigate } from 'react-router-dom'
import './MainMenu.css'

const steps = [
  {
    number: '01',
    to: '/cargar',
    title: 'Cargar facturas',
    description:
      'Sube las imágenes o PDFs con las facturas escaneadas o fotografiadas.',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 16V4" />
        <path d="m7 9 5-5 5 5" />
        <path d="M5 20h14" />
      </svg>
    ),
  },
  {
    number: '02',
    to: '/sin-terminar',
    title: 'Ver facturas sin terminar',
    description:
      'Facturas que marcaste para resolver más tarde y aún faltan por completar.',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 3" />
      </svg>
    ),
  },
  {
    number: '03',
    to: '/no-resueltas',
    title: 'Ver facturas no resueltas',
    description:
      'Facturas cuyos campos el OCR no pudo leer y requieren captura manual.',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 8v5" />
        <path d="M12 16.5v.01" />
      </svg>
    ),
  },
]

function MainMenu() {
  const navigate = useNavigate()

  return (
    <section className="main-menu">
      <header className="main-menu-header">
        <h1 className="main-menu-title">OCR-0100</h1>
        <p className="main-menu-tagline">Escáner de facturas inteligente</p>
      </header>

      <ol className="timeline">
        {steps.map((step, i) => (
          <li className="timeline-step" key={step.to}>
            {i < steps.length - 1 && (
              <span className="timeline-connector" aria-hidden="true" />
            )}
            <button
              type="button"
              className="timeline-node"
              onClick={() => navigate(step.to)}
            >
              <span className="timeline-node-dot">
                <span className="timeline-node-icon">{step.icon}</span>
              </span>
              <span className="timeline-node-number">{step.number}</span>
              <span className="timeline-node-title">{step.title}</span>
              <span className="timeline-node-desc">{step.description}</span>
            </button>
          </li>
        ))}
      </ol>
    </section>
  )
}

export default MainMenu
