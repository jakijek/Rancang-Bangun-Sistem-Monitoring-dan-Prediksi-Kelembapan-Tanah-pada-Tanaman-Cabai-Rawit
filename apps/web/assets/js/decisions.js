import {describeError} from './api.js';
import {fmt, localTime, dateFilter} from './data.js';
import {notice} from './view.js';

const verificationLabels = {
  PENDING: 'Menunggu pembacaan sensor terbaru',
  VERIFIED_RECOVERED: 'Kelembapan pulih setelah penyiraman',
  VERIFIED_STILL_LOW: 'Kelembapan atau prediksi masih rendah. Periksa tanaman kembali.',
};
const alertLabels = {
  EARLY_WARNING: 'Bersiap untuk penyiraman',
  LOW_MOISTURE: 'Periksa tanah sekarang',
  BELOW_MINIMUM: 'di bawah batas',
  ABOVE_MAXIMUM: 'di atas batas',
};
const parameterLabels = {soil: 'Kelembapan tanah', temperature: 'Suhu udara', humidity: 'Kelembapan udara', light: 'Cahaya'};

function item(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function text(root, selector, content) {
  const node = root.querySelector(selector);
  if (node && node.textContent !== content) node.textContent = content;
}

function renderPager(root, key, data) {
  const pager = root.querySelector('[data-decision-pager="' + key + '"]');
  if (!pager) return;
  pager.hidden = !data || (!data.offset && !data.has_more);
  for (const button of pager.querySelectorAll('button')) {
    button.disabled = !data || (button.dataset.decisionDirection === '1' ? !data.has_more : !data.offset);
  }
  if (data) text(pager, '[data-decision-page]', 'Halaman ' + (Math.floor(data.offset / data.limit) + 1));
}

export function paintDecisions(root, {predictions, watering, notifications, loading, failed, plant, saved}) {
  const panel = root.querySelector('.pred-card');
  const forecast = predictions?.prediction;
  const state = predictions?.recommendation;
  const available = !failed && predictions?.prediction_status === 'AVAILABLE' && Number.isFinite(forecast?.predicted_soil_moisture_pct);
  if (panel) {
    text(panel, '.pred-big', available ? fmt(forecast.predicted_soil_moisture_pct) + '%' : '—');
    text(panel, '.pred-time', available ? 'Perkiraan ' + localTime(forecast.target_timestamp) : 'Perkiraan kelembapan tanah');
    text(panel, '.pred-detail', state?.reading_timestamp ?
      'Saat ini ' + (Number.isFinite(state.current) ? fmt(state.current) + '%' : '—') +
        ' · Ambang ' + fmt(state.minimum) + '% · ' + localTime(state.reading_timestamp) :
      'Belum ada pembacaan untuk prediksi.');
    const model = available ? 'Prediction Simulator · ' + forecast.source :
      predictions?.unavailable_reason === 'REAL_MODEL_UNAVAILABLE' ? 'Model REAL belum tersedia' : 'Prediksi belum tersedia';
    text(panel, '[data-prediction-model]', failed ? 'Pembaruan prediksi gagal' : model);
    text(panel, '[data-recommendation]', failed ? 'Rekomendasi belum dapat diperbarui' :
      state?.message ?? (loading ? 'Memuat rekomendasi…' : 'Kondisi belum dapat dinilai'));
    text(panel, '[data-recommendation-detail]', failed ? '' : state?.detail ?? '');
    const gauge = panel.querySelector('meter');
    gauge.hidden = !available;
    if (available) gauge.value = forecast.predicted_soil_moisture_pct;
  }

  const verification = watering?.pending ?? watering?.items?.[0];
  for (const node of root.querySelectorAll('[data-verification]')) {
    const message = verificationLabels[verification?.verification_status] ?? '';
    const value = (saved && verification?.verification_status === 'PENDING' ? 'Penyiraman tercatat. ' : '') + message;
    if (node.textContent !== value) node.textContent = value;
  }
  for (const button of root.querySelectorAll('[data-open-watering]')) {
    button.disabled = !plant?.is_active || !watering || Boolean(watering.pending);
    button.title = watering?.pending ? verificationLabels.PENDING : '';
  }

  const active = notifications?.active_alerts ?? [];
  for (const list of root.querySelectorAll('[data-active-alerts]')) {
    list.hidden = !active.length;
    list.replaceChildren(...active.map(alert => item('li', alert.parameter === 'soil' ?
      'Peringatan aktif · ' + (alertLabels[alert.severity] ?? 'Kelembapan tanah') :
      (parameterLabels[alert.parameter] ?? '') + ' ' + (alertLabels[alert.severity] ?? ''))));
  }

  const eventList = root.querySelector('[data-notification-history]');
  if (eventList) {
    const rows = notifications?.items ?? [];
    eventList.replaceChildren(...rows.map(row => {
      const li = item('li', row.message);
      const time = item('time', localTime(row.created_at) + ' · ' + row.source);
      time.dateTime = row.created_at;
      li.append(time);
      return li;
    }));
    notice(root.querySelector('[data-events-empty]'), rows.length ? '' :
      loading ? 'Memuat notifikasi…' : failed ? 'Riwayat notifikasi gagal dimuat.' : 'Belum ada notifikasi.');
    renderPager(root, 'notifications', notifications);
  }

  const table = root.querySelector('[data-watering-history]');
  if (table) {
    const rows = watering?.items ?? [];
    table.replaceChildren(...rows.map(row => {
      const tr = document.createElement('tr');
      tr.dataset.wateringId = row.id;
      tr.append(...[localTime(row.occurred_at), fmt(row.volume_ml), row.note ?? '—',
        verificationLabels[row.verification_status] ?? '—', [row.source, row.recorded_via].filter(Boolean).join(' · ')]
        .map(value => item('td', value)));
      return tr;
    }));
    if (!rows.length) {
      const cell = table.insertRow().insertCell();
      cell.colSpan = 5;
      cell.textContent = loading ? 'Memuat riwayat…' : failed ? 'Riwayat gagal dimuat.' : 'Belum ada catatan penyiraman.';
    }
    renderPager(root, 'watering', watering);
  }
}

export function wateringForm(dialog, api, onSaved) {
  const form = dialog.querySelector('form');
  const feedback = form.querySelector('#watering-feedback');
  const submit = form.querySelector('[type="submit"]');
  const cancel = form.querySelector('#cancel-watering');
  let plant, request, draftKey, draftBody;

  function busy(active) {
    form.querySelector('fieldset').disabled = active;
    submit.disabled = active;
    cancel.disabled = active;
  }
  function close() {
    request?.abort();
    request = null;
    draftBody = draftKey = null;
    busy(false);
    if (dialog.open) dialog.close();
  }
  cancel.addEventListener('click', close);
  dialog.addEventListener('cancel', event => {
    if (request) event.preventDefault();
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!plant || request || !form.reportValidity()) return;
    const volume = form.querySelector('#volume');
    let occurred_at;
    try {
      occurred_at = dateFilter(form.querySelector('#watering-time').value).start;
      if (occurred_at && Date.parse(occurred_at) > Date.now()) throw new Error('Waktu siram harus sekarang atau lebih awal.');
    } catch (error) {
      notice(feedback, error.message);
      return;
    }
    const data = {occurred_at, volume_ml: volume.value ? volume.valueAsNumber : null,
      note: form.querySelector('#note').value.trim() || null};
    const serialized = JSON.stringify(data);
    if (serialized !== draftBody) {
      draftKey = crypto.randomUUID();
      draftBody = serialized;
    }
    request = new AbortController();
    const {signal} = request;
    busy(true);
    notice(feedback, 'Menyimpan catatan…');
    try {
      const record = await api.recordWatering(plant.id, {...data, idempotency_key: draftKey}, signal);
      if (signal.aborted) return;
      onSaved(record);
      close();
    } catch (error) {
      if (signal.aborted) return;
      notice(feedback, error.code === 'WATERING_PENDING' ? 'Tanaman sudah memiliki catatan yang menunggu verifikasi.' :
        'Catatan gagal disimpan. ' + describeError(error));
    } finally {
      if (!signal.aborted) {
        request = null;
        busy(false);
      }
    }
  });
  return {open(selected) {
    if (!selected || dialog.open) return;
    plant = selected;
    form.reset();
    notice(feedback, '');
    text(dialog, '#watering-plant', selected.name);
    dialog.showModal();
  }, close};
}
