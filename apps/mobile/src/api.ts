export type Source = 'SIMULASI' | 'REAL';
export type Plant = {id: number; name: string; species: string; is_active: boolean};
export type Account = {id: number; display_name: string; username: string};
export type Session = {access_token: string; expires_at: string};
export type Metric = 'soil_moisture_pct' | 'temperature_c' | 'humidity_pct';
export type Reading = Record<Metric, number | null> & {
  id: number; timestamp: string; received_at: string; source: Source; quality: 'VALID' | 'INVALID';
  device_id: string; soil_adc: number | null;
};
export type DeviceState = {device_id: string; status: string; last_seen_at: string | null; last_valid_at: string | null};
export type Device = {id: number; device_name: string; device_identifier: string; plant_id: number; device_kind: string; is_active: boolean};
export type Latest = {
  latest_valid: Reading | null; latest_received: Reading | null; devices: DeviceState[];
  latest_valid_state: {freshness: string}; threshold_status: Record<string, {status: string}>;
};
export type ForecastEntry = {id: number; source: Source; source_timestamp: string; target_timestamp: string;
  generated_at: string; model_provider: string; provider_version: string; predicted_soil_moisture_pct: number | null;
  forecast_horizon_minutes: number};
export type Prediction = Page<ForecastEntry> & {
  source: Source; prediction_status: string; unavailable_reason?: string | null; prediction: ForecastEntry | null;
  recommendation: {status: string; message: string; detail: string | null; current: number | null; minimum: number};
};
export type Watering = {id: number; occurred_at: string; recorded_via: string; source: Source;
  verification_status: string; volume_ml: number | null; note: string | null};
export type Page<T> = {items: T[]; offset: number; limit: number; has_more: boolean};
export type WateringPage = Page<Watering> & {pending: Watering | null};
export type Threshold = {config_version: number; soil_min_pct: number; temperature_min_c: number;
  temperature_max_c: number; temperature_enabled: boolean; humidity_min_pct: number; humidity_max_pct: number;
  humidity_enabled: boolean};
export type Notice = {id: number; plant_id: number; episode_id: number | null; message: string; created_at: string;
  event_type: string; parameter: string; source: Source; read: boolean; active: boolean; current_value: number | null};
export type Telegram = {configured: boolean; polling_enabled: boolean; linked: boolean; has_binding: boolean;
  account: {username: string | null; linked_at: string} | null; transport: string; pending_expires_at: string | null;
  notifications_enabled: boolean; simulation_opt_in: boolean; delivery_enabled: boolean; simulation_delivery_allowed: boolean;
  last_delivery: {status: string; transport: string; last_error: string | null} | null};

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string) {
    super(code);
    this.status = status;
    this.code = code;
  }
}

export function explain(error: unknown): string {
  if (!(error instanceof ApiError)) return 'Tindakan gagal. Coba lagi.';
  switch (error.status) {
    case 0: return error.code === 'TIMEOUT' ? 'Waktu koneksi habis.' : 'Backend tidak dapat dijangkau.';
    case 401: return 'Sesi berakhir atau kredensial tidak valid.';
    case 404: return 'Data tidak ditemukan atau akses ditolak.';
    case 409: return error.code === 'WATERING_PENDING' ? 'Pencatatan sebelumnya masih menunggu verifikasi.' :
      error.code === 'THRESHOLD_VERSION_CONFLICT' ? 'Ambang berubah pada perangkat lain. Tinjau pengaturan terbaru.' :
      'Tindakan belum tersedia atau data telah berubah.';
    case 422: return 'Periksa kembali nilai yang dimasukkan.';
    case 429: return 'Terlalu banyak percobaan. Tunggu sebelum mengulang.';
    default: return 'Backend tidak dapat menyelesaikan permintaan.';
  }
}

export function baseUrl(value: string | undefined, local: boolean): string {
  const url = new URL(value || (local ? 'http://10.0.2.2:8000' : 'invalid:'));
  const privateHost = /^(10\.\d+\.\d+\.\d+|127\.0\.0\.1|localhost|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)$/.test(url.hostname);
  if (url.username || url.password || url.search || url.hash || url.pathname !== '/' ||
      !(url.protocol === 'https:' || (local && url.protocol === 'http:' && privateHost))) {
    throw new Error('Atur EXPO_PUBLIC_API_BASE_URL ke origin HTTPS atau origin lokal pada build dev.');
  }
  return url.origin;
}

export type Api = ReturnType<typeof client>;
export function client(origin: string, token?: string, onExpired?: () => void) {
  return async function request<T>(path: string, init: {method?: string; body?: unknown; signal?: AbortSignal} = {}): Promise<T> {
    const controller = new AbortController();
    const cancel = () => controller.abort();
    init.signal?.addEventListener('abort', cancel, {once: true});
    if (init.signal?.aborted) cancel();
    const timer = setTimeout(cancel, 10000);
    try {
      const headers: Record<string, string> = {Accept: 'application/json'};
      if (token) headers.Authorization = `Bearer ${token}`;
      if (init.body !== undefined) headers['Content-Type'] = 'application/json';
      const response = await fetch(origin + '/api/v1' + path, {
        method: init.method ?? 'GET', headers, signal: controller.signal, redirect: 'error',
        body: init.body === undefined ? undefined : JSON.stringify(init.body),
      });
      if (response.status === 204) return undefined as T;
      const result = await response.json().catch(() => null);
      if (!response.ok) {
        if (token && response.status === 401) onExpired?.();
        throw new ApiError(response.status, result?.error?.code ?? 'BAD_RESPONSE');
      }
      if (result === null || typeof result !== 'object') throw new ApiError(502, 'BAD_RESPONSE');
      return result as T;
    } catch (error) {
      if (error instanceof ApiError || init.signal?.aborted) throw error;
      throw new ApiError(0, controller.signal.aborted ? 'TIMEOUT' : 'NETWORK');
    } finally {
      clearTimeout(timer);
      init.signal?.removeEventListener('abort', cancel);
    }
  };
}

export const plantUrl = (plant: number, part: string) => `/plants/${plant}/${part}`;
