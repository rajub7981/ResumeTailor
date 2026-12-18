import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { api, getToken, setToken } from '../api'
import { Alert } from '../components/ui'
import Logo from '../components/Logo'

function Frame({ title, text, children }) {
  return (
    <div className="auth">
      <aside>
        <Link to="/" className="brand"><Logo /> ResumeAI</Link>
        <h2>One resume rarely fits <mark>every job</mark></h2>
        <ul>
          <li>Matched and missing skills for each job</li>
          <li>A score you can read factor by factor</li>
          <li>Tailored resume as PDF or Word</li>
        </ul>
      </aside>
      <main><div className="auth-box"><h1>{title}</h1><p className="muted">{text}</p>{children}</div></main>
    </div>
  )
}

function useAuthForm(endpoint, initial, check) {
  const navigate = useNavigate()
  const [form, setForm] = useState(initial)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const bind = (name) => ({ value: form[name], onChange: (e) => setForm({ ...form, [name]: e.target.value }), name, required: true })
  async function submit(e) {
    e.preventDefault()
    const problem = check?.(form)
    if (problem) return setError(problem)
    setBusy(true)
    setError('')
    try {
      const data = await api(endpoint, { method: 'POST', body: form })
      setToken(data.token)
      navigate('/app')
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }
  return { bind, submit, error, busy }
}

export function Login() {
  const { bind, submit, error, busy } = useAuthForm('auth/login/', { identifier: '', password: '' })
  if (getToken()) return <Navigate to="/app" replace />
  return (
    <Frame title="Log in" text="Use your username or email.">
      <form onSubmit={submit}>
        <Alert>{error}</Alert>
        <label>Username or email<input {...bind('identifier')} autoComplete="username" /></label>
        <label>Password<input type="password" {...bind('password')} autoComplete="current-password" /></label>
        <button className="btn primary big" disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
      </form>
      <p>New here? <Link to="/register">Create an account</Link></p>
    </Frame>
  )
}

export function Register() {
  const { bind, submit, error, busy } = useAuthForm(
    'auth/register/', { full_name: '', username: '', email: '', password: '', confirm: '' },
    (f) => (f.password !== f.confirm ? 'The two passwords do not match.' : ''))
  if (getToken()) return <Navigate to="/app" replace />
  return (
    <Frame title="Create your account" text="Your password is stored only as a secure hash.">
      <form onSubmit={submit}>
        <Alert>{error}</Alert>
        <label>Full name<input {...bind('full_name')} autoComplete="name" /></label>
        <div className="two">
          <label>Username<input {...bind('username')} autoComplete="username" /></label>
          <label>Email<input type="email" {...bind('email')} autoComplete="email" /></label>
        </div>
        <div className="two">
          <label>Password<input type="password" {...bind('password')} minLength={8} autoComplete="new-password" /></label>
          <label>Confirm password<input type="password" {...bind('confirm')} autoComplete="new-password" /></label>
        </div>
        <button className="btn primary big" disabled={busy}>{busy ? 'Creating…' : 'Create account'}</button>
      </form>
      <p>Already registered? <Link to="/login">Log in</Link></p>
    </Frame>
  )
}
