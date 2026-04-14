import { useState } from 'react'
import UploadZone from './components/UploadZone'
import ResultCard from './components/ResultCard'

const DOC_TYPES = [
  { value: 'kyc',                label: 'Know Your Customer (KYC)' },
  { value: 'source_of_funds',    label: 'Source of Funds' },
  { value: 'risk_report',        label: 'Risk Assessment Report' },
  { value: 'affiliate_contract', label: 'Affiliate Contract' },
  { value: 'sar',                label: 'Suspicious Activity Report (SAR)' },
]

export default function App() {
  const [file, setFile]               = useState(null)
  const [docType, setDocType]         = useState('kyc')
  const [extractedData, setExtracted] = useState(null)
  const [loading, setLoading]         = useState(false)
  const [error, setError]             = useState(null)

  const handleExtract = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    setExtracted(null)

    const form = new FormData()
    form.append('file', file)
    form.append('doc_type', docType)

    try {
      const res = await fetch('/api/extract', { method: 'POST', body: form })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body.detail || `Server error ${res.status}`)
      }
      setExtracted(await res.json())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleDownloadJSON = () => {
    if (!extractedData) return
    const blob = new Blob(
      [JSON.stringify(extractedData, null, 2)],
      { type: 'application/json' }
    )
    triggerDownload(blob, `${docType}_extraction.json`)
  }

  const handleDownloadExcel = async () => {
    if (!extractedData) return
    try {
      const res = await fetch('/api/export/excel', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ data: extractedData, doc_type: docType }),
      })
      if (!res.ok) throw new Error('Excel export failed')
      triggerDownload(await res.blob(), `${docType}_extraction.xlsx`)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>Gambling Compliance Pipeline</h1>
          <p>AI-powered document data extraction for gambling compliance teams</p>
        </div>
      </header>

      <main className="main">
        {/* ── Left panel: upload + controls ── */}
        <div className="panel upload-panel">
          <UploadZone file={file} onFileChange={setFile} />

          <div className="controls">
            <div className="form-group">
              <label htmlFor="doc-type">Document Type</label>
              <select
                id="doc-type"
                value={docType}
                onChange={(e) => setDocType(e.target.value)}
              >
                {DOC_TYPES.map(({ value, label }) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </div>

            <button
              className="btn-primary"
              onClick={handleExtract}
              disabled={!file || loading}
            >
              {loading
                ? <><span className="loading-dots">Extracting</span></>
                : 'Extract Data'
              }
            </button>
          </div>

          {error && <div className="error-message">{error}</div>}
        </div>

        {/* ── Right panel: results ── */}
        <div className="panel result-panel">
          {extractedData ? (
            <ResultCard
              data={extractedData}
              docType={docType}
              onDownloadJSON={handleDownloadJSON}
              onDownloadExcel={handleDownloadExcel}
            />
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📋</div>
              <p>
                Upload a compliance document and click <strong>Extract Data</strong> to
                see structured results here.
              </p>
            </div>
          )}
        </div>
      </main>

      <footer className="footer">
        🔒 Documents are processed securely and never stored
      </footer>
    </div>
  )
}

function triggerDownload(blob, filename) {
  const url = URL.createObjectURL(blob)
  const a   = document.createElement('a')
  a.href     = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}
