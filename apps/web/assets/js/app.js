import {createAPI, describeError} from './api.js';
import {buildCSV, csvName, dateFilter, fmt, localTime, METRICS, routeFrom, sensorPresentation, sourceFor} from './data.js';
import {paintDecisions, wateringForm} from './decisions.js';
import {createPoller} from './poll.js';
import {mountSettings} from './settings.js';
import {mountTelegram} from './telegram.js';
import {activateNavigation, buildNavigation, el, hydrateIcons, mountPage, notice, setSelectors, setText, showChart, showMetrics} from './view.js';

const PAGE_SIZE = 15;
const CHART_LIMIT = 100;
const CHART_PAGES = 3;
const poller = createPoller();
const shell = el('#shell');
const root = el('#view');
const loginView = el('#login-view');
const loginForm = el('#login-form');
const loginMessage = el('#login-message');
const dialog = el('#watering-dialog');

let session = null;
let expiryTimer;
let inventoryRequest;
let exportRequest;
let page;
let intendedPage = routeFrom(location.hash);
let scope = {plant: null, device: null};
let inventory = {plants: [], devices: [], context: null};
let inventoryState = 'empty';
let metricKey = METRICS[0].key;
let hours = 24;
let filters = {};
let offset = 0;
let anchor;
let feedback = '';
let decisionOffset = 0;
let wateringSaved = false;
let snapshots = freshSnapshots();

const api = createAPI({
  base: el('meta[name="plantiq-api-base"]').content,
  token: () => session?.access_token,
  unauthorised: auth => {
    if (session?.access_token === auth) clearSession('Sesi berakhir. Silakan masuk kembali.');
  },
});

const manualWatering = wateringForm(dialog, api, record => {
  if (!session || scope.plant !== record.plant_id) return;
  wateringSaved = true;
  decisionOffset = 0;
  const previous = snapshots.watering;
  snapshots.watering = {limit: 10, offset: 0, has_more: previous?.has_more ?? false,
    items: [record, ...(previous?.items ?? []).filter(row => row.id !== record.id)].slice(0, 10),
    pending: record.verification_status === 'PENDING' ? record : null};
  render();
  reschedule();
});

function freshSnapshots() {
  return {latest: null, chart: [], chartMore: false, history: null, query: null,
    pending: true, latestFailed: false, chartFailed: false, historyFailed: false, errorText: '',
    predictions: null, watering: null, notifications: null, decisionsFailed: false};
}

function selectedPlant() {
  return inventory.plants.find(plant => plant.id === scope.plant);
}

function plantDevices() {
  return inventory.devices.filter(device => device.plant_id === scope.plant);
}

function resetExport() {
  exportRequest?.abort();
  exportRequest = undefined;
}

function resetScope() {
  offset = 0;
  anchor = undefined;
  feedback = '';
  decisionOffset = 0;
  wateringSaved = false;
  snapshots = freshSnapshots();
  resetExport();
}

function syncSelectors() {
  if (page) setSelectors(page, inventory.plants, plantDevices(), scope);
}

function renderPage() {
  poller.stop();
  manualWatering.close();
  resetExport();
  el('#scope-selectors').hidden = true;
  document.body.append(el('#scope-selectors'));
  page?.destroy();
  page?.settings?.destroy();
  page?.telegram?.destroy();
  const previousLatest = snapshots.latest;
  filters = {};
  resetScope();
  snapshots.latest = previousLatest;
  page = mountPage(root, routeFrom(location.hash));
  if (page.name === 'settings') page.settings = mountSettings(page, api, updateSettingsInventory);
  if (page.name === 'telegram') page.telegram = mountTelegram(root, api);
  activateNavigation(page.name);
  syncSelectors();
  render();
  reschedule();
}

