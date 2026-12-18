import { useState } from 'react'
import { api } from '../api'
import AnalysisPage from '../components/AnalysisPage'
import { Alert, DownloadButton } from '../components/ui'

const LISTS = [['experience', 'Experience'], ['projects', 'Projects'], ['education', 'Education'], ['certifications', 'Certifications']]

function Body({ a, detail }) {
  const [draft, setDraft] = useState(null)
  const [busy, setBusy] = useState(false)
  const [message, setMessage] = useState({ text: '', tone: 'ok' })
  const t = a.tailored

  async function call(method, body, done) {
    setBusy(true)
    setMessage({ text: '', tone: 'ok' })
    try {
      const data = await api(`analyses/${a.id}/tailored/`, { method, body })
      detail.setData(data)
      setDraft(null)
      setMessage({ text: data.tailored.note || done, tone: data.tailored.note ? 'info' : 'ok' })
    } catch (e) {
      setMessage({ text: e.message, tone: 'error' })
    }
    setBusy(false)
  }
  const edit = () => setDraft({
    summary: t.summary, skills: t.skills.join(', '),
    ...Object.fromEntries(LISTS.map(([k]) => [k, t[k].join('\n')])),
  })
  const save = () => call('PUT', {
    summary: draft.summary, skills: draft.skills.split(','),
    ...Object.fromEntries(LISTS.map(([k]) => [k, draft[k].split('\n')])),
  }, 'Changes saved.')
  const bind = (key) => ({ value: draft[key], onChange: (e) => setDraft({ ...draft, [key]: e.target.value }) })

  if (!t) return (
    <div className="panel empty">
      <Alert>{message.tone === 'error' && message.text}</Alert>
      <h2>Create a resume for {a.job_title}</h2>
      <p>Your own content is reorganised for this job. You can edit everything before downloading.</p>
      <button className="btn primary" disabled={busy} onClick={() => call('POST', undefined, 'Tailored resume created.')}>{busy ? 'Creating…' : 'Create tailored resume'}</button>
    </div>
  )
  return (
    <>
      <div className="toolbar">
        {draft ? (
          <>
            <button className="btn primary" onClick={save} disabled={busy}>Save changes</button>
            <button className="btn" onClick={() => setDraft(null)}>Cancel</button>
          </>
        ) : (
          <>
            <DownloadButton path={`analyses/${a.id}/export/pdf/`} name="Tailored resume.pdf" className="btn primary">Download PDF</DownloadButton>
            <DownloadButton path={`analyses/${a.id}/export/docx/`} name="Tailored resume.docx">Download Word</DownloadButton>
            <button className="btn" onClick={edit}>Edit</button>
            <button className="btn" disabled={busy} onClick={() => call('POST', undefined, 'Created again.')}>{busy ? 'Creating…' : 'Create again'}</button>
          </>
        )}
        <span className="source">Source: {t.source}</span>
      </div>
      <Alert tone={message.tone}>{message.text}</Alert>
      {draft ? (
        <div className="panel">
          <label>Summary<textarea rows={4} {...bind('summary')} /></label>
          <label>Skills, separated by commas<textarea rows={2} {...bind('skills')} /></label>
          {LISTS.map(([k, label]) => <label key={k}>{label}, one item per line<textarea rows={4} {...bind(k)} /></label>)}
        </div>
      ) : (
        <article className="paper resume">
          <h2>{t.name || 'Your name'}</h2>
          <p className="contact">{[t.email, t.phone, ...(t.links || [])].filter(Boolean).join('  |  ')}</p>
          <h3>Summary</h3><p>{t.summary}</p>
          {t.skills.length > 0 && <><h3>Skills</h3><p>{t.skills.join(', ')}</p></>}
          {LISTS.map(([k, label]) => t[k].length > 0 && <div key={k}><h3>{label}</h3><ul>{t[k].map((x, i) => <li key={i}>{x}</li>)}</ul></div>)}
        </article>
      )}
    </>
  )
}

export default function Tailored() {
  return (
    <AnalysisPage base="/app/tailored" title="Tailored resume" text="Check every line before you send it to an employer.">
      {(a, detail) => <Body key={a.id} a={a} detail={detail} />}
    </AnalysisPage>
  )
}
