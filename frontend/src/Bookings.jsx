import { useEffect, useState } from 'react'
import { api } from './api'
import { canCancel } from './rules'

export default function Bookings() {
  const [bookings, setBookings] = useState([])
  const [error, setError] = useState('')
  const load = () => api('/bookings/me').then(setBookings, (e) => setError(e.message))
  useEffect(() => { load() }, [])
  async function cancel(id) {
    try { await api(`/bookings/${id}/cancel`, { method: 'POST' }); setError('') }
    catch (e) { setError(e.message) }
    load()
  }
  return (
    <div className="space-y-3">
      <h2 className="text-2xl font-bold">My Bookings</h2>
      {error && <p role="alert" className="text-red-600">{error}</p>}
      {!bookings.length && <p>No bookings yet.</p>}
      {bookings.map((b) => (
        <article key={b.id} className="card flex flex-wrap items-center gap-3">
          <div className="mr-auto">
            <h3 className="font-bold">{b.event_name}</h3>
            <p className="text-sm text-slate-600">{b.tickets} ticket(s) · ₹{b.total_price} · booked {new Date(b.booked_at).toLocaleString()}</p>
          </div>
          <span className="text-sm capitalize">{b.status}</span>
          {canCancel(b) && <button className="btn" onClick={() => cancel(b.id)}>Cancel</button>}
        </article>
      ))}
    </div>
  )
}
