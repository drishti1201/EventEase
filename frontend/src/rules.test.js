import { expect, test } from 'vitest'
import { canBook, canCancel, errorMessage } from './rules'

const future = '2099-01-01T00:00:00+00:00', past = '2000-01-01T00:00:00+00:00'

test('booking is blocked when sold out or started', () => {
  expect(canBook({ seats: 1, starts_at: future })).toBe(true)
  expect(canBook({ seats: 0, starts_at: future })).toBe(false)
  expect(canBook({ seats: 5, starts_at: past })).toBe(false)
})
test('only confirmed bookings before the start can be cancelled', () => {
  expect(canCancel({ status: 'confirmed', starts_at: future })).toBe(true)
  expect(canCancel({ status: 'cancelled', starts_at: future })).toBe(false)
  expect(canCancel({ status: 'confirmed', starts_at: past })).toBe(false)
})
test('API errors become readable text', () => {
  expect(errorMessage('Admin only')).toBe('Admin only')
  expect(errorMessage([{ loc: ['body', 'seats'], msg: 'too small' }])).toBe('seats: too small')
})
