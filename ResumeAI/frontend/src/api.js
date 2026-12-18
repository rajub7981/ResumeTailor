const KEY = 'resumeai_token'
export const getToken = () => localStorage.getItem(KEY)
export const setToken = (token) => (token ? localStorage.setItem(KEY, token) : localStorage.removeItem(KEY))

async function send(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (getToken()) headers.Authorization = `Token ${getToken()}`
  if (body && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(body)
  }
  let response
  try {
    response = await fetch(`/api/${path}`, { method, headers, body })
  } catch {
    throw new Error('Cannot reach the server. Check that the backend is running.')
  }
  if (response.status === 401 && !path.startsWith('auth/')) {
    setToken(null)
    window.location.assign('/login')
  }
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new Error(data.error || data.detail || `Request failed (${response.status}). Check that the backend is running.`)
  }
  return response
}

export async function api(path, options) {
  const response = await send(path, options)
  return response.status === 204 ? null : response.json()
}

export async function downloadFile(path, fallbackName) {
  const response = await send(path)
  const header = response.headers.get('Content-Disposition') || ''
  const name = /filename="([^"]+)"/.exec(header)?.[1] || fallbackName
  const url = URL.createObjectURL(await response.blob())
  const link = Object.assign(document.createElement('a'), { href: url, download: name })
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
