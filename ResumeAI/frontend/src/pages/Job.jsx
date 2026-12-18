import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { useApi, PageHead, Alert, Empty, Loading } from '../components/ui'

export default function Job() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const resumes = useApi('resumes/')
  const jobs = useApi('jobs/')
  const [resumeId, setResumeId] = useState(params.get('resume') || '')
  const [form, setForm] = useState({ job_title: '', company: '', description: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const bind = (name) => ({ name, value: form[name], onChange: (e) => setForm({ ...form, [name]: e.target.value }) })
  const chosen = resumeId || resumes.data?.[0]?.id

  async function run(getJobId) {
    setBusy(true)
    setError('')
    try {
      const jobId = await getJobId()
      const analysis = await api('analyses/', { method: 'POST', body: { resume_id: chosen, job_id: jobId } })
      navigate(`/app/analysis/${analysis.id}`)
    } catch (e) {
      setError(e.message)
      setBusy(false)
      jobs.reload()
    }
  }
  const submit = (e) => {
    e.preventDefault()
    run(async () => (await api('jobs/', { method: 'POST', body: form })).id)
  }

  if (!resumes.data) return resumes.error ? <Alert>{resumes.error}</Alert> : <Loading />
  return (
    <>
      <PageHead title="Job description" text="Paste the job you want to apply for and compare it with one of your resumes." />
      {resumes.data.length === 0 ? (
        <Empty title="Upload a resume first" text="The job description is compared with a resume." to="/app/upload" action="Upload resume" />
      ) : (
        <div className="split wide-left">
          <form className="panel" onSubmit={submit}>
            <Alert>{error}</Alert>
            <div className="two">
              <label>Job title<input {...bind('job_title')} required placeholder="Python Developer" /></label>
              <label>Company<input {...bind('company')} placeholder="Optional" /></label>
            </div>
            <label>Job description<textarea {...bind('description')} required rows={8} placeholder="Paste the responsibilities and requirements" /></label>
            <div className="submit-row">
              <label>Resume to compare
                <select value={chosen} onChange={(e) => setResumeId(e.target.value)}>
                  {resumes.data.map((r) => <option key={r.id} value={r.id}>{r.file_name}</option>)}
                </select>
              </label>
              <button className="btn primary big" disabled={busy}>{busy ? 'Analysing…' : 'Analyse resume'}</button>
            </div>
          </form>
          <section className="panel">
            <h2>Saved jobs</h2>
            {jobs.data?.length === 0 && <p className="muted">Jobs you analyse are saved here.</p>}
            <ul className="rows">
              {jobs.data?.slice(0, 6).map((j) => (
                <li key={j.id}>
                  <div><strong>{j.job_title}</strong><small>{j.company || 'No company'}, {j.required_skills.length} skills</small></div>
                  <button className="link" disabled={busy} onClick={() => run(async () => j.id)}>Analyse</button>
                </li>
              ))}
            </ul>
          </section>
        </div>
      )}
    </>
  )
}
