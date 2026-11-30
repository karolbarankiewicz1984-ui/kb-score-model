import type { Snapshot } from './types.ts';

const zone = 'Europe/Warsaw';
const localDay = new Intl.DateTimeFormat('en-CA', { timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit' });
export const warsawTime = new Intl.DateTimeFormat('pl-PL', { timeZone: zone, dateStyle: 'medium', timeStyle: 'short' });
const auditLimit = 48 * 60 * 60 * 1000;

type Freshness = { status: string; since?: number; until?: number };

function timestamp(value: unknown): number | undefined {
  if (typeof value !== 'string' || !/(Z|[+-]\d{2}:\d{2})$/.test(value)) return undefined;
  const time = Date.parse(value);
  return Number.isFinite(time) ? time : undefined;
}

function range(values: number[]): Pick<Freshness, 'since' | 'until'> {
  if (!values.length) return {};
  return values.reduce((r, value) => ({ since: Math.min(r.since, value), until: Math.max(r.until, value) }),
    { since: values[0], until: values[0] });
}

export function sourceFreshness(snapshot: Snapshot, now = Date.now()): { forecast: Freshness; odds: Freshness; audit: Freshness } {
  const today = localDay.format(now);
  const frozen = timestamp(snapshot.manifest.forecast_cutoff_utc);
  const forecast = frozen === undefined ? { status: 'Brak daty zamrożenia' } : {
    status: frozen > now ? 'Data zamrożenia w przyszłości' : localDay.format(frozen) === today ? 'Z dzisiaj' : 'Z wcześniejszego dnia',
    since: frozen,
  };

  const quotes = snapshot.rows.flatMap(row => row.quote ? [timestamp(row.quote.captured_at_utc)] : []);
  const quoteTimes = range(quotes.filter((value): value is number => value !== undefined));
  let oddsStatus = 'Brak zweryfikowanych zapisanych kursów';
  if (quotes.length) {
    if (quotes.some(value => value === undefined)) oddsStatus = 'Niepełne znaczniki zapisu kursów';
    else if (quoteTimes.until! > now) oddsStatus = 'Czas zapisu kursu w przyszłości';
    else if (localDay.format(quoteTimes.since) === today) oddsStatus = 'Zapisane dzisiaj';
    else if (localDay.format(quoteTimes.until) === today) oddsStatus = 'Zapisane z różnych dni, w tym dzisiaj';
    else oddsStatus = 'Zapisane we wcześniejszych dniach';
  }

  const reports = snapshot.sections.AUDIT as Record<string, { as_of_utc?: unknown } | null> | null;
  const all = ['abc', 'shadow', 'priced_abc', 'priced_shadow'].map(key => timestamp(reports?.[key]?.as_of_utc));
  const known = all.filter((value): value is number => value !== undefined);
  const auditTimes = range(known);
  const latest = timestamp(snapshot.manifest.audit_as_of_utc);
  let auditStatus = 'Brak dat audytu';
  if (known.length) {
    if (auditTimes.until! > now) auditStatus = 'Data audytu w przyszłości';
    else if (now - auditTimes.since! > auditLimit) auditStatus = 'Co najmniej jeden audyt starszy niż 48 godz.';
    else if (known.length < all.length) auditStatus = 'Niepełne daty audytów';
    else auditStatus = 'Wszystkie audyty z ostatnich 48 godz.';
  } else if (latest !== undefined) auditStatus = 'Znana tylko data graniczna pakietu';

  return { forecast, odds: { status: oddsStatus, ...quoteTimes },
    audit: { status: auditStatus, ...(known.length ? auditTimes : { since: latest }) } };
}
