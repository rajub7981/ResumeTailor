import { Link } from 'react-router-dom'
import { useApi, PageHead, Alert, Loading, Empty, Score, scoreTone } from '../components/ui'

export default function Dashboard() {
  const { data, error } = useApi('dashboard/')
  if (error) return <Alert>{error}</Alert>
  if (!data) return <Loading />
  const stats = [
    ['Job applications', data.applications, `${data.applied} marked as applied or later`, '/app/history'],
    ['Resumes uploaded', data.resumes, 'PDF and DOCX', '/app/downloads'],
    ['Analyses run', data.analyses, 'Resume against job', '/app/history'],
    ['Average ATS score', data.average_score ?? '–', data.best_score != null ? `Best so far ${data.best_score}` : 'No analysis yet', '/app/score'],
  ]
  const most = Math.max(1, ...data.top_missing.map(([, n]) => n))
  return (
    <>
      <PageHead title="Dashboard" text="Your applications and results at a glance.">
        <Link className="btn" to="/app/upload">Upload resume</Link>
        <Link className="btn primary" to="/app/job">New analysis</Link>
      </PageHead>
      <div className="stats">
        {stats.map(([label, value, note, to]) => (
          <Link to={to} className="stat" key={label}><span>{label}</span><strong>{value}</strong><small>{note}</small></Link>
        ))}
      </div>
      {data.analyses === 0 ? (
        <Empty title="Run your first analysis" text="Upload a resume, then paste the description of a job you want." to="/app/upload" action="Upload resume" />
      ) : (
        <div className="dash-grid">
          <section className="panel">
            <h2>Recent analyses</h2>
            <table>
              <thead><tr><th>Job</th><th>Matched</th><th>Missing</th><th>Score</th></tr></thead>
              <tbody>
                {data.recent.slice(0, 4).map((a) => (
                  <tr key={a.id}>
                    <td><Link to={`/app/analysis/${a.id}`}>{a.job_title}</Link><small>{a.company}</small></td>
                    <td>{a.matched_count}</td><td>{a.missing_count}</td><td><Score value={a.ats_score} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <section className="panel">
            <h2>Score by analysis</h2>
            <div className="columns">
              {data.trend.map((t, i) => (
                <div key={i} title={`${t.label}: ${t.score}`}>
                  <b>{t.score}</b><i className={scoreTone(t.score)} style={{ height: `${t.score}%` }} /><span>{t.label}</span>
                </div>
              ))}
            </div>
          </section>
          <section className="panel">
            <h2>Skills asked for that you miss</h2>
            {data.top_missing.length === 0 && <p className="muted">No gaps found so far.</p>}
            {data.top_missing.slice(0, 5).map(([skill, count]) => (
              <div className="hbar" key={skill}><span>{skill}</span><i style={{ width: `${(count / most) * 100}%` }} /><b>{count}</b></div>
            ))}
          </section>
        </div>
      )}
      <div className="statuses">
        <span>Application status</span>
        {Object.entries(data.by_status).map(([status, count]) => <span key={status}><b>{count}</b> {status}</span>)}
      </div>
    </>
  )
}
