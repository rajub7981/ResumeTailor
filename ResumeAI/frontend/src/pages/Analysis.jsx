import { Link } from 'react-router-dom'
import AnalysisPage from '../components/AnalysisPage'
import { Chips, Gauge } from '../components/ui'

function Highlighted({ text, terms }) {
  if (!terms.length) return text
  const escaped = terms.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).sort((a, b) => b.length - a.length)
  const pattern = new RegExp(`(?<![A-Za-z0-9])(${escaped.join('|')})(?![A-Za-z0-9])`, 'gi')
  return text.split(pattern).map((part, i) => (i % 2 ? <mark key={i}>{part}</mark> : part))
}

const Lines = ({ title, items }) => (
  <>
    <h3>{title}</h3>
    {items.length ? <ul className="plain">{items.map((x, i) => <li key={i}>{x}</li>)}</ul> : <p className="muted">Not found in the resume.</p>}
  </>
)

export default function Analysis() {
  return (
    <AnalysisPage base="/app/analysis" title="Resume analysis" text="What was read from your resume, and what matches the job.">
      {(a) => (
        <>
          <section className="panel summary-strip">
            <Gauge value={a.ats_score} size={110} />
            <div><h3>Matched skills ({a.matching_skills.length})</h3><Chips items={a.matching_skills} tone="good" /></div>
            <div><h3>Missing skills ({a.missing_skills.length})</h3><Chips items={a.missing_skills} tone="low" /></div>
            <div className="stack"><Link className="btn" to={`/app/score/${a.id}`}>Score breakdown</Link><Link className="btn primary" to={`/app/suggestions/${a.id}`}>Get suggestions</Link></div>
          </section>
          <div className="split">
            <section className="panel">
              <h2>Extracted information</h2>
              <p><strong>{a.parsed.name}</strong><br /><span className="muted">{[a.parsed.email, a.parsed.phone].filter(Boolean).join(', ')}</span></p>
              <Lines title="Education" items={a.parsed.education} />
              <Lines title="Experience" items={a.parsed.experience} />
              <Lines title="Projects" items={a.parsed.projects} />
              <Lines title="Certifications" items={a.parsed.certifications} />
            </section>
            <section className="panel">
              <h2>Your resume, with matches highlighted</h2>
              <div className="resume-text"><Highlighted text={a.extracted_text} terms={[...a.matching_skills, ...a.matched_keywords]} /></div>
            </section>
          </div>
        </>
      )}
    </AnalysisPage>
  )
}