function clearSession(message) {
  if (session) intendedPage = routeFrom(location.hash);
  session = null;
  clearTimeout(expiryTimer);
  inventoryRequest?.abort();
  poller.stop();
  resetExport();
  manualWatering.close();
  document.body.append(el('#scope-selectors'));
  for (const field of ['#plant-choice', '#device-choice']) el(field).replaceChildren();
  el('#scope-selectors').hidden = true;
  page?.destroy();
  page?.settings?.destroy();
  page?.telegram?.destroy();
  page = undefined;
  inventory = {plants: [], devices: [], context: null};
  inventoryState = 'empty';
  scope = {plant: null, device: null};
  filters = {};
  metricKey = METRICS[0].key;
  hours = 24;
  resetScope();
  root.replaceChildren();
  el('#side-device').textContent = '—';
  for (const field of ['#side-kind', '#side-state', '#side-mode', '#mode', '#crumb']) el(field).textContent = '';
  shell.hidden = true;
  loginView.hidden = false;
  loginForm.reset();
  el('#password').type = 'password';
  el('#show-password').setAttribute('aria-pressed', 'false');
  el('#show-password').textContent = 'Lihat';
  notice(loginMessage, message);
  history.replaceState(null, '', '#login');
}

async function initInventory() {
  inventoryRequest?.abort();
  inventoryRequest = new AbortController();
  const {signal} = inventoryRequest;
  inventoryState = 'loading';
  render();
  try {
    const [plants, devices, context] = await Promise.all([
      api.plants(signal), api.devices(signal), api.context(signal).catch(() => null),
    ]);
    if (!session || signal.aborted) return;
    inventory = {plants, devices, context};
    scope.plant = (plants.find(plant => plant.is_active) ?? plants[0])?.id ?? null;
    scope.device = null;
    inventoryState = 'ready';
    syncSelectors();
    render();
    reschedule();
  } catch (error) {
    if (!session || signal.aborted) return;
    inventoryState = 'failed';
    snapshots.errorText = describeError(error);
    render();
  }
}

async function getChart(plant, device, chartHours, dates, signal) {
  const end = dates.end ?? new Date().toISOString();
  const lower = new Date(Date.parse(end) - chartHours * 3600000).toISOString();
  const chartStart = dates.start && dates.start > lower ? dates.start : lower;
  if (chartStart > end) return {items: [], has_more: false};
  const rows = [];
  let has_more = false;
  for (let index = 0; index < CHART_PAGES; index++) {
    const payload = await api.history(plant, {limit: CHART_LIMIT, offset: index * CHART_LIMIT,
      start: chartStart, end, device_id: device}, signal);
    rows.push(...payload.items);
    has_more = payload.has_more;
    if (!has_more) break;
  }
  return {items: [...new Map(rows.map(row => [row.id, row])).values()], has_more};
}

async function refresh(signal) {
  const current = page;
  if (session && current?.telegram) return current.telegram.refresh(signal);
  const {plant, device} = scope;
  if (!plant || !session || !current) return;
  const wantsChart = Boolean(current.chart);
  const hasTable = Boolean(current.table);
  const decisionView = ['dashboard', 'prediction', 'watering'].includes(current.name);
  const predictionView = current.name === 'prediction';
  const historyView = current.name === 'history';
  const dates = historyView ? filters : {};
  const query = {limit: historyView ? PAGE_SIZE : 5, offset: historyView ? offset : 0,
    start: dates.start, end: dates.end ?? (historyView && offset > 0 ? anchor : new Date().toISOString()), device_id: device};
  const results = await Promise.allSettled([
    api.latest(plant, device, signal),
    wantsChart ? getChart(plant, device, hours, dates, signal) : null,
    hasTable ? api.history(plant, query, signal) : null,
    decisionView && current.name !== 'watering' ? api.predictions(plant, device, signal) : null,
    decisionView ? api.watering(plant, current.name === 'watering' ? decisionOffset : 0, signal) : null,
    decisionView && current.name !== 'watering' ? api.notifications(plant, predictionView ? decisionOffset : 0, signal) : null,
  ]);
  if (signal.aborted || !session || page !== current) return;
  const [latest, chart, table] = results;
  snapshots.pending = false;
  const denied = results.find(result => result.status === 'rejected' && [403, 404].includes(result.reason.status));
  if (denied) {
    resetExport();
    snapshots = {...freshSnapshots(), pending: false, latestFailed: true, chartFailed: true,
      historyFailed: true, errorText: describeError(denied.reason)};
    render();
    return false;
  }
  snapshots.latestFailed = latest.status === 'rejected';
  snapshots.chartFailed = chart.status === 'rejected';
  snapshots.historyFailed = table.status === 'rejected';
  const failure = results.find(result => result.status === 'rejected');
  snapshots.errorText = failure ? describeError(failure.reason) : '';
  if (!snapshots.latestFailed) snapshots.latest = latest.value;
  if (chart.status === 'fulfilled' && chart.value) {
    snapshots.chart = chart.value.items;
    snapshots.chartMore = chart.value.has_more;
  }
  if (table.status === 'fulfilled' && table.value) {
    snapshots.history = table.value;
    snapshots.query = query;
  }
  snapshots.decisionsFailed = results.slice(3).some(result => result.status === 'rejected');
  for (const [index, key] of ['predictions', 'watering', 'notifications'].entries()) {
    const result = results[index + 3];
    if (result.status === 'fulfilled' && result.value) snapshots[key] = result.value;
  }
  render();
  return !failure;
}

