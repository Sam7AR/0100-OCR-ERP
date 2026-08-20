import { useRef, useState } from 'react'
import type { ChangeEvent, DragEvent } from 'react'
import { formatSize } from '../utils/format'
import './FileDropzone.css'

interface FileDropzoneProps {
  onFilesChange?: (files: File[]) => void
}

const ACCEPTED_TYPES = ['application/pdf', 'image/png', 'image/jpeg', 'image/webp']

function isAccepted(file: File) {
  return ACCEPTED_TYPES.includes(file.type)
}

function FileDropzone({ onFilesChange }: FileDropzoneProps) {
  const [files, setFiles] = useState<File[]>([])
  const [dragOver, setDragOver] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const updateFiles = (next: File[]) => {
    setFiles(next)
    onFilesChange?.(next)
  }

  const addFiles = (incoming: File[]) => {
    const accepted = incoming.filter(isAccepted)
    if (accepted.length === 0) return
    updateFiles([...files, ...accepted])
  }

  const removeFile = (index: number) => {
    updateFiles(files.filter((_, i) => i !== index))
  }

  return (
    <div className="file-dropzone">
      <div
        className={`file-dropzone-area ${dragOver ? 'is-dragover' : ''}`}
        onDragOver={(e: DragEvent<HTMLDivElement>) => {
          e.preventDefault()
          setDragOver(true)
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e: DragEvent<HTMLDivElement>) => {
          e.preventDefault()
          setDragOver(false)
          addFiles(Array.from(e.dataTransfer.files))
        }}
        onClick={() => inputRef.current?.click()}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') inputRef.current?.click()
        }}
      >
        <svg className="file-dropzone-icon" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 16V4" />
          <path d="m7 9 5-5 5 5" />
          <path d="M5 20h14" />
        </svg>
        <p className="file-dropzone-title">Arrastra tus facturas aquí</p>
        <p className="file-dropzone-desc">
          o haz clic para seleccionar. PDF o imágenes (PNG, JPG, WebP).
        </p>
      </div>

      {files.length > 0 && (
        <ul className="file-dropzone-list">
          {files.map((file, i) => (
            <li className="file-dropzone-item" key={`${file.name}-${i}`}>
              <span
                className={`file-dropzone-badge ${
                  file.type === 'application/pdf' ? 'is-pdf' : 'is-img'
                }`}
              >
                {file.type === 'application/pdf' ? 'PDF' : 'IMG'}
              </span>
              <div className="file-dropzone-meta">
                <span className="file-dropzone-name">{file.name}</span>
                <span className="file-dropzone-size">{formatSize(file.size)}</span>
              </div>
              <button
                type="button"
                className="file-dropzone-remove"
                onClick={() => removeFile(i)}
                aria-label="Quitar archivo"
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M18 6 6 18" />
                  <path d="m6 6 12 12" />
                </svg>
              </button>
            </li>
          ))}
        </ul>
      )}

      <input
        ref={inputRef}
        type="file"
        multiple
        accept=".pdf,.png,.jpg,.jpeg,.webp,application/pdf,image/png,image/jpeg,image/webp"
        className="file-dropzone-input"
        onChange={(e: ChangeEvent<HTMLInputElement>) => {
          addFiles(Array.from(e.target.files ?? []))
          e.target.value = ''
        }}
      />
    </div>
  )
}

export default FileDropzone
