import { Link } from 'react-router-dom'
import AnalysisPage from '../components/AnalysisPage'
import { Chips } from '../components/ui'

export default function Skills() {
  return (
    <AnalysisPage base="/app/skills" title="Missing skills and keywords" text="Job requirements that were not found in your resume.">
      {(a) => (
        <>
          <div className="split even">
            <section className="panel edge-low"><h2>Missing skills ({a.missing_skills.length})</h2><Chips items={a.missing_skills} tone="low" none="Every listed skill was found." /></section>
            <section className="panel edge-good"><h2>Matched skills ({a.matching_skills.length})</h2><Chips items={a.matching_skills} tone="good" none="No listed skill was found." /></section>
            <section className="panel edge-low"><h2>Missing keywords ({a.missing_keywords.length})</h2><Chips items={a.missing_keywords} tone="low" none="No keywords missing." /></section>
            <section className="panel edge-good"><h2>Matched keywords ({a.matched_keywords.length})</h2><Chips items={a.matched_keywords} tone="good" /></section>
          </div>
          <p className="note">Add a skill only if you really have it. <Link to={`/app/suggestions/${a.id}`}>See how to present what you have</Link>.</p>
        </>
      )}
    </AnalysisPage>
  )
}
