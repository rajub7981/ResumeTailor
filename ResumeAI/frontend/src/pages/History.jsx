import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi, PageHead, Alert, Loading, Empty, Score, formatDate } from '../components/ui'

const STATUSES = ['Saved', 'Applied', 'Interview', 'Offer', 'Rejected']

export default function History() {
  const jobs = useApi('jobs/')
  const analyses = useApi('analyses/')
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')

  async function act(path, options) {
    setError('')
    try {
      await api(path, options)
      jobs.reload()
      analyses.reload()
    } catch (e) {
      setError(e.message)
    }
  }
  if (!jobs.data || !analyses.data) return jobs.error || analyses.error ? <Alert>{jobs.error || analyses.error}</Alert> : <Loading />
  const match = (x) => `${x.job_title} ${x.company}`.toLowerCase().includes(search.toLowerCase())

  return (
    <>
      <PageHead title="History" text="Your job applications and every analysis you have run.">
        <input type="search" aria-label="Search by job or company" placeholder="Search job or company" value={search} onChange={(e) => setSearch(e.target.value)} />
      </PageHead>
      <Alert>{error}</Alert>
      {jobs.data.length === 0 ? <Empty title="No history yet" text="Jobs and analyses appear here." to="/app/job" action="Add a job" /> : (
        <>
          <section className="panel">
            <h2>Job applications ({jobs.data.length})</h2>
            <table>
              <thead><tr><th>Job</th><th>Added</th><th>Latest score</th><th>Status</th><th><span className="sr">Actions</span></th></tr></thead>
              <tbody>
                {jobs.data.filter(match).map((j) => (
                  <tr key={j.id}>
                    <td>{j.job_title}<small>{j.company}</small></td>
                    <td>{formatDate(j.created_at)}</td>
                    <td><Score value={j.latest_analysis?.ats_score} /></td>
                    <td>
                      <select aria-label={`Status for ${j.job_title}`} value={j.status} onChange={(e) => act(`jobs/${j.id}/`, { method: 'PATCH', body: { status: e.target.value } })}>
                        {STATUSES.map((s) => <option key={s}>{s}</option>)}
                      </select>
                    </td>
                    <td><button className="link danger" onClick={() => window.confirm(`Delete ${j.job_title} and its analyses?`) && act(`jobs/${j.id}/`, { method: 'DELETE' })}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <section className="panel">
            <h2>Analyses ({analyses.data.length})</h2>
            <table>
              <thead><tr><th>Job</th><th>Resume</th><th>Date</th><th>Score</th><th><span className="sr">Actions</span></th></tr></thead>
              <tbody>
                {analyses.data.filter(match).map((a) => (
                  <tr key={a.id}>
                    <td><Link to={`/app/analysis/${a.id}`}>{a.job_title}</Link><small>{a.company}</small></td>
                    <td>{a.file_name}</td><td>{formatDate(a.created_at)}</td><td><Score value={a.ats_score} /></td>
                    <td><button className="link danger" onClick={() => window.confirm('Delete this analysis?') && act(`analyses/${a.id}/`, { method: 'DELETE' })}>Delete</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
        </>
      )}
    </>
  )
}
