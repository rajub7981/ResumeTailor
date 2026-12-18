import { Link } from 'react-router-dom'
import Logo from '../components/Logo'
import { Gauge } from '../components/ui'
import { getToken } from '../api'

export default function Home() {
  const signedIn = !!getToken()
  return (
    <div className="home">
      <header>
        <span className="brand"><Logo /> ResumeAI</span>
        <nav>
          {signedIn ? <Link className="btn primary" to="/app">Open dashboard</Link> : (
            <>
              <Link className="btn ghost" to="/login">Log in</Link>
              <Link className="btn primary" to="/register">Create account</Link>
            </>
          )}
        </nav>
      </header>
      <section className="hero">
        <div>
          <h1>See your resume the way the job description reads it</h1>
          <p>Upload a resume, paste a job description and find out which skills match, which are missing and what to fix before you apply.</p>
          <Link className="btn primary big" to={signedIn ? '/app/upload' : '/register'}>Check my resume</Link>
        </div>
        <figure className="sheet-demo">
          <div className="paper">
            <h3>Sample resume</h3>
            <h4>Skills</h4>
            <p><mark>Python</mark>, <mark>Django</mark>, <mark>React</mark>, HTML, CSS, <mark>MySQL</mark></p>
            <h4>Experience</h4>
            <p>Web development intern. Built <mark>REST APIs</mark> used by 120 students.</p>
            <h4>Projects</h4>
            <p>Library manager with <mark>Django</mark> and <mark>MySQL</mark>.</p>
            <div className="redpen">Job also asks for Docker and AWS</div>
          </div>
          <div className="stamp"><Gauge value={72} size={130} /></div>
          <figcaption>Example result</figcaption>
        </figure>
      </section>
      <section className="steps">
        <h2>How it works</h2>
        <ol>
          <li><h3>Upload your resume</h3><p>PDF or DOCX up to 5 MB. Skills, education, experience and projects are picked out for you.</p></li>
          <li><h3>Add the job</h3><p>Paste the description. The required skills and repeated keywords are identified.</p></li>
          <li><h3>Improve and download</h3><p>Read your score factor by factor, get suggestions and download a tailored resume.</p></li>
        </ol>
      </section>
      <footer>The score shows how well a resume matches a job. It does not reproduce any company's screening system.</footer>
    </div>
  )
}
