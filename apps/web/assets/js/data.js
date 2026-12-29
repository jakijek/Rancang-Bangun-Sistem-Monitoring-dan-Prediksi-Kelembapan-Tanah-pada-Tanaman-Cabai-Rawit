export const METRICS = [
  {key: 'soil_moisture_pct', label: 'Kelembapan tanah', column: 'Tanah (%)', unit: '%', detail: 'Indeks relatif', icon: 'drop'},
  {key: 'temperature_c', label: 'Suhu udara', column: 'Suhu (°C)', unit: '°C', detail: 'SHT31-D', icon: 'temp'},
  {key: 'humidity_pct', label: 'Kelembapan udara', column: 'RH (% RH)', unit: '% RH', detail: 'SHT31-D', icon: 'humidity'},
  {key: 'light_lux', label: 'Intensitas cahaya', column: 'Cahaya (lx)', unit: 'lx', detail: 'BH1750 GY-302', icon: 'sun'},
];

export const PAGES = [
  ['dashboard', 'Ringkasan', 'dashboard'],
  ['history', 'Riwayat sensor', 'chart'],
  ['prediction', 'Prediksi AI', 'brain'],
  ['watering', 'Penyiraman', 'drop'],
  ['telegram', 'Telegram Bot', 'send'],
  ['settings', 'Pengaturan', 'settings'],
];

const indonesia = new Intl.NumberFormat('id-ID', {maximumFractionDigits: 2});
const wib = {timeZone: 'Asia/Jakarta', hourCycle: 'h23'};
const dates = new Intl.DateTimeFormat('id-ID', {...wib, dateStyle: 'medium', timeStyle: 'medium'});
const timeAxis = new Intl.DateTimeFormat('id-ID', {...wib, hour: '2-digit', minute: '2-digit', second: '2-digit'});
const dateAxis = new Intl.DateTimeFormat('id-ID', {...wib, day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit'});
const number = value => typeof value === 'number' && Number.isFinite(value);
export const fmt = value => number(value) ? indonesia.format(value) : '—';
export const localTime = value => value && Number.isFinite(new Date(value).getTime()) ? dates.format(new Date(value)) + ' WIB' : '—';
export const axisTime = (value, wide) => (wide ? dateAxis : timeAxis).format(value);

export function dateFilter(start, end) {
  function utc(value) {
    if (!value) return undefined;
    const parsed = new Date(value + '+07:00');
    if (!Number.isFinite(parsed.getTime()) ||
        new Date(parsed.getTime() + 7 * 3600000).toISOString().slice(0, value.length) !== value) {
      throw new Error('Masukkan tanggal dan waktu WIB yang valid.');
    }
    return parsed.toISOString();
  }
  const range = {start: utc(start), end: utc(end)};
  if (range.start && range.end && range.start > range.end) throw new Error('Waktu mulai harus sebelum atau sama dengan waktu akhir.');
  return range;
}

export const routeFrom = hash => PAGES.some(([id]) => '#' + id === hash) ? hash.slice(1) : 'dashboard';

export function sourceFor(context, rows = []) {
  const label = {SIMULATION: 'SIMULASI', REAL: 'REAL'}[context?.mode];
  return label && label === context.source && rows.every(row => !row || row.source === label) ? label : null;
}

const connections = {ONLINE: 'Online', OFFLINE: 'Offline', NEVER_SEEN: 'Belum terhubung', INACTIVE: 'Nonaktif'};

export function sensorPresentation(latest, failed = false) {
  const reading = latest?.latest_valid ?? null;
  const device = latest?.devices.find(item => item.device_id === latest.latest_received?.device_id)
    ?? latest?.devices.find(item => item.device_id === reading?.device_id)
    ?? (latest?.devices.length === 1 ? latest.devices[0] : null);
  const connection = device ? connections[device.status] ?? 'Status belum diketahui' :
    latest?.devices.length > 1 ? latest.devices.filter(item => item.status === 'ONLINE').length + ' perangkat online' :
    failed ? 'Status belum diketahui' : 'Belum ada perangkat';
  let quality = 'Belum ada data sensor';
  if (latest?.latest_received?.quality === 'INVALID') {
    quality = 'Pembacaan terakhir tidak valid';
    if (reading && latest.latest_valid_state.freshness === 'STALE') quality += ' · data valid stale';
  }
  else if (reading) quality = latest.latest_valid_state.freshness === 'STALE' ? 'Data terakhir · stale' : 'Pembacaan valid';
  if (failed && reading) quality += ' · pembaruan gagal';
  return {reading, device, connection: failed && device ? connection + ' (terakhir)' : connection, quality};
}

export function chartPoints(rows, key, gapSeconds = 600) {
  const sorted = rows.map(row => ({x: Date.parse(row.timestamp), value: row[key], quality: row.quality}))
    .sort((a, b) => a.x - b.x);
  const points = [];
  for (const point of sorted) {
    const previous = points.at(-1);
    if (previous && point.x - previous.x > gapSeconds * 1000) points.push({x: previous.x + 1, y: null});
    points.push({x: point.x, y: point.quality === 'VALID' && number(point.value) ? point.value : null});
  }
  return points;
}

export const CSV_FIELDS = ['timestamp', 'device_id', 'soil_adc', 'soil_moisture_pct', 'temperature_c',
  'humidity_pct', 'light_lux', 'quality', 'source'];

export function csvCell(value) {
  if (value == null) return '';
  if (number(value)) return String(value);
  let text = String(value);
  if (/^[\s\uFEFF]*[=+@\-]/u.test(text) || /^[\t\r\n]/u.test(text)) text = "'" + text;
  return '"' + text.replaceAll('"', '""') + '"';
}

export function buildCSV(rows) {
  return '\uFEFF' + [CSV_FIELDS.join(','), ...rows.map(row => CSV_FIELDS.map(key => csvCell(row[key])).join(','))].join('\r\n') + '\r\n';
}

export function csvName(plant, query, mode) {
  const slug = String(plant).normalize('NFKD').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 42) || 'tanaman';
  const start = query.start?.slice(0, 10) ?? 'awal';
  const end = query.end?.slice(0, 10) ?? 'terkini';
  return `plantiq-${slug}-${mode?.toLowerCase() ?? 'unknown'}-${start}_${end}-halaman-${Math.floor(query.offset / query.limit) + 1}.csv`;
}
