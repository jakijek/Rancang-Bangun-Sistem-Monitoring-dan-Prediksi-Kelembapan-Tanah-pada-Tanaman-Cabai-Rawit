import {describeError} from './api.js';
import {METRICS, localTime} from './data.js';
import {el, icon, notice, setText} from './view.js';

const ranges = [
  ['temperature', 'c', METRICS[1], -20, 80, '.1'],
  ['humidity', 'pct', METRICS[2], 0, 100, '.1'],
  ['light', 'lux', METRICS[3], 0, 65535, '1'],
];
const connections = {ONLINE: 'Online', OFFLINE: 'Offline', NEVER_SEEN: 'Belum terhubung', INACTIVE: 'Nonaktif'};

function buildRanges(host) {
  for (const [key, suffix, metric, min, max, step] of ranges) {
    const section = document.createElement('section');
    section.className = 'sensor-range';
    // The structure contains no API data.
    const heading = document.createElement('div');
    heading.className = 'sensor-range-heading';
    const title = document.createElement('h2');
    title.className = 'sensor-range-name';
    title.append(icon(metric.icon), metric.label);
    const toggle = document.createElement('label');
    toggle.className = 'range-enable';
    const checkbox = document.createElement('input');
    Object.assign(checkbox, {type: 'checkbox', name: key + '_enabled'});
    toggle.append(checkbox, 'Aktif');
    heading.append(title, toggle);
    const inputs = document.createElement('div');
    inputs.className = 'range-inputs';
    section.append(heading, inputs);
    for (const [bound, labelText] of [['min', 'Minimum'], ['max', 'Maksimum']]) {
      const name = [key, bound, suffix].join('_');
      const field = document.createElement('div');
      field.className = 'field';
      const label = document.createElement('label');
      label.htmlFor = name;
      label.textContent = labelText + ' (' + metric.unit + ')';
      const input = document.createElement('input');
      Object.assign(input, {id: name, name, type: 'number', min, max, step, required: true});
      field.append(label, input);
      inputs.append(field);
    }
    host.append(section);
  }
}

function bindForm(form, onChange) {
  const inputs = [...form.querySelectorAll('input')];
  const feedback = el('[data-feedback]', form);
  const errors = new Map();
  for (const input of inputs) {
    const error = document.createElement('p');
    error.className = 'field-error';
    error.id = input.name + '-error';
    input.after(error);
    input.setAttribute('aria-describedby', error.id);
    errors.set(input.name, error);
  }
  let original;
  function draft() {
    return Object.fromEntries(inputs.map(input => [input.name, input.type === 'checkbox' ? input.checked :
      input.type === 'number' ? input.valueAsNumber : input.value.trim()]));
  }
  function dirty() {
    return Boolean(original && inputs.some(input => input.type === 'number' ?
      input.valueAsNumber !== original[input.name] :
      (input.type === 'checkbox' ? input.checked : input.value.trim()) !== original[input.name]));
  }
  function fieldError(input, text) {
    errors.get(input.name).textContent = text;
    if (text) input.setAttribute('aria-invalid', 'true');
    else input.removeAttribute('aria-invalid');
  }
  function check() {
    const values = draft();
    let valid = true;
    for (const input of inputs) {
      const value = values[input.name];
      const minimum = values[input.name.replace('_max_', '_min_')];
      let message = '';
      if (input.type === 'number') {
        if (!Number.isFinite(value)) message = 'Masukkan angka.';
        else if (input.validity.stepMismatch || value < Number(input.min) || value > Number(input.max)) {
          message = 'Gunakan nilai ' + input.min + '–' + input.max + ' dengan kelipatan ' + input.step + '.';
        } else if (input.name.includes('_max_') && minimum >= value) message = 'Maksimum harus lebih besar dari minimum.';
      } else if (input.type === 'text' && (!value || value.length > 100)) message = 'Masukkan nama 1–100 karakter.';
      fieldError(input, message);
      valid &&= !message;
    }
    return valid;
  }
  form.addEventListener('input', () => onChange(check()));
  return {form, draft, dirty, check, feedback, fieldError,
    set(source) {
      original = source ? Object.fromEntries(inputs.map(input => [input.name, source[input.name]])) : null;
      for (const input of inputs) {
        if (input.type === 'checkbox') input.checked = Boolean(original?.[input.name]);
        else input.value = original?.[input.name] ?? '';
        fieldError(input, '');
      }
    },
  };
}

