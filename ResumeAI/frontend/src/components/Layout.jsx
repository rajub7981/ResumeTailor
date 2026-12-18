import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { api, setToken } from '../api'
import { useApi } from './ui'
import Logo from './Logo'
import Icon from './Icon'

const GROUPS = [
  ['', [['/app', 'Dashboard', 'grid']]],
  ['Prepare', [['/app/upload', 'Resume upload', 'upload'], ['/app/job', 'Job description', 'briefcase']]],
  ['Results', [['/app/analysis', 'Resume analysis', 'search'], ['/app/score', 'ATS score', 'gauge'], ['/app/skills', 'Missing skills', 'target']]],
  ['Improve', [['/app/suggestions', 'AI suggestions', 'spark'], ['/app/tailored', 'Tailored resume', 'pen']]],
  ['Records', [['/app/downloads', 'Resume download', 'download'], ['/app/history', 'History', 'clock'], ['/app/profile', 'Profile', 'user']]],
]

export default function Layout() {
  const navigate = useNavigate()
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const user = useApi('profile/')
  useEffect(() => setOpen(false), [pathname])

  async function logout() {
    await api('auth/logout/', { method: 'POST' }).catch(() => {})
    setToken(null)
    navigate('/login')
  }
  const name = user.data ? user.data.full_name || user.data.username : ''

  return (
    <div className="shell">
      <aside className={open ? 'sidebar open' : 'sidebar'}>
        <div className="brand-row">
          <Link to="/app" className="brand"><Logo /> ResumeAI</Link>
          <button className="menu" onClick={() => setOpen(!open)} aria-expanded={open}>Menu</button>
        </div>
        <nav aria-label="Main">
          {GROUPS.map(([label, links]) => (
            <div className="group" key={label || 'top'}>
              {label && <h2>{label}</h2>}
              {links.map(([to, text, icon]) => (
                <NavLink key={to} to={to} end={to === '/app'}><Icon name={icon} /><span>{text}</span></NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="who">
          <Link to="/app/profile" className="avatar" aria-label="Open profile">{name.slice(0, 1).toUpperCase()}</Link>
          <div><strong>{name}</strong><button onClick={logout}>Log out</button></div>
        </div>
      </aside>
      <main className="content"><Outlet context={{ reloadUser: user.reload }} /></main>
    </div>
  )
}
