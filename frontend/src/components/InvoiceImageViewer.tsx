import { useEffect, useRef, useState } from 'react'
import type {
  ChangeEvent,
  DragEvent,
  PointerEvent as ReactPointerEvent,
} from 'react'
import './InvoiceImageViewer.css'

interface InvoiceImageViewerProps {
  src?: string
  fileName?: string
}

const MIN_ZOOM = 0.25
const MAX_ZOOM = 5

function clamp(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, value))
}

function InvoiceImageViewer({ src, fileName }: InvoiceImageViewerProps) {
  const [zoom, setZoom] = useState(1)
  const [pan, setPan] = useState({ x: 0, y: 0 })
  const [dragging, setDragging] = useState(false)
  const [localSrc, setLocalSrc] = useState<string | null>(null)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)
  const dragStart = useRef({ x: 0, y: 0 })
  const panStart = useRef({ x: 0, y: 0 })
  const fileInputRef = useRef<HTMLInputElement>(null)

  const effectiveSrc = localSrc ?? src
  const displayName = fileName ?? 'Archivo no especificado'
  const isPdf = !localSrc && (fileName ?? '').toLowerCase().endsWith('.pdf')

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    const onWheel = (e: WheelEvent) => {
      e.preventDefault()
      setZoom((z) => clamp(z + (e.deltaY < 0 ? 0.15 : -0.15), MIN_ZOOM, MAX_ZOOM))
    }
    el.addEventListener('wheel', onWheel, { passive: false })
    return () => el.removeEventListener('wheel', onWheel)
  }, [])

  useEffect(() => {
    return () => {
      if (localSrc) URL.revokeObjectURL(localSrc)
    }
  }, [localSrc])

  const reset = () => {
    setZoom(1)
    setPan({ x: 0, y: 0 })
  }

  const loadFile = (file: File) => {
    if (!file.type.startsWith('image/')) return
    setLocalSrc(URL.createObjectURL(file))
    setError(false)
  }

  const onPointerDown = (e: ReactPointerEvent<HTMLDivElement>) => {
    if (zoom <= 1) return
    setDragging(true)
    dragStart.current = { x: e.clientX, y: e.clientY }
    panStart.current = pan
  }

  const onPointerMove = (e: ReactPointerEvent<HTMLDivElement>) => {
    if (!dragging) return
    setPan({
      x: panStart.current.x + (e.clientX - dragStart.current.x),
      y: panStart.current.y + (e.clientY - dragStart.current.y),
    })
  }

  const endDrag = () => setDragging(false)

  const showEmpty = !effectiveSrc || error

  return (
    <div className="invoice-viewer">
      <div className="invoice-viewer-toolbar">
        <span className="invoice-viewer-filename">{displayName}</span>
        <div className="invoice-viewer-tools">
          <button
            type="button"
            onClick={() => setZoom((z) => clamp(z + 0.2, MIN_ZOOM, MAX_ZOOM))}
            aria-label="Acercar"
          >
            +
          </button>
          <span className="invoice-viewer-zoom">{Math.round(zoom * 100)}%</span>
          <button
            type="button"
            onClick={() => setZoom((z) => clamp(z - 0.2, MIN_ZOOM, MAX_ZOOM))}
            aria-label="Alejar"
          >
            −
          </button>
          <button type="button" onClick={reset} aria-label="Restablecer">
            Restablecer
          </button>
        </div>
      </div>

      <div
        ref={containerRef}
        className="invoice-viewer-canvas"
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={endDrag}
        onPointerLeave={endDrag}
        onDragOver={(e: DragEvent<HTMLDivElement>) => {
          e.preventDefault()
          setDragOver(true)
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e: DragEvent<HTMLDivElement>) => {
          e.preventDefault()
          setDragOver(false)
          const file = e.dataTransfer.files?.[0]
          if (file) loadFile(file)
        }}
        style={{
          cursor: showEmpty
            ? 'default'
            : dragging
              ? 'grabbing'
              : zoom > 1
                ? 'grab'
                : 'default',
        }}
      >
        {!showEmpty && isPdf ? (
          <iframe
            className="invoice-viewer-frame"
            src={effectiveSrc}
            title={displayName}
            style={{
              transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
            }}
          />
        ) : !showEmpty ? (
          <img
            className="invoice-viewer-img"
            src={effectiveSrc}
            alt={displayName}
            draggable={false}
            onError={() => setError(true)}
            style={{
              transform: `translate(${pan.x}px, ${pan.y}px) scale(${zoom})`,
            }}
          />
        ) : (
          <div
            className={`invoice-viewer-empty ${dragOver ? 'is-dragover' : ''}`}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <rect x="3" y="5" width="18" height="14" rx="2" />
              <circle cx="8.5" cy="10" r="1.5" />
              <path d="m21 15-5-5-9 9" />
            </svg>
            <p className="invoice-viewer-empty-title">Imagen no disponible</p>
            <p className="invoice-viewer-empty-desc">
              No se pudo previsualizar el archivo. Suelta una imagen aquí para
              verla.
            </p>
            <button
              type="button"
              className="invoice-viewer-browse"
              onClick={() => fileInputRef.current?.click()}
            >
              Elegir imagen
            </button>
          </div>
        )}
      </div>

      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        className="invoice-viewer-file-input"
        onChange={(e: ChangeEvent<HTMLInputElement>) => {
          const file = e.target.files?.[0]
          if (file) loadFile(file)
          e.target.value = ''
        }}
      />
    </div>
  )
}

export default InvoiceImageViewer
