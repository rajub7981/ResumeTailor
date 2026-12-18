import { useNavigate, useParams } from 'react-router-dom'
import { useApi, PageHead, Alert, Loading, Empty, formatDate } from './ui'

/* Shared frame for the pages that show one analysis: picks it from the URL or takes the latest. */
export default function AnalysisPage({ base, title, text, actions, children }) {
  const { id } = useParams()
  const navigate = useNavigate()
  const list = useApi('analyses/')
  const currentId = id || list.data?.[0]?.id
  const detail = useApi(currentId ? `analyses/${currentId}/` : null)
  const data = detail.data && String(detail.data.id) === String(currentId) ? detail.data : null

  return (
    <>
      <PageHead title={title} text={text}>
        {list.data?.length > 0 && (
          <label className="picker">
            Analysis
            <select value={currentId} onChange={(e) => navigate(`${base}/${e.target.value}`)}>
              {list.data.map((a) => (
                <option key={a.id} value={a.id}>{`${a.job_title}${a.company ? ` at ${a.company}` : ''} (${formatDate(a.created_at)}, score ${a.ats_score})`}</option>
              ))}
            </select>
          </label>
        )}
        {data && actions?.(data, detail)}
      </PageHead>
      <Alert>{list.error || detail.error}</Alert>
      {list.data?.length === 0 ? (
        <Empty title="No analysis yet" text="Upload a resume, add a job description, then run the analysis." to="/app/job" action="Start an analysis" />
      ) : data ? children(data, detail) : !(list.error || detail.error) && <Loading />}
    </>
  )
}
