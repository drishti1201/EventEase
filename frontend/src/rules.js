// UI mirrors of the server rules; the API remains the authority.
const upcoming = (iso) => new Date(iso) > new Date()
export const canBook = (event) => event.seats > 0 && upcoming(event.starts_at)
export const canCancel = (b) => b.status === 'confirmed' && upcoming(b.starts_at)
export const errorMessage = (detail) =>
  Array.isArray(detail) ? detail.map((d) => `${d.loc.at(-1)}: ${d.msg}`).join(', ') : detail || 'Request failed'
