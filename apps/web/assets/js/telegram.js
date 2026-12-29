import {describeError} from './api.js';
import {localTime} from './data.js';
import {el, notice} from './view.js';

const deliveryText = {
  PENDING: 'Menunggu pengiriman', CLAIMED: 'Sedang dikirim', RETRY: 'Menunggu percobaan ulang',
  FAILED: 'Pengiriman gagal', UNCERTAIN: 'Hasil pengiriman tidak dapat dipastikan', DISABLED: 'Pengiriman dibatalkan',
};

export function mountTelegram(root, api) {
  const find = selector => el(selector, root);
  const lifetime = new AbortController();
  const {signal} = lifetime;
  const pair = find('#tg-pair-dialog');
  const confirm = find('#tg-unlink-dialog');
  const feedback = find('[data-tg-feedback]');
  let status = null;
  let pairing = null;
  let busy = false;
  let loadFailed = false;
  let revision = 0;
  let testDelivery = null;

  function put(selector, text) {
    const node = find(selector);
    if (node.textContent !== text) node.textContent = text;
  }

  function clearPairing() {
    pairing = null;
    if (pair.open) pair.close();
    find('#tg-code').value = '';
    find('#tg-deep-link').removeAttribute('href');
    find('#tg-deep-link').hidden = true;
  }

  function render() {
    const linked = status?.linked && !loadFailed;
    const state = loadFailed ? 'Status tidak dapat dimuat' : !status ? 'Memuat' :
      status.linked ? 'Terhubung' : status.has_binding ? 'Penghubungan perlu diperbarui' :
      !status.configured ? 'Belum dikonfigurasi' : status.pending_expires_at ? 'Menunggu penghubungan' : 'Belum terhubung';
    put('[data-tg-state]', state);
    find('.telegram-flag').classList.toggle('off', !linked);
    put('[data-tg-transport]', status?.transport === 'mock' ? 'Transport mock · uji lokal' : 'Telegram Bot');
    put('[data-tg-preview]', linked ? 'Gunakan /help di chat pribadi untuk melihat perintah.' :
      status?.configured && !loadFailed ? 'Hubungkan akun untuk membuka akses ke perintah bot.' : state);
    put('[data-tg-account]', linked ?
      [status.account?.username && '@' + status.account.username, 'Terhubung ' + localTime(status.account?.linked_at)]
        .filter(Boolean).join(' · ') : '');
    const locked = busy || loadFailed || !status;
    find('#tg-link').hidden = Boolean(status?.has_binding);
    find('#tg-link').disabled = locked || !status?.configured || !status?.polling_enabled;
    find('#tg-cancel').hidden = !status?.pending_expires_at || Boolean(status?.has_binding);
    find('#tg-cancel').disabled = locked;
    find('#tg-unlink').hidden = !status?.has_binding;
    find('#tg-unlink').disabled = locked;
    find('#tg-preferences').hidden = !linked;
    find('#tg-preferences').disabled = locked || !linked;
    find('#tg-simulation-option').hidden = status?.mode !== 'SIMULATION';
    if (!busy) {
      find('#tg-enabled').checked = Boolean(status?.notifications_enabled);
      find('#tg-simulation').checked = Boolean(status?.simulation_opt_in);
    }
    find('#tg-test').disabled = locked || !linked || !status?.delivery_enabled ||
      (status?.mode === 'SIMULATION' && (!status.simulation_opt_in || !status.simulation_delivery_allowed));
    find('#tg-refresh').hidden = !loadFailed;
    const delivery = testDelivery ?? status?.last_delivery;
    const outcome = delivery?.status === 'DELIVERED' ?
      (delivery.transport === 'mock' ? 'Uji mock berhasil. Tidak ada pesan Telegram live.' : 'Telegram mengonfirmasi pengiriman.') :
      deliveryText[delivery?.status];
    const notes = linked ? [status.notifications_enabled ? 'Notifikasi aktif' : 'Notifikasi dinonaktifkan',
      outcome, status.last_success ? 'Berhasil terakhir ' + localTime(status.last_success.at) +
        (status.last_success.transport === 'mock' ? ' · mock' : '') : ''].filter(Boolean) : [];
    put('[data-tg-delivery]', notes.join(' · '));
  }

  async function refresh(pollSignal) {
    if (signal.aborted || busy) return;
    const epoch = revision;
    const operation = pollSignal ? AbortSignal.any([signal, pollSignal]) : signal;
    try {
      const next = await api.telegramStatus(operation);
      if (operation.aborted || epoch !== revision) return;
      status = next;
      loadFailed = false;
      if (status.linked || !status.pending_expires_at) clearPairing();
      if (testDelivery && ['PENDING', 'CLAIMED', 'RETRY'].includes(testDelivery.status)) {
        const page = await api.telegramDeliveries(operation);
        if (!operation.aborted && epoch === revision) testDelivery = page.items.find(row => row.id === testDelivery.id) ?? testDelivery;
      }
      return true;
    } catch (error) {
      if (operation.aborted || epoch !== revision) return;
      loadFailed = true;
      notice(feedback, describeError(error));
      return false;
    } finally {
      if (!operation.aborted && epoch === revision) render();
    }
  }

  async function mutate(action, apply) {
    if (busy || signal.aborted) return;
    busy = true;
    revision++;
    render();
    notice(feedback, 'Sedang memproses…');
    try {
      const value = await action(signal);
      if (signal.aborted) return;
      apply(value);
      notice(feedback, '');
    } catch (error) {
      if (!signal.aborted) notice(feedback, error.code === 'TELEGRAM_TEST_CHAT_REQUIRED' ?
        'Chat ini belum ditetapkan sebagai chat uji pada server.' : describeError(error));
    } finally {
      if (!signal.aborted) {
        busy = false;
        render();
        await refresh();
      }
    }
  }

  function tick() {
    const expiry = pairing?.expires_at ?? status?.pending_expires_at;
    if (!expiry) return;
    const seconds = Math.max(0, Math.ceil((Date.parse(expiry) - Date.now()) / 1000));
    put('[data-tg-expiry]', 'Berlaku ' + Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0'));
    if (seconds === 0 && pairing) {
      clearPairing();
      notice(feedback, 'Kode kedaluwarsa. Buat kode baru untuk melanjutkan.');
    }
  }

  find('#tg-link').addEventListener('click', () => {
    if (pairing) {
      pair.showModal();
      return;
    }
    mutate(api.telegramPair, value => {
      pairing = value;
      find('#tg-code').value = '/start ' + value.code;
      if (value.deep_link?.startsWith('https://t.me/')) {
        find('#tg-deep-link').href = value.deep_link;
        find('#tg-deep-link').hidden = false;
      }
      tick();
      pair.showModal();
    });
  });
  find('#tg-copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(find('#tg-code').value);
      notice(find('#tg-copy-feedback'), 'Perintah disalin.');
    } catch {
      find('#tg-code').select();
      notice(find('#tg-copy-feedback'), 'Salin perintah yang dipilih.');
    }
  });
  find('#tg-close-pair').addEventListener('click', () => pair.close());
  find('#tg-cancel').addEventListener('click', () => mutate(api.telegramCancel, clearPairing));
  find('#tg-unlink').addEventListener('click', () => { confirm.returnValue = ''; confirm.showModal(); });
  confirm.addEventListener('close', () => {
    if (confirm.returnValue === 'unlink') mutate(api.telegramUnlink, () => { testDelivery = null; });
  });
  find('#tg-test').addEventListener('click', () => mutate(api.telegramTest, value => { testDelivery = value; }));
  function onPreference(selector, key) {
    find(selector).addEventListener('change', event => {
      const enabled = event.target.checked;
      mutate(sig => api.telegramPreference({[key]: enabled}, sig), value => { status = value; });
    });
  }
  onPreference('#tg-enabled', 'notifications_enabled');
  onPreference('#tg-simulation', 'simulation_opt_in');
  find('#tg-refresh').addEventListener('click', () => refresh());
  const timer = setInterval(tick, 1000);
  render();
  return {refresh, destroy() {
    lifetime.abort();
    clearInterval(timer);
    clearPairing();
    if (confirm.open) confirm.close();
  }};
}
