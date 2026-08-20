import type { ReactNode } from 'react'
import './EmptyState.css'

interface EmptyStateProps {
  title: string
  description?: string
  icon?: ReactNode
}

function EmptyState({ title, description, icon }: EmptyStateProps) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon">
        {icon ?? (
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 7h16v12H4z" />
            <path d="M8 7V4h8v3" />
            <path d="M8 12h8" />
          </svg>
        )}
      </div>
      <p className="empty-state-title">{title}</p>
      {description && <p className="empty-state-desc">{description}</p>}
    </div>
  )
}

export default EmptyState
