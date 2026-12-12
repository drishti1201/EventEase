import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import { canBook } from './rules'
import EventForm from './EventForm'

const FILTERS = [['name', 'text', 'Name'], ['venue', 'text', 'Venue'], ['date_from', 'date', 'From date'],
  ['date_to', 'date', 'To date'], ['min_price', 'number', 'Min price'], ['max_price', 'number', 'Max price']]
export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre']

export default function Events({ isAdmin }) {
  const [events, setEvents] = useState([])
  const [query, setQuery] = useState('')
  const [message, setMessage] = useState('')
  const [editing, setEditing] = useState(null)

  const load = useCallback(() => api(`/events/search?${query}`).then(setEvents, (e) => setMessage(e.message)), [query])
  useEffect(() => { load() }, [load])

  async function run(action, success) {
    try {
      await action()
      setMessage(success)
      setEditing(null)
    } catch (e) { setMessage(e.message) }
    load()
  }
  function search(e) {
    e.preventDefault()
    const filled = [...new FormData(e.target)].filter(([, v]) => v)
    setQuery(new URLSearchParams(filled).toString())
  }

  return (
    <div className="space-y-4">
      <form onSubmit={search} onReset={() => setQuery('')} className="card grid gap-3 sm:grid-cols-4">
        {FILTERS.map(([name, type, label]) => (
          <label key={name} className="text-sm">{label}<input className="input" name={name} type={type} min="0" /></label>
        ))}
        <label className="text-sm">Category
          <select className="input" name="category"><option value="">All</option>{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select>
        </label>
        <div className="flex items-end gap-3"><button className="btn">Search</button><button type="reset" className="link">Clear</button></div>
      </form>
      {isAdmin && !editing && <button className="btn" onClick={() => setEditing({})}>+ Add event</button>}
      {editing && <EventForm key={editing.id || 'new'} event={editing} onCancel={() => setEditing(null)}
        onSave={(body) => run(() => api(editing.id ? `/events/${editing.id}` : '/events', { method: editing.id ? 'PUT' : 'POST', body }), 'Event saved')} />}
      {message && <p role="status" className="card">{message}</p>}
      {!events.length && <p>No upcoming events found.</p>}
      <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {events.map((ev) => <EventCard key={ev.id} event={ev} isAdmin={isAdmin} run={run} onEdit={() => setEditing(ev)} />)}
      </ul>
    </div>
  )
}

function EventCard({ event, isAdmin, run, onEdit }) {
  const [tickets, setTickets] = useState(1)
  const [extra, setExtra] = useState(10)
  const [confirming, setConfirming] = useState(false)
  const url = `/events/${event.id}`
  return (
    <li className="card space-y-2">
      <p className="text-xs font-semibold uppercase text-indigo-600">{event.category} · {event.code}</p>
      <h2 className="text-lg font-bold">{event.name}</h2>
      <p className="text-sm text-slate-600">{event.venue}<br />{new Date(event.starts_at).toLocaleString()}</p>
      <p>₹{event.price} · {event.seats ? `${event.seats} seats left` : 'Sold out'}</p>
      <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); run(() => api(`${url}/book`, { method: 'POST', body: { tickets: Number(tickets) } }), 'Booking confirmed') }}>
        <input className="input" aria-label="Tickets" type="number" min="1" max={event.seats} value={tickets} onChange={(e) => setTickets(e.target.value)} />
        <button className="btn" disabled={!canBook(event)}>Book</button>
      </form>
      {isAdmin && (
        <div className="space-y-2 border-t pt-2">
          <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); run(() => api(`${url}/add-seats`, { method: 'POST', body: { seats: Number(extra) } }), 'Seats added') }}>
            <input className="input" aria-label="Seats to add" type="number" min="1" value={extra} onChange={(e) => setExtra(e.target.value)} />
            <button className="link whitespace-nowrap">Add seats</button>
          </form>
          <button className="link mr-4" onClick={onEdit}>Edit</button>
          <button className="link !text-red-600" onClick={() => confirming ? run(() => api(url, { method: 'DELETE' }), 'Event deleted') : setConfirming(true)}>
            {confirming ? 'Confirm delete' : 'Delete'}
          </button>
        </div>
      )}
    </li>
  )
}
