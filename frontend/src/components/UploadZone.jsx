import { useRef, useState } from 'react'

export default function UploadZone({ file, onFileChange }) {
  const inputRef = useRef(null)
  const [dragging, setDragging] = useState(false)

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped) onFileChange(dropped)
  }

  const handleChange = (e) => {
    const selected = e.target.files[0]
    if (selected) onFileChange(selected)
  }

  return (
    <div
      className={`upload-zone ${file ? 'file-selected' : ''} ${dragging ? 'dragging' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.png,.jpg,.jpeg,.tiff,.tif,.bmp,.webp"
        onChange={handleChange}
        onClick={(e) => e.stopPropagation()}
      />

      {file ? (
        <>
          <div className="upload-icon">✅</div>
          <p>{file.name}</p>
          <p className="upload-hint" style={{ color: '#16A34A' }}>
            {(file.size / 1024).toFixed(1)} KB — click to replace
          </p>
        </>
      ) : (
        <>
          <div className="upload-icon">📄</div>
          <p>Drag & drop your document here, or click to browse</p>
          <p className="upload-hint">Accepts PDF, PNG, JPG, TIFF — max 20 MB</p>
        </>
      )}
    </div>
  )
}
