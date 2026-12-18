import { useEffect, useState } from 'react'
import { useOutletContext } from 'react-router-dom'
import { api, setToken } from '../api'
import { useApi, PageHead, Alert, Loading, formatDate } from '../components/ui'

const FIELDS = [['full_name', 'Full name'], ['email', 'Email'], ['phone', 'Phone'], ['location', 'Location'],
  ['headline', 'Headline'], ['target_role', 'Target role'], ['linkedin', 'LinkedIn or portfolio link']]

export default function Profile() {
  const { reloadUser } = useOutletContext()
  const user = useApi('profile/')
  const [form, setForm] = useState(null)
  const [passwords, setPasswords] = useState({ current_password: '', new_password: '' })
  const [saved, setSaved] = useState({})
  const [changed, setChanged] = useState({})
  useEffect(() => { if (user.data) setForm(user.data) }, [user.data])

  async function save(e) {
    e.preventDefault()
    try {
      await api('profile/', { method: 'PUT', body: Object.fromEntries(FIELDS.map(([k]) => [k, form[k]])) })
      setSaved({ ok: 'Profile saved.' })
      reloadUser()
    } catch (err) {
      setSaved({ error: err.message })
    }
  }
  async function changePassword(e) {
    e.preventDefault()
    try {
      const data = await api('profile/password/', { method: 'POST', body: passwords })
      setToken(data.token)
      setPasswords({ current_password: '', new_password: '' })
      setChanged({ ok: 'Password changed.' })
    } catch (err) {
      setChanged({ error: err.message })
    }
  }
  if (!form) return user.error ? <Alert>{user.error}</Alert> : <Loading />
  return (
    <>
      <PageHead title="Profile" text={`@${form.username}, member since ${formatDate(form.date_joined)}`} />
      <div className="split wide-left">
        <form className="panel" onSubmit={save}>
          <h2>Your details</h2>
          <Alert>{saved.error}</Alert><Alert tone="ok">{saved.ok}</Alert>
          <div className="two">
            {FIELDS.map(([key, label]) => (
              <label key={key}>{label}<input type={key === 'email' ? 'email' : 'text'} required={key === 'email'} value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} /></label>
            ))}
          </div>
          <button className="btn primary">Save profile</button>
        </form>
        <form className="panel" onSubmit={changePassword}>
          <h2>Change password</h2>
          <Alert>{changed.error}</Alert><Alert tone="ok">{changed.ok}</Alert>
          {[['current_password', 'Current password'], ['new_password', 'New password']].map(([key, label]) => (
            <label key={key}>{label}<input type="password" required value={passwords[key]} onChange={(e) => setPasswords({ ...passwords, [key]: e.target.value })} /></label>
          ))}
          <button className="btn">Change password</button>
        </form>
      </div>
    </>
  )
}
