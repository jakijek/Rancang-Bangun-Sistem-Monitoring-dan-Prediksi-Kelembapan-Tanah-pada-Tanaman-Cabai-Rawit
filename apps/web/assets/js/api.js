export class ApiError extends Error {
  constructor(kind, status = 0) {
    super(kind);
    this.kind = kind;
    this.status = status;
  }
}

export function describeError(error) {
  if (error.status === 401) return 'Sesi berakhir. Silakan masuk kembali.';
  if (error.status === 403 || error.status === 404) return 'Data tidak tersedia atau akses ditolak.';
  if (error.status === 422) return 'Permintaan tidak valid. Periksa pilihan atau rentang waktu.';
  if (error.status === 429) return 'Terlalu banyak permintaan. Coba lagi beberapa saat.';
  if (error.kind === 'network' || error.kind === 'timeout') return 'Koneksi ke API terganggu. Coba lagi.';
  if (error.kind === 'schema') return 'Respons API tidak dapat dibaca.';
  return 'API belum dapat memuat data. Coba lagi.';
}

function check(condition) {
  if (!condition) throw new ApiError('schema');
}

const id = value => Number.isSafeInteger(value) && value > 0;
const date = value => typeof value === 'string' && Number.isFinite(Date.parse(value));
const labels = row => row && typeof row.device_id === 'string';

function reading(row) {
  check(labels(row) && id(row.id) && id(row.plant_id) && date(row.timestamp) && date(row.received_at) &&
    typeof row.sample_id === 'string' && ['VALID', 'INVALID'].includes(row.quality) &&
    ['soil_moisture_pct', 'temperature_c', 'humidity_pct', 'light_lux', 'soil_adc'].every(
      field => row[field] == null || Number.isFinite(row[field])
    ));
  return row;
}

function list(rows, predicate) {
  check(Array.isArray(rows) && rows.every(predicate));
  return rows;
}

export function createAPI({base, token, unauthorised, timeout = 8000, transport = fetch}) {
  if (!/^\/[a-z0-9/_-]+$/i.test(base) || base.includes('//')) throw new ApiError('config');
  base = base.replace(/\/$/, '');

  async function request(path, {signal, body, auth = token(), method = 'GET'} = {}) {
    const timer = AbortSignal.timeout(timeout);
    const requestSignal = signal ? AbortSignal.any([signal, timer]) : timer;
    const headers = {Accept: 'application/json'};
    if (auth) headers.Authorization = 'Bearer ' + auth;
    if (body) headers['Content-Type'] = 'application/json';
    try {
      const response = await transport(base + path, {
        headers, method, body: body ? JSON.stringify(body) : undefined, signal: requestSignal,
        cache: 'no-store', redirect: 'error',
      });
      if (response.status === 401 && auth && !signal?.aborted) unauthorised(auth);
      if (!response.ok) {
        const error = new ApiError('http', response.status);
        const body = [409, 422].includes(response.status) ? await response.json().catch(() => null) : null;
        error.code = body?.error?.code;
        error.fields = Array.isArray(body?.error?.details) ? body.error.details.map(item => item?.field) : [];
        throw error;
      }
      if (response.status === 204) return null;
      return await response.json();
    } catch (error) {
      if (error instanceof ApiError || signal?.aborted) throw error;
      if (timer.aborted) throw new ApiError('timeout');
      throw new ApiError(error instanceof SyntaxError ? 'schema' : 'network');
    }
  }

  const plantPath = plant => '/plants/' + encodeURIComponent(plant);
  const queryString = query => '?' + new URLSearchParams(Object.entries(query).filter(([, value]) => value != null));

  return {
    async login(username, password) {
      const session = await request('/auth/login', {method: 'POST', body: {username, password}, auth: null});
      check(session && typeof session.access_token === 'string' && session.access_token.length > 0 &&
        session.token_type === 'bearer' && date(session.expires_at));
      return session;
    },
    logout: auth => request('/auth/logout', {method: 'POST', auth}),
    async me(signal) {
      const person = await request('/auth/me', {signal});
      check(person && id(person.id) && person.is_active === true);
      return person;
    },
    context: signal => request('/monitoring/context', {signal}),
    async plants(signal) {
      return list(await request('/plants', {signal}), row => row && id(row.id) && typeof row.name === 'string');
    },
    async devices(signal) {
      return list(await request('/devices', {signal}), row => row && id(row.id) && id(row.plant_id) &&
        typeof row.device_identifier === 'string' && typeof row.device_name === 'string');
    },
    async thresholds(plant, signal) {
      const config = await request(plantPath(plant) + '/thresholds', {signal});
      check(config?.plant_id === plant && id(config.config_version) &&
        ['soil_min_pct', 'temperature_min_c', 'temperature_max_c', 'humidity_min_pct', 'humidity_max_pct',
          'light_min_lux', 'light_max_lux'].every(field => Number.isFinite(config[field])) &&
        ['temperature_enabled', 'humidity_enabled', 'light_enabled'].every(field => typeof config[field] === 'boolean'));
      return config;
    },
    saveThresholds: (plant, body, signal) => request(plantPath(plant) + '/thresholds', {method: 'PUT', body, signal}),
    resetThresholds: (plant, body, signal) => request(plantPath(plant) + '/thresholds/reset', {method: 'POST', body, signal}),
    renamePlant: (plant, name, signal) => request(plantPath(plant), {method: 'PATCH', body: {name}, signal}),
    renameDevice: (device, device_name, signal) => request('/devices/' + encodeURIComponent(device),
      {method: 'PATCH', body: {device_name}, signal}),
    predictions: (plant, device, signal) => request(plantPath(plant) + '/predictions' + queryString({limit: 1, device_id: device}), {signal}),
    watering: (plant, offset, signal) => request(plantPath(plant) + '/watering' + queryString({limit: 10, offset}), {signal}),
    notifications: (plant, offset, signal) => request(plantPath(plant) + '/notifications' + queryString({limit: 10, offset}), {signal}),
    recordWatering: (plant, body, signal) => request(plantPath(plant) + '/watering', {method: 'POST', body, signal}),
    telegramStatus: signal => request('/telegram/status', {signal}),
    telegramPair: signal => request('/telegram/link/request', {method: 'POST', signal}),
    telegramCancel: signal => request('/telegram/link/request', {method: 'DELETE', signal}),
    telegramUnlink: signal => request('/telegram/binding', {method: 'DELETE', signal}),
    telegramPreference: (body, signal) => request('/telegram/preferences', {method: 'PATCH', body, signal}),
    telegramTest: signal => request('/telegram/test-message', {method: 'POST', signal}),
    telegramDeliveries: signal => request('/telegram/deliveries?limit=10', {signal}),
    async latest(plant, device, signal) {
      const payload = await request(plantPath(plant) + '/latest' + queryString({device_id: device}), {signal});
      check(payload && payload.latest_received_state && payload.latest_valid_state &&
        Array.isArray(payload.devices) && payload.devices.every(labels) && Number.isFinite(payload.stale_after_seconds));
      if (payload.latest_received !== null) reading(payload.latest_received);
      if (payload.latest_valid !== null) {
        reading(payload.latest_valid);
        check(payload.latest_valid.quality === 'VALID');
      }
      return payload;
    },
    async history(plant, query, signal) {
      const payload = await request(plantPath(plant) + '/readings' + queryString(query), {signal});
      check(payload && Array.isArray(payload.items) && typeof payload.has_more === 'boolean' &&
        payload.limit === query.limit && payload.offset === query.offset && payload.items.length <= query.limit);
      payload.items.forEach(reading);
      return payload;
    },
  };
}
