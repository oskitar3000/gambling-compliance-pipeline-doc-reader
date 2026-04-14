const DOC_LABELS = {
  kyc:                'Know Your Customer (KYC)',
  source_of_funds:    'Source of Funds',
  risk_report:        'Risk Assessment Report',
  affiliate_contract: 'Affiliate Contract',
  sar:                'Suspicious Activity Report',
}

function formatKey(key) {
  return key
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (c) => c.toUpperCase())
}

function FieldValue({ value }) {
  if (value === null || value === undefined) {
    return <span className="null-value">Not found</span>
  }
  if (Array.isArray(value)) {
    if (value.length === 0) return <span className="null-value">None</span>
    return (
      <ul className="value-list">
        {value.map((item, i) => <li key={i}>{String(item)}</li>)}
      </ul>
    )
  }
  return <span>{String(value)}</span>
}

export default function ResultCard({ data, docType, onDownloadJSON, onDownloadExcel }) {
  const title = DOC_LABELS[docType] ?? docType

  return (
    <div className="result-card">
      <div className="result-header">
        <h2>{title}</h2>
        <span className="badge success">Extracted</span>
      </div>

      <div className="result-fields">
        {Object.entries(data).map(([key, value]) => (
          <div key={key} className="field-row">
            <div className="field-label">{formatKey(key)}</div>
            <div className="field-value"><FieldValue value={value} /></div>
          </div>
        ))}
      </div>

      <div className="export-buttons">
        <button className="btn-export btn-json" onClick={onDownloadJSON}>
          ↓ Download JSON
        </button>
        <button className="btn-export btn-excel" onClick={onDownloadExcel}>
          ↓ Download Excel
        </button>
      </div>
    </div>
  )
}
