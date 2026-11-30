import { useEffect, useRef, useState } from 'react'
import type { ChangeEvent, DragEvent } from 'react'
import { ApiError, uploadResume } from '../api'
import type { Resume } from '../types'
import { UploadIcon } from './icons'
import { StatusNote } from './StatusNote'

const MAX_BYTES = 5 * 1024 * 1024
const ALLOWED = new Set(['pdf', 'docx', 'txt'])

interface UploadViewProps {
  onUploaded: (resume: Resume) => void
  corpusIsEmpty: boolean
}

function extensionOf(name: string): string {
  return name.split('.').pop()?.toLowerCase() ?? ''
}

export function UploadView({ onUploaded, corpusIsEmpty }: UploadViewProps) {
  const [status, setStatus] = useState<'idle' | 'uploading' | 'error'>('idle')
  const [message, setMessage] = useState('')
  const [fileName, setFileName] = useState('')
  const [elapsed, setElapsed] = useState(0)
  const [dragActive, setDragActive] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (status !== 'uploading') return
    setElapsed(0)
    const timer = window.setInterval(() => {
      setElapsed((seconds) => seconds + 1)
    }, 1000)
    return () => window.clearInterval(timer)
  }, [status])

  async function handleFile(file: File) {
    if (!ALLOWED.has(extensionOf(file.name))) {
      setStatus('error')
      setMessage('Choose a PDF, DOCX, or TXT file.')
      return
    }
    if (file.size === 0) {
      setStatus('error')
      setMessage('That file is empty. Choose another one.')
      return
    }
    if (file.size > MAX_BYTES) {
      setStatus('error')
      setMessage('That file is larger than 5 MB. Choose a smaller file.')
      return
    }

    setStatus('uploading')
    setFileName(file.name)
    setMessage('')

    try {
      const resume = await uploadResume(file)
      onUploaded(resume)
    } catch (error) {
      setStatus('error')
      if (error instanceof ApiError) {
        if (error.status === 415) {
          setMessage(
            'That format is not supported. Choose a PDF, DOCX, or TXT file.',
          )
        } else if (error.status === 413) {
          setMessage('That file is larger than 5 MB. Choose a smaller file.')
        } else if (error.status === 422) {
          setMessage(
            'That file could not be read. Try another copy, or export it as a PDF.',
          )
        } else {
          setMessage(error.detail)
        }
      } else {
        setMessage('Something went wrong while reading the file. Try again.')
      }
    }
  }

  function onInputChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (file) void handleFile(file)
    event.target.value = ''
  }

  function onDrop(event: DragEvent<HTMLElement>) {
    event.preventDefault()
    setDragActive(false)
    const file = event.dataTransfer.files?.[0]
    if (file) void handleFile(file)
  }

  const dropLabel =
    status === 'uploading'
      ? 'Reading your resume'
      : dragActive
        ? 'Release to read'
        : 'Drop a resume here'

  return (
    <div className="upload-screen">
      <div className="upload-copy">
        <p className="upload-eyebrow font-data">Resume intake</p>
        <h1 className="upload-hero font-display">Find the work that fits.</h1>
        <p className="upload-lede">
          Drop a resume. The placement office ranks every opening against your
          experience, skills, and pay expectations.
        </p>
      </div>

      <div>
        <div
          className={`intake-plane ${dragActive ? 'is-dragging' : ''}`}
          onDragOver={(event) => {
            event.preventDefault()
            setDragActive(true)
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={onDrop}
        >
          <span aria-hidden="true" className="corner corner-tl" />
          <span aria-hidden="true" className="corner corner-tr" />
          <span aria-hidden="true" className="corner corner-bl" />
          <span aria-hidden="true" className="corner corner-br" />

          <UploadIcon className="upload-icon" />
          <div>
            <p className="upload-drop-title font-display">{dropLabel}</p>
            <p className="upload-or">
              or{' '}
              <label htmlFor="resume-file" className="upload-choose">
                choose a file
              </label>
            </p>
          </div>

          <input
            ref={inputRef}
            id="resume-file"
            type="file"
            accept=".pdf,.docx,.txt"
            className="sr-only"
            onChange={onInputChange}
          />

          <p className="upload-formats">
            PDF, DOCX, or TXT, up to 5 MB.
          </p>
          <p className="upload-privacy">
            Parsed by the local model on this machine.
          </p>
        </div>

        <div className="mt-5" aria-live="polite">
          {status === 'uploading' ? (
            <StatusNote tone="info" title="Reading your resume">
              <p>
                The local model is extracting experience and skills. This can
                take up to a minute.
              </p>
              <p className="mt-2 font-data text-[11px] text-faint">
                {fileName}, {elapsed}s elapsed
              </p>
            </StatusNote>
          ) : null}

          {status === 'error' ? (
            <StatusNote tone="error" title="That file could not be opened">
              <p>{message}</p>
            </StatusNote>
          ) : null}
        </div>

        {corpusIsEmpty ? (
          <div className="mt-8">
            <StatusNote tone="info" title="No openings loaded">
              <p>The database is empty. Load the demo listings first:</p>
              <code className="mt-2 block w-fit border border-line bg-sunken px-2 py-1 font-data text-[12px] text-ink">
                python -m app.cli ingest
              </code>
            </StatusNote>
          </div>
        ) : null}
      </div>
    </div>
  )
}