function reschedule() {
  poller.stop();
  if (session && page && (scope.plant || page.telegram)) {
    const seconds = inventory.context?.poll_interval_seconds;
    const interval = Number.isInteger(seconds) && seconds >= 1 && seconds <= 120 ? seconds * 1000 : 7000;
    poller.start(refresh, interval);
  }
}

function render() {
  if (!page || !session) return;
  const {latest, chart, history: table, pending, latestFailed, historyFailed, chartFailed, errorText} = snapshots;
  const state = sensorPresentation(latest, latestFailed);
  const plant = selectedPlant();
  const devices = plantDevices();
  const activeDevice = devices.find(device => device.id === scope.device) ??
    devices.find(device => device.device_identifier === state.device?.device_id) ?? (devices.length === 1 ? devices[0] : null);
  const deviceLabel = activeDevice?.device_identifier ?? (devices.length ? 'Semua perangkat' : 'Belum ada perangkat');
  const deviceKind = activeDevice ? (activeDevice.device_kind === 'VIRTUAL' ? 'Virtual ESP32' : 'ESP32 DevKit V1') : '';
  const mode = sourceFor(inventory.context, [latest?.latest_received, latest?.latest_valid, ...chart, ...(table?.items ?? [])]);
  el('#mode').textContent = mode ? 'Data ' + mode : 'Sumber belum diketahui';
  el('#side-device').textContent = deviceLabel;
  el('#side-kind').textContent = deviceKind;
  el('#side-state').textContent = state.connection;
  el('#side-state').dataset.online = String(!latestFailed && state.device?.status === 'ONLINE');
  el('#side-mode').textContent = mode ? 'Mode ' + mode : '';
  const fields = {
    plant: plant?.name ?? 'Ringkasan tanaman',
    'plant-id': String(plant?.id ?? '—'),
    identity: [plant?.species, deviceLabel, state.connection].filter(Boolean).join(' · '),
    timestamp: localTime(state.reading?.timestamp),
    connection: state.connection,
    'device-detail': deviceLabel + (deviceKind ? ' · ' + deviceKind : ''),
    quality: state.quality,
    scenario: latest?.latest_received?.scenario_id ? 'Skenario ' + latest.latest_received.scenario_id : '',
    species: plant?.species ?? '—', notes: plant?.description ?? '—',
    'device-name': activeDevice ? activeDevice.device_name + ' · ' + deviceLabel : deviceLabel,
    'device-kind': deviceKind || '—',
  };
  for (const [name, value] of Object.entries(fields)) setText(page, name, value);

  const message = el('.feed-message', root);
  const loading = inventoryState === 'loading' || (inventoryState === 'ready' && Boolean(plant) && pending);
  if (message) {
    const caption = loading ? 'Memuat data dari API…' : errorText ? errorText +
      (latest?.latest_valid || table?.items.length || chart.length ? ' Menampilkan data terakhir yang berhasil dimuat.' : '') :
      !plant && inventoryState === 'ready' ? 'Belum ada tanaman untuk akun ini.' :
      plant && !devices.length ? 'Belum ada perangkat untuk tanaman ini.' : '';
    notice(message, caption);
    message.classList.toggle('is-loading', loading);
    let retry = el('#retry-monitoring', root);
    if (errorText && !loading) {
      if (!retry) {
        retry = document.createElement('button');
        retry.id = 'retry-monitoring';
        retry.type = 'button';
        retry.className = 'button secondary small-retry';
        retry.textContent = 'Coba lagi';
        message.after(retry);
      }
    } else retry?.remove();
  }
  const metric = METRICS.find(candidate => candidate.key === metricKey);
  showMetrics(page, metricKey, state.reading, state.quality, latest?.threshold_status, latestFailed);
  page.settings?.sync(plant, devices.find(device => device.id === scope.device) ?? devices[0], latest, mode, latestFailed);
  const forecasts = snapshots.predictions;
  const forecast = page.name === 'prediction' && !snapshots.decisionsFailed &&
    forecasts?.prediction_status === 'AVAILABLE' ? forecasts.prediction : null;
  showChart(page, metric, chart, {hours, staleAfter: latest?.stale_after_seconds ?? 600, pending: loading,
    more: snapshots.chartMore, source: mode, forecast});
  if (['dashboard', 'prediction', 'watering'].includes(page.name)) {
    paintDecisions(root, {predictions: forecasts, watering: snapshots.watering, notifications: snapshots.notifications,
      loading, failed: snapshots.decisionsFailed, plant, saved: wateringSaved});
  }
  if (chartFailed && !chart.length) page.chart?.clear('Grafik tidak berhasil dimuat.');
  page.table?.(table?.items ?? [], loading && !table, historyFailed);
  if (page.name === 'history') {
    const size = table?.items.length ?? 0;
    el('#row-count').textContent = size ? fmt(size) + ' data pada halaman ini' : '';
    el('#page-label').textContent = table ? 'Halaman ' + (Math.floor(table.offset / PAGE_SIZE) + 1) : '';
    el('#prev').disabled = pending || !table || table.offset === 0;
    el('#next').disabled = pending || !table?.has_more;
    el('#export').disabled = pending || !size || Boolean(exportRequest);
    notice(el('#history-feedback'), feedback);
  }
}

