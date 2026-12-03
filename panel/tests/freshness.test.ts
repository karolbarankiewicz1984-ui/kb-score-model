import assert from 'node:assert/strict';
import test from 'node:test';
import { sourceFreshness } from '../src/freshness.ts';
import type { Snapshot } from '../src/types.ts';

const now = Date.parse('2026-11-30T23:05:00Z'); // 00:05 a day later in Warsaw.
const stamp = (value:string) => ({as_of_utc:value});

function view(forecast:string, quotes:string[], audit = {}) {
  return sourceFreshness({ manifest: { forecast_cutoff_utc: forecast, audit_as_of_utc: '2026-11-30T12:00:00Z' },
    rows: quotes.map(captured_at_utc => ({quote:{captured_at_utc}})), sections:{AUDIT:audit} } as Snapshot, now);
}

test('Warsaw midnight and import date do not make a previous-day forecast current', () => {
  const state = view('2026-11-30T22:59:59Z', []);
  assert.equal(state.forecast.status, 'Z wcześniejszego dnia');
  assert.equal(state.odds.status, 'Brak zweryfikowanych zapisanych kursów');
  assert.equal(state.audit.status, 'Znana tylko data graniczna pakietu');
  assert.equal(view('2026-11-30T23:00:00Z', []).forecast.status, 'Z dzisiaj');
});

test('quotes carry their true range and older audit component determines freshness', () => {
  const current = stamp('2026-11-30T16:00:00Z');
  const older = stamp('2026-11-27T16:00:00Z');
  const state = view('2026-11-30T22:59:00Z', ['2026-11-30T22:59:59Z','2026-11-30T23:01:00Z'],
    {abc:current, shadow:current, priced_abc:older, priced_shadow:current});
  assert.equal(state.odds.status, 'Zapisane z różnych dni, w tym dzisiaj');
  assert.equal(state.odds.until, Date.parse('2026-11-30T23:01:00Z'));
  assert.equal(state.audit.status, 'Co najmniej jeden audyt starszy niż 48 godz.');
  assert.equal(state.audit.since, Date.parse(older.as_of_utc));
  assert.equal(view('2026-11-30T22:59:00Z', ['2026-11-30T23:06:00Z']).odds.status, 'Czas zapisu kursu w przyszłości');
  assert.equal(view('2026-11-30T22:59:00Z', [], {abc:current}).audit.status, 'Niepełne daty audytów');
});
