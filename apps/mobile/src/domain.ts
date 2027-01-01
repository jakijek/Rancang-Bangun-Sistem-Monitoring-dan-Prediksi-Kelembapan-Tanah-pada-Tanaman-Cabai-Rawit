import type {Metric, Notice, Reading, Source, Threshold} from './api.ts';

export const metrics: {key: Metric; title: string; unit: string; icon: 'water-outline'|'thermometer-outline'|'cloud-outline'|'sunny-outline'; limit: string; hardware: string}[] = [
  {key: 'soil_moisture_pct', title: 'Kelembapan tanah', unit: '%', icon: 'water-outline', limit: 'soil', hardware: 'Indeks relatif'},
  {key: 'temperature_c', title: 'Suhu udara', unit: '°C', icon: 'thermometer-outline', limit: 'temperature', hardware: 'Sensor udara'},
  {key: 'humidity_pct', title: 'Kelembapan udara', unit: '% RH', icon: 'cloud-outline', limit: 'humidity', hardware: 'Sensor udara'},
];
export const fmt = (value?: number | null) => typeof value === 'number' && Number.isFinite(value) ?
  new Intl.NumberFormat('id-ID', {maximumFractionDigits: 2}).format(value) : '—';
export const wib = (value?: string | null) => value && Number.isFinite(Date.parse(value)) ?
  new Intl.DateTimeFormat('id-ID', {timeZone: 'Asia/Jakarta', day: 'numeric', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit'}).format(new Date(value)) + ' WIB' : '—';
export const verification: Record<string, string> = {
  PENDING: 'Menunggu verifikasi sensor', VERIFIED_RECOVERED: 'Kelembapan pulih setelah penyiraman',
  VERIFIED_STILL_LOW: 'Kelembapan atau prediksi masih rendah',
};
export const thresholdLabels: Record<string, string> = {
  ABOVE_THRESHOLD: 'Di atas ambang', AT_OR_BELOW_THRESHOLD: 'Pada atau di bawah ambang',
  BELOW_MINIMUM: 'Di bawah minimum', ABOVE_MAXIMUM: 'Di atas maksimum', WITHIN_RANGE: 'Dalam rentang',
  DISABLED: 'Batas nonaktif', UNKNOWN: 'Status belum diketahui',
};

export function chartPoints(rows: Reading[], metric: Metric) {
  return [...rows].filter(row => Number.isFinite(Date.parse(row.timestamp)))
    .sort((a, b) => Date.parse(a.timestamp) - Date.parse(b.timestamp))
    .map(row => ({time: Date.parse(row.timestamp), timestamp: row.timestamp,
      value: row.quality === 'VALID' && Number.isFinite(row[metric]) ? row[metric] : null}));
}

const columns = ['timestamp', 'device_id', 'soil_adc', 'soil_moisture_pct', 'temperature_c',
  'humidity_pct', 'quality', 'source'] as const;
export function csv(rows: Reading[]): string {
  function cell(value: string | number | null) {
    if (value === null) return '';
    if (typeof value === 'number') return Number.isFinite(value) ? String(value) : '';
    const safe = /^[\s\uFEFF]*[=+@\-]|^[\t\r\n]/u.test(value) ? "'" + value : value;
    return '"' + safe.replaceAll('"', '""') + '"';
  }
  return '\uFEFF' + [columns.join(','), ...rows.map(row => columns.map(column => cell(row[column])).join(','))].join('\r\n') + '\r\n';
}

export function pushReference(data: unknown): {eventId: number; source: Source} | null {
  if (!data || typeof data !== 'object') return null;
  const ref = data as {eventId?: unknown; source?: unknown};
  return typeof ref.eventId === 'number' && Number.isSafeInteger(ref.eventId) && ref.eventId > 0 &&
    (ref.source === 'SIMULASI' || ref.source === 'REAL') ? {eventId: ref.eventId, source: ref.source} : null;
}

export function destination(event: Notice): 'Device' | 'Watering' | 'Prediksi' | 'Beranda' {
  if (event.parameter === 'device') return 'Device';
  if (event.event_type.startsWith('WATERING_') || (event.event_type === 'RECOVERY' && event.parameter === 'soil')) return 'Watering';
  return event.event_type === 'EARLY_WARNING' ? 'Prediksi' : 'Beranda';
}

export function telegramLink(value: string): string | null {
  return /^https:\/\/t\.me\/[A-Za-z][A-Za-z0-9_]{3,31}\?start=[A-Za-z0-9_-]{1,64}$/.test(value) ? value : null;
}

export function thresholdDraft(input: Threshold, draft: Record<string, string>, flags: Record<string, boolean>): Threshold {
  function parse(name: string, lower: number, upper: number, precision: number) {
    const value = draft[name]?.trim().replace(',', '.');
    if (!value || !/^-?\d+(\.\d+)?$/.test(value)) throw new Error('Masukkan angka pada setiap ambang.');
    const number = Number(value);
    if (!Number.isFinite(number) || number < lower || number > upper ||
      Math.abs(number * precision - Math.round(number * precision)) > 1e-8) {
      throw new Error('Salah satu ambang di luar batas atau presisi yang diizinkan.');
    }
    return number;
  }
  function range(name: string, suffix: string, lower: number, upper: number, precision: number) {
    const minimum = parse(`${name}_min_${suffix}`, lower, upper, precision);
    const maximum = parse(`${name}_max_${suffix}`, lower, upper, precision);
    if (minimum >= maximum) throw new Error('Setiap minimum harus lebih kecil dari maksimum.');
    return {minimum, maximum, enabled: flags[name]};
  }
  const temperature = range('temperature', 'c', -20, 80, 10);
  const humidity = range('humidity', 'pct', 0, 100, 10);
  return {
    config_version: input.config_version, soil_min_pct: parse('soil_min_pct', 1, 99, 1),
    temperature_min_c: temperature.minimum, temperature_max_c: temperature.maximum,
    temperature_enabled: temperature.enabled,
    humidity_min_pct: humidity.minimum, humidity_max_pct: humidity.maximum, humidity_enabled: humidity.enabled,
  };
}