export function mountSettings(page, api, updateInventory) {
  const host = page.root;
  const reset = el('#reset-thresholds', host);
  const reload = el('#reload-thresholds', host);
  const dialog = el('#threshold-reset-dialog');
  const lifetime = new AbortController();
  const {signal} = lifetime;
  buildRanges(el('#range-fields', host));
  const threshold = bindForm(el('#threshold-settings', host), enable);
  const plantForm = bindForm(el('#plant-settings', host), enable);
  const deviceForm = bindForm(el('#device-settings', host), enable);
  const forms = [threshold, plantForm, deviceForm];
  let plant, device, config, loading, saving, conflict, scopeRequest;

  function enable() {
    for (const form of forms) {
      const available = form === threshold ? config && plant?.is_active : form === plantForm ? plant?.is_active : device?.is_active;
      el('fieldset', form.form).disabled = !available || Boolean(saving);
      el('[type="submit"]', form.form).disabled = !available || Boolean(saving) ||
        (form === threshold && (conflict || loading)) || !form.dirty() ||
        Boolean(form.form.querySelector('[aria-invalid="true"]'));
    }
    reset.disabled = !config || Boolean(loading || saving || conflict);
    reload.disabled = Boolean(loading || saving);
    window.removeEventListener('beforeunload', beforeUnload);
    if (dirty()) window.addEventListener('beforeunload', beforeUnload);
  }

  function dirty() {
    return forms.some(form => form.dirty());
  }

  function beforeUnload(event) {
    event.preventDefault();
    event.returnValue = '';
  }

  function message(form, content, success = false) {
    form.feedback.dataset.success = String(success);
    notice(form.feedback, content);
  }

  async function load(manual = false) {
    if (!plant || loading || saving) return;
    loading = true;
    reload.hidden = true;
    if (manual || !config) message(threshold, 'Memuat pengaturan…');
    enable();
    const originalPlant = plant.id;
    const requestSignal = scopeRequest.signal;
    try {
      const received = await api.thresholds(originalPlant, requestSignal);
      if (requestSignal.aborted) return;
      if (!manual && threshold.dirty()) return;
      config = received;
      threshold.set(config);
      conflict = false;
      message(threshold, '');
    } catch (error) {
      if (requestSignal.aborted) return;
      message(threshold, describeError(error));
      reload.hidden = false;
    } finally {
      if (!requestSignal.aborted) {
        loading = false;
        enable();
      }
    }
  }

  function sync(nextPlant, nextDevice, latest, mode, failed) {
    const plantChanged = plant?.id !== nextPlant?.id;
    const deviceChanged = plantChanged || device?.id !== nextDevice?.id;
    plant = nextPlant;
    device = nextDevice;
    if (plant && (plantChanged || !scopeRequest)) {
      scopeRequest?.abort();
      scopeRequest = new AbortController();
      loading = saving = conflict = false;
      config = null;
      threshold.set(null);
      plantForm.set(plant);
      message(plantForm, '');
      load();
    } else if (config && latest?.threshold_config_version > config.config_version && !threshold.dirty() && !conflict) {
      load();
    }
    if (deviceChanged) {
      deviceForm.set(device);
      message(deviceForm, '');
    }
    const state = latest?.devices.find(item => item.device_id === device?.device_identifier);
    const fields = {
      'settings-device-id': device?.device_identifier,
      'settings-device-kind': device?.device_kind,
      'settings-device-plant': device ? plant?.name : null,
      'settings-device-active': device ? (device.is_active ? 'Aktif' : 'Nonaktif') : null,
      'settings-device-connection': state ? connections[state.status] + (failed ? ' (terakhir)' : '') : null,
      'settings-device-seen': localTime(state?.last_seen_at ?? device?.last_seen_at),
      'settings-device-valid': localTime(state?.last_valid_at),
      'settings-device-mode': device ? mode : null,
    };
    for (const [name, value] of Object.entries(fields)) setText(page, name, value ?? '—');
    enable();
  }

  async function save(form, action, apply) {
    if (saving || !plant || signal.aborted) return;
    saving = true;
    const requestSignal = scopeRequest.signal;
    message(form, 'Menyimpan…');
    enable();
    try {
      const received = await action(requestSignal);
      if (signal.aborted || requestSignal.aborted) return;
      form.set(received);
      apply(received);
      message(form, 'Pengaturan tersimpan.', true);
    } catch (error) {
      if (signal.aborted || requestSignal.aborted) return;
      if (form === threshold && error.code === 'THRESHOLD_VERSION_CONFLICT') {
        conflict = true;
        reload.hidden = false;
        message(form, 'Pengaturan sudah diperbarui dari sesi lain. Muat versi terbaru sebelum menyimpan kembali.');
      } else {
        for (const name of error.fields ?? []) {
          const input = form.form.elements.namedItem(name);
          if (input?.id) form.fieldError(input, 'Nilai ditolak oleh server. Periksa batas dan format.');
        }
        message(form, 'Gagal menyimpan. ' + describeError(error));
      }
    } finally {
      if (!signal.aborted && !requestSignal.aborted) {
        saving = false;
        enable();
      }
    }
  }

  function submit(form, action, apply) {
    form.form.addEventListener('submit', event => {
      event.preventDefault();
      if (el('[type="submit"]', form.form).disabled || !form.check() || !form.dirty()) return;
      save(form, requestSignal => action(form.draft(), requestSignal), apply);
    });
  }

  submit(threshold, (values, sig) => api.saveThresholds(plant.id, {...values, expected_version: config.config_version}, sig),
    value => { config = value; });
  submit(plantForm, ({name}, sig) => api.renamePlant(plant.id, name, sig), value => updateInventory('plants', value));
  submit(deviceForm, ({device_name}, sig) => api.renameDevice(device.id, device_name, sig), value => updateInventory('devices', value));
  reload.addEventListener('click', () => {
    if (!threshold.dirty() || window.confirm('Ganti draf dengan pengaturan terbaru dari server?')) load(true);
  });
  reset.addEventListener('click', () => {
    dialog.returnValue = '';
    dialog.showModal();
  });
  dialog.addEventListener('close', () => {
    if (dialog.returnValue !== 'reset' || reset.disabled) return;
    save(threshold, sig => api.resetThresholds(plant.id, {expected_version: config.config_version}, sig),
      value => { config = value; });
  }, {signal});

  enable();
  return {sync, canLeave: () => !saving && (!dirty() || window.confirm('Buang perubahan yang belum disimpan?')),
    discard() {
      threshold.set(config);
      plantForm.set(plant);
      deviceForm.set(device);
    },
    destroy() {
      lifetime.abort();
      scopeRequest?.abort();
      if (dialog.open) dialog.close();
      window.removeEventListener('beforeunload', beforeUnload);
    },
  };
}