async function exportCurrent() {
  if (!snapshots.query || !selectedPlant() || exportRequest) return;
  const plant = selectedPlant();
  const query = snapshots.query;
  const current = page;
  const controller = new AbortController();
  exportRequest = controller;
  feedback = '';
  render();
  try {
    const verified = await api.history(plant.id, query, controller.signal);
    if (controller.signal.aborted || current !== page || !session || !verified.items.length) {
      if (!controller.signal.aborted && session) feedback = 'Halaman ini sudah kosong. Muat ulang riwayat.';
      return;
    }
    snapshots.history = verified;
    const csv = new Blob([buildCSV(verified.items)], {type: 'text/csv;charset=utf-8'});
    const download = document.createElement('a');
    const url = URL.createObjectURL(csv);
    download.href = url;
    download.download = csvName(plant.name, query, sourceFor(inventory.context, verified.items));
    document.body.append(download);
    download.click();
    download.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    feedback = 'CSV halaman ini diunduh.';
  } catch (error) {
    if (!controller.signal.aborted && session) feedback = 'Ekspor gagal. ' + describeError(error);
  } finally {
    if (exportRequest === controller) {
      exportRequest = undefined;
      render();
    }
  }
}

function reloadHistory() {
  resetExport();
  snapshots.history = null;
  snapshots.query = null;
  snapshots.pending = true;
  feedback = '';
  render();
  reschedule();
}

function selectScope(plant, device) {
  if (page?.settings && !page.settings.canLeave()) {
    el('#plant-choice').value = String(scope.plant);
    el('#device-choice').value = String(scope.device ?? '');
    return;
  }
  page?.settings?.discard();
  manualWatering.close();
  scope = {plant, device};
  resetScope();
  syncSelectors();
  render();
  reschedule();
}

function updateSettingsInventory(collection, item) {
  inventory[collection] = inventory[collection].map(previous => previous.id === item.id ? item : previous);
  syncSelectors();
  render();
}

hydrateIcons();
buildNavigation(el('#nav'));
clearSession('');

