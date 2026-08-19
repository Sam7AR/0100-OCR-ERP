import { NavLink } from 'react-router-dom'
import './Sidebar.css'

const navItems = [
  {
    to: '/',
    label: 'Menú principal',
    description: 'Inicio',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M3 11.5 12 4l9 7.5" />
        <path d="M5.5 10.5V20h13v-9.5" />
      </svg>
    ),
  },
  {
    to: '/cargar',
    label: 'Cargar facturas',
    description: 'Subir PDFs e imágenes',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 16V4" />
        <path d="m7 9 5-5 5 5" />
        <path d="M5 20h14" />
      </svg>
    ),
  },
  {
    to: '/sin-terminar',
    label: 'Facturas sin terminar',
    description: 'Marcadas para resolver luego',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 3" />
      </svg>
    ),
  },
  {
    to: '/no-resueltas',
    label: 'Facturas no resueltas',
    description: 'Campos sin parsear por OCR',
    icon: (
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 8v5" />
        <path d="M12 16.5v.01" />
      </svg>
    ),
  },
]

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <span className="sidebar-brand-mark">OCR</span>
        <span className="sidebar-brand-name">OCR-0100</span>
      </div>

      <nav className="sidebar-nav">
        <p className="sidebar-nav-label">Módulos</p>
        <ul>
          {navItems.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                end={item.to === '/'}
                className={({ isActive }) =>
                  isActive ? 'sidebar-link active' : 'sidebar-link'
                }
              >
                <span className="sidebar-link-icon">{item.icon}</span>
                <span className="sidebar-link-text">
                  <span className="sidebar-link-label">{item.label}</span>
                  <span className="sidebar-link-desc">{item.description}</span>
                </span>
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      <div className="sidebar-footer">
        <p>Contabilidad y administración</p>
      </div>
    </aside>
  )
}

export default Sidebar
