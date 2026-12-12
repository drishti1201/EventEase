import { useState } from 'react'
import Auth from './Auth'
import Events from './Events'
import Bookings from './Bookings'

export default function App() {
  const [session, setSession] = useState(() => JSON.parse(localStorage.getItem('session') || 'null'))
  const [page, setPage] = useState('events')
  const save = (s) => {
    s ? localStorage.setItem('session', JSON.stringify(s)) : localStorage.removeItem('session')
    setSession(s)
    setPage('events')
  }
  if (!session) return <Auth onLogin={save} />
  return (
    <>
      <header className="bg-indigo-950 text-white">
        <nav className="mx-auto flex max-w-5xl flex-wrap items-center gap-4 p-4">
          <h1 className="mr-auto text-xl font-bold">🎟 Showtime</h1>
          <button onClick={() => setPage('events')}>Events</button>
          <button onClick={() => setPage('bookings')}>My Bookings</button>
          <button onClick={() => save(null)}>Log out</button>
        </nav>
      </header>
      <main className="mx-auto max-w-5xl p-4">
        {page === 'events' ? <Events isAdmin={session.is_admin} /> : <Bookings />}
      </main>
    </>
  )
}
