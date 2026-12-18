import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi, PageHead, Alert, DownloadButton, formatDate } from '../components/ui'

export default function Downloads() {
  const resumes = useApi('resumes/')
  const analyses = useApi('analyses/')
  const [error, setError] = useState('')

  async function remove(resume) {
    if (!window.confirm(`Delete ${resume.file_name}? Its analyses are deleted too.`)) return
    try {
      await api(`resumes/${resume.id}/`, { method: 'DELETE' })
      resumes.reload()
      analyses.reload()
    } catch (e) {
      setError(e.message)
    }
  }
  return (
    <>
      <PageHead title="Resume download" text="Get your original uploads, tailored resumes and score reports." />
      <Alert>{error || resumes.error || analyses.error}</Alert>
      <section className="panel">
        <h2>Uploaded resumes</h2>
        {resumes.data?.length === 0 && <p className="muted">Nothing uploaded yet. <Link to="/app/upload">Upload a resume</Link>.</p>}
        <ul className="rows">
          {resumes.data?.map((r) => (
            <li key={r.id}>
              <div><strong>{r.file_name}</strong><small>Uploaded {formatDate(r.uploaded_at)}</small></div>
              <div className="actions">
                <DownloadButton path={`resumes/${r.id}/download/`} name={r.file_name}>Download</DownloadButton>
                <button className="btn danger" onClick={() => remove(r)}>Delete</button>
              </div>
            </li>
          ))}
        </ul>
      </section>
      <section className="panel">
        <h2>Tailored resumes and reports</h2>
        {analyses.data?.length === 0 && <p className="muted">Run an analysis to get a report.</p>}
        <ul className="rows">
          {analyses.data?.map((a) => (
            <li key={a.id}>
              <div><strong>{a.job_title}{a.company && ` at ${a.company}`}</strong><small>{formatDate(a.created_at)}, score {a.ats_score}</small></div>
              <div className="actions">
                {a.has_tailored ? (
                  <>
                    <DownloadButton path={`analyses/${a.id}/export/pdf/`} name="Tailored resume.pdf">Resume PDF</DownloadButton>
                    <DownloadButton path={`analyses/${a.id}/export/docx/`} name="Tailored resume.docx">Resume Word</DownloadButton>
                  </>
                ) : <Link className="btn" to={`/app/tailored/${a.id}`}>Create tailored resume</Link>}
                <DownloadButton path={`analyses/${a.id}/report/`} name="ATS report.pdf">Score report</DownloadButton>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </>
  )
}
