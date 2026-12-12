import { useState } from 'react'
import { api } from './api'

export default function Auth({ onLogin }) {
  const [isNew, setNew] = useState(false)
  const [error, setError] = useState('')
  async function submit(e) {
    e.preventDefault()
    const body = Object.fromEntries(new FormData(e.target))
    try {
      if (isNew) await api('/auth/register', { method: 'POST', body })
      onLogin(await api('/auth/login', { method: 'POST', body }))
    } catch (err) { setError(err.message) }
  }
  return (
    <main className="mx-auto mt-16 max-w-sm p-4">
      <form onSubmit={submit} className="card space-y-3">
        <h1 className="text-2xl font-bold">{isNew ? 'Create account' : 'Welcome back'}</h1>
        <input className="input" name="email" type="email" placeholder="Email" aria-label="Email" required />
        <input className="input" name="password" type="password" minLength="8" placeholder="Password (8+ characters)" aria-label="Password" required />
        {error && <p role="alert" className="text-red-600">{error}</p>}
        <button className="btn w-full">{isNew ? 'Register' : 'Log in'}</button>
        <button type="button" className="link" onClick={() => { setNew(!isNew); setError('') }}>
          {isNew ? 'I already have an account' : 'Create an account'}
        </button>
      </form>
    </main>
  )
}
