import { useState } from 'react'
import { api } from '../api'
import AnalysisPage from '../components/AnalysisPage'
import { Alert } from '../components/ui'

function Body({ a, detail }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function generate() {
    setBusy(true)
    setError('')
    try {
      detail.setData(await api(`analyses/${a.id}/suggestions/`, { method: 'POST' }))
    } catch (e) {
      setError(e.message)
    }
    setBusy(false)
  }
  const source = a.recommendations[0]?.source
  return (
    <>
      <div className="toolbar">
        <button className="btn primary" onClick={generate} disabled={busy}>
          {busy ? 'Writing suggestions…' : a.recommendations.length ? 'Regenerate suggestions' : 'Generate suggestions'}
        </button>
        {source && <span className="source">Source: {source}</span>}
      </div>
      <Alert>{error}</Alert>
      <Alert tone="info">{a.note}</Alert>
      {a.recommendations.length === 0 && <p className="muted">No suggestions yet for this analysis.</p>}
      <ol className="suggestions">
        {a.recommendations.map((r) => <li key={r.id}><span>{r.section}</span><p>{r.suggestion}</p></li>)}
      </ol>
    </>
  )
}

export default function Suggestions() {
  return (
    <AnalysisPage base="/app/suggestions" title="AI suggestions" text="Ways to improve the resume for this job, without adding anything that is not true.">
      {(a, detail) => <Body key={a.id} a={a} detail={detail} />}
    </AnalysisPage>
  )
}
