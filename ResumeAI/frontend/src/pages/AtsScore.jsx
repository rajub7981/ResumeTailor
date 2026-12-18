import AnalysisPage from '../components/AnalysisPage'
import { DownloadButton, Gauge, scoreTone } from '../components/ui'

const VERDICT = { good: 'Strong match', mid: 'Partial match', low: 'Weak match' }
const ADVICE = {
  good: 'Your resume covers most of what this job asks for. Fix the remaining gaps and apply.',
  mid: 'You meet part of the requirements. Work on the factors with the most points left.',
  low: 'Much of what the job asks for is not visible in your resume yet.',
}

export default function AtsScore() {
  return (
    <AnalysisPage base="/app/score" title="ATS score" text="An ATS-style estimate of how closely the resume matches the job."
      actions={(a) => <DownloadButton path={`analyses/${a.id}/report/`} name="ATS report.pdf" className="btn primary">Download report</DownloadButton>}>
      {(a) => (
        <div className="split score-split">
          <section className="panel center">
            <Gauge value={a.ats_score} size={220} />
            <h2>{VERDICT[scoreTone(a.ats_score)]}</h2>
            <p>{ADVICE[scoreTone(a.ats_score)]}</p>
          </section>
          <section className="panel">
            <h2>How the score is made up</h2>
            {a.breakdown.map((f) => (
              <div className="factor" key={f.name}>
                <div><strong>{f.name}</strong><span>{f.score} / {f.max}</span></div>
                <div className="meter"><i className={scoreTone((f.score / f.max) * 100)} style={{ width: `${(f.score / f.max) * 100}%` }} /></div>
                <small>{f.detail}</small>
              </div>
            ))}
            <p className="muted">This does not reproduce any commercial applicant tracking system.</p>
          </section>
        </div>
      )}
    </AnalysisPage>
  )
}
