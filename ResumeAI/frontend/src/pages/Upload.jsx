import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi, PageHead, Alert, Chips, formatDate } from '../components/ui'

export default function Upload() {
  const list = useApi('resumes/')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [over, setOver] = useState(false)

  async function upload(file) {
    if (!file) return
    setError('')
    setResult(null)
    if (!/\.(pdf|docx)$/i.test(file.name)) return setError('Only PDF and DOCX files are supported.')
    if (file.size > 5 * 1024 * 1024) return setError('The file is larger than 5 MB.')
    const body = new FormData()
    body.append('file', file)
    setBusy(true)
    try {
      setResult(await api('resumes/', { method: 'POST', body }))
      list.reload()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHead title="Resume upload" text="Add a PDF or DOCX resume. The text and key details are extracted right away." />
      <div className="split">
        <section>
          <label className={over ? 'drop over' : 'drop'}
            onDragOver={(e) => { e.preventDefault(); setOver(true) }}
            onDragLeave={() => setOver(false)}
            onDrop={(e) => { e.preventDefault(); setOver(false); upload(e.dataTransfer.files[0]) }}>
            <strong>{busy ? 'Reading your resume…' : 'Drop your resume here'}</strong>
            <span>or click to choose a file. PDF or DOCX, up to 5 MB.</span>
            <input type="file" accept=".pdf,.docx" disabled={busy} onChange={(e) => { upload(e.target.files[0]); e.target.value = '' }} />
          </label>
          <Alert>{error}</Alert>
          {result && (
            <div className="panel">
              <Alert tone="ok">{result.file_name} uploaded and read.</Alert>
              <dl className="facts">
                <dt>Name</dt><dd>{result.parsed.name || 'Not found'}</dd>
                <dt>Email</dt><dd>{result.parsed.email || 'Not found'}</dd>
                <dt>Phone</dt><dd>{result.parsed.phone || 'Not found'}</dd>
                <dt>Words</dt><dd>{result.parsed.word_count}</dd>
              </dl>
              <h3>Skills found</h3>
              <Chips items={result.skills} none="No known skills found." />
              <Link className="btn primary" to={`/app/job?resume=${result.id}`}>Add a job description</Link>
            </div>
          )}
        </section>
        <section className="panel">
          <h2>Your resumes</h2>
          {list.data?.length === 0 && <p className="muted">Nothing uploaded yet.</p>}
          <ul className="rows">
            {list.data?.map((r) => (
              <li key={r.id}>
                <div><strong>{r.file_name}</strong><small>{formatDate(r.uploaded_at)}, {Math.ceil(r.file_size / 1024)} KB, {r.skills.length} skills</small></div>
                <Link to={`/app/job?resume=${r.id}`}>Use</Link>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </>
  )
}
