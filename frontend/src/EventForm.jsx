import { CATEGORIES } from './Events'

// datetime-local inputs need local time without a zone.
const toLocal = (iso) => iso && new Date(new Date(iso) - new Date(iso).getTimezoneOffset() * 60000).toISOString().slice(0, 16)

export default function EventForm({ event, onSave, onCancel }) {
  function submit(e) {
    e.preventDefault()
    const data = Object.fromEntries(new FormData(e.target))
    onSave({ ...data, starts_at: new Date(data.starts_at).toISOString(), price: Number(data.price), seats: Number(data.seats) })
  }
  const field = (name, label, props) => (
    <label className="text-sm">{label}<input className="input" name={name} defaultValue={event[name]} required {...props} /></label>
  )
  return (
    <form onSubmit={submit} className="card grid gap-3 sm:grid-cols-2">
      {field('code', 'Event code')}
      {field('name', 'Name')}
      {field('venue', 'Venue')}
      <label className="text-sm">Category
        <select className="input" name="category" defaultValue={event.category}>{CATEGORIES.map((c) => <option key={c}>{c}</option>)}</select>
      </label>
      {field('starts_at', 'Date and time', { type: 'datetime-local', defaultValue: toLocal(event.starts_at) })}
      {field('price', 'Price (₹)', { type: 'number', min: 0, step: '0.01' })}
      {field('seats', 'Seats available', { type: 'number', min: 0 })}
      <div className="flex items-end gap-3"><button className="btn">Save</button><button type="button" className="link" onClick={onCancel}>Cancel</button></div>
    </form>
  )
}