loginForm.addEventListener('submit', async event => {
  event.preventDefault();
  const button = el('#login-submit');
  if (button.disabled) return;
  button.disabled = true;
  notice(loginMessage, 'Sedang masuk…');
  const fields = new FormData(loginForm);
  el('#password').value = '';
  try {
    session = await api.login(fields.get('username'), fields.get('password'));
    await api.me();
    loginForm.reset();
    loginView.hidden = true;
    shell.hidden = false;
    history.replaceState(null, '', '#' + intendedPage);
    expiryTimer = setTimeout(() => clearSession('Sesi berakhir. Silakan masuk kembali.'),
      Math.max(0, Date.parse(session.expires_at) - Date.now()));
    renderPage();
    root.focus({preventScroll: true});
    await initInventory();
  } catch (error) {
    session = null;
    notice(loginMessage, error.status === 401 ? 'Nama pengguna atau kata sandi salah.' : describeError(error));
  } finally {
    button.disabled = false;
  }
});

el('#show-password').addEventListener('click', event => {
  const input = el('#password');
  const visible = input.type === 'password';
  input.type = visible ? 'text' : 'password';
  event.currentTarget.setAttribute('aria-pressed', String(visible));
  event.currentTarget.textContent = visible ? 'Sembunyikan' : 'Lihat';
});

el('#logout').addEventListener('click', async () => {
  const auth = session?.access_token;
  clearSession('Sesi lokal ditutup.');
  el('#username').focus();
  if (!auth) return;
  try {
    await api.logout(auth);
    if (!session) notice(loginMessage, 'Anda telah keluar.');
  } catch (error) {
    if (!session && error.status !== 401) notice(loginMessage, 'Sesi lokal ditutup. API belum mengonfirmasi pencabutan sesi.');
  }
});

window.addEventListener('hashchange', () => {
  if (!session) {
    if (location.hash !== '#login') intendedPage = routeFrom(location.hash);
    history.replaceState(null, '', '#login');
    return;
  }
  if (page?.settings && !page.settings.canLeave()) {
    history.replaceState(null, '', '#settings');
    return;
  }
  renderPage();
  root.focus({preventScroll: true});
  window.scrollTo(0, 0);
});

window.addEventListener('pageshow', event => {
  if (event.persisted) clearSession('Silakan masuk kembali.');
});
document.addEventListener('visibilitychange', poller.visibility);
el('#plant-choice').addEventListener('change', event => selectScope(Number(event.target.value), null));
el('#device-choice').addEventListener('change', event => selectScope(scope.plant, Number(event.target.value) || null));

root.addEventListener('click', event => {
  const button = event.target.closest('button');
  if (!button || button.disabled || !session) return;
  if (button.dataset.metric) {
    metricKey = button.dataset.metric;
    render();
  } else if (button.dataset.hours) {
    hours = Number(button.dataset.hours);
    snapshots.chart = [];
    snapshots.chartMore = false;
    render();
    reschedule();
  } else if (button.id === 'next' || button.id === 'prev') {
    anchor = snapshots.query?.end;
    offset = Math.max(0, offset + (button.id === 'next' ? PAGE_SIZE : -PAGE_SIZE));
    reloadHistory();
  } else if (button.id === 'clear-filter') {
    el('#history-filter').reset();
    filters = {};
    offset = 0;
    anchor = undefined;
    reloadHistory();
  } else if (button.id === 'export') {
    exportCurrent();
  } else if (button.hasAttribute('data-open-watering')) {
    manualWatering.open(selectedPlant());
  } else if (button.dataset.decisionDirection) {
    decisionOffset = Math.max(0, decisionOffset + Number(button.dataset.decisionDirection) * 10);
    const key = page.name === 'watering' ? 'watering' : 'notifications';
    snapshots[key] = null;
    snapshots.pending = true;
    render();
    reschedule();
  } else if (button.id === 'retry-monitoring') {
    if (inventoryState === 'failed') initInventory();
    else reschedule();
  }
});

root.addEventListener('change', event => {
  if (event.target.id === 'metric-select') {
    metricKey = event.target.value;
    render();
  }
});

root.addEventListener('submit', event => {
  if (event.target.id !== 'history-filter') return;
  event.preventDefault();
  const fields = new FormData(event.target);
  try {
    filters = dateFilter(fields.get('start'), fields.get('end'));
    offset = 0;
    anchor = undefined;
    snapshots.chart = [];
    reloadHistory();
  } catch (error) {
    feedback = error.message;
    render();
  }
});
