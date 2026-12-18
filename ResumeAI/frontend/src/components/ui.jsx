import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, downloadFile } from '../api'

export function useApi(path) {
  const [state, setState] = useState({ data: null, error: '', loading: !!path })
  const load = useCallback(() => {
    if (!path) return setState({ data: null, error: '', loading: false })
    setState((s) => ({ ...s, loading: true, error: '' }))
    api(path)
      .then((data) => setState({ data, error: '', loading: false }))
      .catch((e) => setState({ data: null, error: e.message, loading: false }))
  }, [path])
  useEffect(load, [load])
  return { ...state, reload: load, setData: (data) => setState({ data, error: '', loading: false }) }
}

export const formatDate = (value) =>
  new Date(value).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })

export const scoreTone = (score) => (score >= 75 ? 'good' : score >= 50 ? 'mid' : 'low')

export function PageHead({ title, text, children }) {
  return (
    <header className="page-head">
      <div>
        <h1>{title}</h1>
        {text && <p>{text}</p>}
      </div>
      <div className="actions">{children}</div>
    </header>
  )
}

export const Alert = ({ children, tone = 'error' }) =>
  children ? <div className={`alert ${tone}`} role={tone === 'error' ? 'alert' : 'status'}>{children}</div> : null

export const Loading = () => <p className="muted" role="status">Loading…</p>

export function Empty({ title, text, to, action }) {
  return (
    <div className="panel empty">
      <h2>{title}</h2>
      <p>{text}</p>
      {to && <Link className="btn primary" to={to}>{action}</Link>}
    </div>
  )
}

export const Score = ({ value }) =>
  value == null ? <span className="muted">Not scored</span> : <span className={`pill ${scoreTone(value)}`}>{value}</span>

export function Gauge({ value, size = 180 }) {
  const radius = 70
  const length = 2 * Math.PI * radius
  return (
    <svg className={`gauge ${scoreTone(value)}`} width={size} height={size} viewBox="0 0 180 180" role="img" aria-label={`Score ${value} out of 100`}>
      <circle cx="90" cy="90" r={radius} className="track" />
      <circle cx="90" cy="90" r={radius} className="value" strokeDasharray={`${(value / 100) * length} ${length}`} transform="rotate(-90 90 90)" />
      <text x="90" y="96" textAnchor="middle" className="number">{value}</text>
      <text x="90" y="120" textAnchor="middle" className="unit">out of 100</text>
    </svg>
  )
}

export function Chips({ items, tone = '', none = 'None' }) {
  if (!items?.length) return <p className="muted">{none}</p>
  return <ul className="chips">{items.map((item) => <li key={item} className={tone}>{item}</li>)}</ul>
}

export function DownloadButton({ path, name, children, className = 'btn' }) {
  const [error, setError] = useState('')
  return (
    <>
      <button className={className} onClick={() => { setError(''); downloadFile(path, name).catch((e) => setError(e.message)) }}>
        {children}
      </button>
      {error && <span className="field-error">{error}</span>}
    </>
  )
}
