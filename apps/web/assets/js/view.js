import {METRICS, PAGES, fmt, localTime} from './data.js';
import {createChart} from './chart.js';

export const el = (selector, root = document) => root.querySelector(selector);
const ns = 'http://www.w3.org/2000/svg';

export function icon(name) {
  const svg = document.createElementNS(ns, 'svg');
  const use = document.createElementNS(ns, 'use');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  use.setAttribute('href', 'assets/icons/plantiq.svg#' + name);
  svg.append(use);
  return svg;
}

export function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach(node => node.replaceChildren(icon(node.dataset.icon)));
}

function element(tag, text, css) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (css) node.className = css;
  return node;
}

export function notice(node, text) {
  node.hidden = !text;
  if (node.textContent !== text) node.textContent = text || '';
}

export function buildNavigation(nav) {
  nav.replaceChildren(...PAGES.map(([page, label, symbol]) => {
    const link = element('a');
    link.href = '#' + page;
    link.dataset.page = page;
    link.title = label;
    link.setAttribute('aria-label', label);
    link.append(icon(symbol), element('span', label));
    return link;
  }));
}

export function activateNavigation(page) {
  document.querySelectorAll('#nav a').forEach(link => {
    const active = link.dataset.page === page;
    link.classList.toggle('active', active);
    if (active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  el('#crumb').textContent = 'Monitoring / ' + PAGES.find(([id]) => page === id)[1];
}

function populateMetrics(root) {
  const container = el('.metrics', root);
  if (!container) return [];
  return METRICS.map(metric => {
    const button = element('button', null, 'metric');
    button.type = 'button';
    button.dataset.metric = metric.key;
    const heading = element('span', null, 'metric-top');
    heading.append(element('span', metric.label), icon(metric.icon));
    const value = element('div', null, 'value');
    const number = element('span', '—');
    value.append(number, ' ', element('small', metric.unit));
    const quality = element('div', null, 'delta');
    const limit = element('span', null, 'metric-limit');
    button.append(heading, value, element('div', metric.detail, 'source'), quality, limit);
    container.append(button);
    return {button, metric, number, quality, limit};
  });
}

function buildTable(container) {
  if (!container) return null;
  const wrapper = element('div', null, 'tablewrap');
  wrapper.tabIndex = 0;
  wrapper.setAttribute('role', 'region');
  wrapper.setAttribute('aria-label', 'Tabel pembacaan sensor. Geser untuk melihat semua kolom.');
  const table = element('table');
  const header = table.createTHead().insertRow();
  for (const title of ['Waktu (WIB)', ...METRICS.map(metric => metric.column), 'Sumber / kualitas']) {
    const cell = element('th', title);
    cell.scope = 'col';
    header.append(cell);
  }
  const tbody = table.createTBody();
  wrapper.append(table);
  container.append(wrapper);
  let signature = '';
  return (rows, pending, failed) => {
    const key = JSON.stringify([rows, pending, failed]);
    if (key === signature) return;
    signature = key;
    if (rows.length === 0) {
      const tr = element('tr');
      const td = element('td', pending ? 'Memuat pembacaan…' :
        failed ? 'Riwayat tidak berhasil dimuat.' : 'Belum ada pembacaan pada rentang ini.', 'empty-row');
      td.colSpan = 6;
      tr.append(td);
      tbody.replaceChildren(tr);
      return;
    }
    tbody.replaceChildren(...rows.map(row => {
      const tr = element('tr');
      tr.dataset.readingId = row.id;
      tr.append(element('td', localTime(row.timestamp)),
        ...METRICS.map(metric => element('td', fmt(row[metric.key]))),
        element('td', (row.source === 'SIMULASI' ? 'SIMULASI' : row.source === 'REAL' ? 'REAL' : 'Sumber tidak diketahui') +
          (row.quality === 'INVALID' ? ' · Tidak valid' : ''), 'source-cell'));
      return tr;
    }));
  };
}

function clone(id, destination) {
  destination.append(el('#' + id).content.cloneNode(true));
}

export function mountPage(root, name) {
  root.replaceChildren();
  clone(name + '-template', root);
  const chartSlot = el('.chart-slot', root);
  const predictionSlot = el('.prediction-slot', root);
  let chartRoot;
  let chart;
  if (chartSlot) {
    clone('chart-template', chartSlot);
    chartRoot = el('.chart-card', chartSlot);
    chart = createChart(chartRoot);
    if (name === 'history') {
      el('.chart-parameter', chartRoot).hidden = false;
      el('#metric-select', chartRoot).replaceChildren(...METRICS.map(metric => new Option(metric.label, metric.key)));
    }
  }
  if (predictionSlot) clone('prediction-panel-template', predictionSlot);
  const metrics = populateMetrics(root);
  const table = buildTable(el('.table-slot', root));
  hydrateIcons(root);
  const slots = new Map();
  root.querySelectorAll('[data-text]').forEach(node => {
    const key = node.dataset.text;
    slots.set(key, [...(slots.get(key) ?? []), node]);
  });

  return {root, slots, metrics, table, chart, chartRoot, name, destroy: () => chart?.destroy()};
}

export function setText(page, field, value) {
  for (const node of page.slots.get(field) ?? []) {
    if (node.textContent !== value) node.textContent = value;
  }
}

const statusKeys = {soil_moisture_pct: 'soil', temperature_c: 'temperature', humidity_pct: 'humidity', light_lux: 'light'};
const statusLabels = {
  ABOVE_THRESHOLD: 'Di atas ambang', AT_OR_BELOW_THRESHOLD: 'Mencapai atau di bawah ambang',
  BELOW_MINIMUM: 'Di bawah minimum', WITHIN_RANGE: 'Dalam rentang', ABOVE_MAXIMUM: 'Di atas maksimum',
  DISABLED: 'Batas nonaktif', UNKNOWN: 'Status belum diketahui',
};

export function showMetrics(page, active, reading, quality, thresholds, failed) {
  for (const slot of page.metrics) {
    const selected = slot.metric.key === active;
    slot.button.classList.toggle('selected', selected);
    slot.button.setAttribute('aria-pressed', String(selected));
    slot.number.textContent = fmt(reading?.[slot.metric.key]);
    slot.quality.textContent = quality;
    const limit = thresholds?.[statusKeys[slot.metric.key]];
    if (limit && Number.isFinite(limit.minimum)) {
      const range = fmt(limit.minimum) + (Number.isFinite(limit.maximum) ? '–' + fmt(limit.maximum) : '');
      const status = failed ? 'Status terakhir tidak dapat diperbarui' : statusLabels[limit.status] ?? statusLabels.UNKNOWN;
      slot.limit.textContent = range + ' ' + slot.metric.unit + ' · ' + status;
    } else slot.limit.textContent = '';
  }
}

export function showChart(page, metric, rows, options) {
  if (!page.chart) return;
  el('[data-chart="title"]', page.chartRoot).textContent = metric.label;
  el('[data-chart="description"]', page.chartRoot).textContent =
    'Riwayat pembacaan (' + metric.unit + ') · ' + fmt(rows.length) + (options.more ? '+ sampel' : ' sampel');
  el('[data-chart="legend"]', page.chartRoot).textContent =
    (options.source ? 'Pembacaan ' + options.source : 'Pembacaan sensor') +
      (options.forecast && metric.key === 'soil_moisture_pct' ? ' · ▲ Prediksi +30 menit ' + options.forecast.source : '');
  for (const button of page.chartRoot.querySelectorAll('[data-hours]')) {
    const active = Number(button.dataset.hours) === options.hours;
    button.classList.toggle('active', active);
    button.setAttribute('aria-pressed', String(active));
  }
  const select = el('#metric-select', page.chartRoot);
  if (select.value !== metric.key) select.value = metric.key;
  page.chart.render(rows, metric, options);
}

export function setSelectors(page, plants, devices, scope) {
  const slot = el('.scope-slot', page.root);
  if (!slot) return;
  const panel = el('#scope-selectors');
  slot.append(panel);
  const plantField = el('#plant-choice');
  plantField.replaceChildren(...plants.map(plant => new Option(plant.name, String(plant.id))));
  plantField.value = String(scope.plant ?? '');
  el('#plants-choice').hidden = plants.length < 2;
  const deviceField = el('#device-choice');
  deviceField.replaceChildren(new Option('Semua perangkat', ''),
    ...devices.map(device => new Option(device.device_name, String(device.id))));
  deviceField.value = String(scope.device ?? '');
  el('#devices-choice').hidden = devices.length < 2;
  panel.hidden = plants.length < 2 && devices.length < 2;
}
