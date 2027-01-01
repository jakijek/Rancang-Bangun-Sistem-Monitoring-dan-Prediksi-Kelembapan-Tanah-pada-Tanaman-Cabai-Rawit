import React, {useEffect, useRef, useState} from 'react';
import {Alert, Linking, Switch, Text, View} from 'react-native';
import {setStringAsync} from 'expo-clipboard';
import {useQueryClient} from '@tanstack/react-query';
import {ApiError, explain, plantUrl, type Device, type Latest, type Page as ApiPage, type Telegram, type Threshold} from './api';
import {telegramLink, thresholdDraft, wib} from './domain';
import {PushSettings} from './notifications';
import {useAuth, useScope} from './state';
import {Action, Field, Page, PlantChoice, Problem, styles, useAccountQuery, usePlantQuery, Waiting} from './ui';

type Pair = {code: string; expires_at: string; deep_link: string | null};
type Delivery = {id: number; status: string; transport: 'mock' | 'live'; last_error: string | null};
const deliveryLabels: Record<string, string> = {QUEUED: 'Dalam antrean', PENDING: 'Dalam antrean', RETRY: 'Menunggu percobaan ulang',
  CLAIMED: 'Diproses', DELIVERED: 'Terkirim', MOCK_SENT: 'Selesai di mock', MOCK_DELIVERED: 'Selesai di mock', FAILED: 'Gagal',
  TERMINAL_FAILURE: 'Gagal permanen', UNCERTAIN: 'Hasil belum diketahui', SUPPRESSED: 'Diblokir oleh preferensi'};

export function Bot() {
  const {api} = useAuth();
  const {source} = useScope();
  const status = useAccountQuery<Telegram>('/telegram/status');
  const deliveries = useAccountQuery<ApiPage<Delivery>>('/telegram/deliveries?limit=5');
  const [pair, setPair] = useState<Pair>();
  const [clock, setClock] = useState(Date.now);
  const [expected, setExpected] = useState<Delivery>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const lock = useRef(false);
  const current = status.data;
  const expires = pair?.expires_at ?? current?.pending_expires_at;
  const remaining = expires ? Math.max(0, Math.ceil((Date.parse(expires) - clock) / 1000)) : 0;
  const result = deliveries.data?.items.find(row => row.id === expected?.id) ?? expected ?? current?.last_delivery;
  useEffect(() => {
    if (!expires || current?.linked) return;
    const timer = setInterval(() => setClock(Date.now()), 1000);
    return () => clearInterval(timer);
  }, [expires, current?.linked]);
  useEffect(() => {if (current?.linked) setPair(undefined);}, [current?.linked]);

  async function change(action: () => Promise<void>) {
    if (lock.current) return;
    lock.current = true; setBusy(true); setMessage('');
    try {await action(); await Promise.all([status.refetch(), deliveries.refetch()]);}
    catch (error) {setMessage(explain(error));}
    finally {lock.current = false; setBusy(false);}
  }
  function update(body: {notifications_enabled?: boolean; simulation_opt_in?: boolean}) {
    void change(async () => {await api!('/telegram/preferences', {method: 'PATCH', body}); setMessage('Preferensi Telegram tersimpan.');});
  }
  const deepLink = pair?.deep_link && telegramLink(pair.deep_link);
  return <Page refresh={() => {void status.refetch(); void deliveries.refetch();}} loading={status.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Bot Telegram</Text>
    {source && <Text style={styles.badge}>{source}</Text>}
    <Problem error={status.error ?? deliveries.error} retry={() => {void status.refetch(); void deliveries.refetch();}}/>
    {status.isLoading && <Waiting/>}
    {current && <View style={styles.card}>
      <Text accessibilityRole="header" style={styles.heading}>{current.linked ? 'Telegram terhubung' :
        current.has_binding ? 'Binding tersimpan, bot belum siap' : 'Hubungkan akun Telegram'}</Text>
      <Text style={styles.badge}>{current.transport === 'mock' ? 'MOCK' : 'LIVE'}</Text>
      <Text style={styles.muted}>{current.configured ? 'Bot dikonfigurasi' : 'Bot belum dikonfigurasi'} · polling {current.polling_enabled ? 'aktif' : 'nonaktif'}</Text>
      {current.account && <Text style={styles.text}>{current.account.username ? '@' + current.account.username + ' · ' : ''}
        {wib(current.account.linked_at)}</Text>}
      {!current.has_binding && <>
        <Text style={styles.text}>Gunakan kode sekali pakai di chat pribadi bot PlantIQ.</Text>
        {remaining > 0 && <Text style={styles.muted}>Kode aktif selama {remaining} detik</Text>}
        {remaining > 0 && pair && <>
          <Text style={styles.value} selectable>{pair.code}</Text>
          <View style={styles.wrap}>
            <Action secondary label="Salin kode" icon="copy-outline" onPress={() => {
              void setStringAsync(pair.code).then(() => setMessage('Kode tersalin.')).catch(() => setMessage('Kode tidak dapat disalin.'));
            }}/>
            {deepLink && <Action label="Buka Telegram" icon="paper-plane-outline" onPress={() => {
              void Linking.openURL(deepLink).catch(() => setMessage('Telegram tidak dapat dibuka. Gunakan kode di chat bot.'));
            }}/>}
          </View>
        </>}
        <View style={styles.wrap}>
          <Action label={remaining ? 'Buat kode baru' : 'Buat kode'} disabled={busy || !current.configured}
            onPress={() => void change(async () => {setPair(await api!<Pair>('/telegram/link/request', {method: 'POST'})); setClock(Date.now());})}/>
          {remaining > 0 && <Action secondary label="Batalkan kode" disabled={busy} onPress={() => void change(async () => {
            await api!('/telegram/link/request', {method: 'DELETE'}); setPair(undefined);
          })}/>}
        </View>
      </>}
      {current.has_binding && <>
        <View style={styles.row}><Text style={[styles.text, styles.grow]}>Notifikasi Telegram</Text>
          <Switch accessibilityLabel="Notifikasi Telegram" disabled={busy || !current.linked} value={current.notifications_enabled}
            onValueChange={value => update({notifications_enabled: value})}/></View>
        {source === 'SIMULASI' && <View style={styles.row}><Text style={[styles.text, styles.grow]}>Izinkan Telegram SIMULASI</Text>
          <Switch accessibilityLabel="Izinkan Telegram SIMULASI" disabled={busy || !current.linked} value={current.simulation_opt_in}
            onValueChange={value => update({simulation_opt_in: value})}/></View>}
        {source === 'SIMULASI' && !current.simulation_delivery_allowed && <Text style={styles.muted}>Backend memblokir pengiriman SIMULASI.</Text>}
        <View style={styles.wrap}>
          <Action label="Kirim pesan uji" disabled={busy || !current.linked || !current.delivery_enabled ||
            (source === 'SIMULASI' && (!current.simulation_delivery_allowed || !current.simulation_opt_in))}
          onPress={() => void change(async () => {
            setExpected(await api!<Delivery>('/telegram/test-message', {method: 'POST'})); setMessage('Permintaan uji diterima backend.');
          })}/>
          <Action secondary label="Putuskan akun" disabled={busy} onPress={() => Alert.alert('Putuskan Telegram?', 'Ikatan akun akan dihapus dari backend.', [
            {text: 'Batal', style: 'cancel'}, {text: 'Putuskan', style: 'destructive', onPress: () => void change(async () => {
              await api!('/telegram/binding', {method: 'DELETE'}); setPair(undefined); setExpected(undefined);
            })},
          ])}/>
        </View>
      </>}
      {result && <Text style={styles.muted}>{result.transport.toUpperCase()} · {deliveryLabels[result.status] ?? result.status}
        {result.last_error ? ' · ' + result.last_error : ''}</Text>}
      {!!message && <Text accessibilityLiveRegion="polite" style={styles.muted}>{message}</Text>}
    </View>}
  </Page>;
}

const thresholdGroups = [
  {key: 'temperature', suffix: 'c', label: 'Suhu udara (°C)'},
  {key: 'humidity', suffix: 'pct', label: 'Kelembapan udara (% RH)'},
] as const;
function ThresholdForm() {
  const {api} = useAuth();
  const {plant} = useScope();
  const query = useQueryClient();
  const threshold = usePlantQuery<Threshold>('thresholds');
  const [baseline, setBaseline] = useState<Threshold>();
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [flags, setFlags] = useState<Record<string, boolean>>({});
  const [dirty, setDirty] = useState(false);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [conflict, setConflict] = useState(false);
  const lock = useRef(false);
  function load(value: Threshold) {
    setBaseline(value);
    setDraft(Object.fromEntries(Object.entries(value).filter(([, field]) => typeof field === 'number').map(([key, field]) => [key, String(field)])));
    setFlags(Object.fromEntries(thresholdGroups.map(group => [group.key, value[`${group.key}_enabled`]])));
    setDirty(false); setConflict(false);
  }
  useEffect(() => {if (threshold.data && !dirty) load(threshold.data);}, [threshold.data, dirty]);
  function field(key: string, label: string) {
    return <Field label={label} keyboardType="numbers-and-punctuation" value={draft[key] ?? ''} editable={!busy} maxLength={10}
      onChangeText={value => {setDirty(true); setDraft(old => ({...old, [key]: value}));}}/>;
  }
  async function save(reset: boolean) {
    if (!api || !plant || !baseline || lock.current || conflict) return;
    lock.current = true; setBusy(true); setMessage('');
    try {
      const expected_version = baseline.config_version;
      let body: object = {expected_version};
      if (!reset) {
        const {config_version: _, ...values} = thresholdDraft(baseline, draft, flags);
        body = {...values, expected_version};
      }
      const value = await api<Threshold>(plantUrl(plant.id, reset ? 'thresholds/reset' : 'thresholds'),
        {method: reset ? 'POST' : 'PUT', body});
      await threshold.refetch();
      load(value);
      await query.invalidateQueries({queryKey: ['plant']});
      setMessage(reset ? 'Ambang demo dipulihkan.' : 'Ambang tersimpan.');
    } catch (error) {
      if (error instanceof ApiError && error.status === 409) {setConflict(true); await threshold.refetch();}
      setMessage(error instanceof ApiError ? explain(error) : error instanceof Error ? error.message : explain(error));
    } finally {lock.current = false; setBusy(false);}
  }
  const stale = baseline && threshold.data && baseline.config_version !== threshold.data.config_version;
  return <View style={styles.card}>
    <Text accessibilityRole="header" style={styles.heading}>Ambang Lingkungan</Text>
    <Text style={styles.muted}>Nilai bawaan adalah konfigurasi demo.</Text>
    <Problem error={threshold.error} retry={() => void threshold.refetch()}/>
    {threshold.isLoading && <Waiting/>}
    {baseline && <>
      <Text style={styles.muted}>Versi {baseline.config_version}</Text>
      {field('soil_min_pct', 'Minimum kelembapan tanah (%)')}
      {thresholdGroups.map(group => <View key={group.key} style={{gap: 8}}>
        <View style={styles.row}><Text style={[styles.text, styles.grow]}>{group.label}</Text>
          <Switch accessibilityLabel={'Ambang ' + group.label} value={flags[group.key]} disabled={busy}
            onValueChange={value => {setDirty(true); setFlags(old => ({...old, [group.key]: value}));}}/></View>
        {field(`${group.key}_min_${group.suffix}`, 'Minimum ' + group.label)}
        {field(`${group.key}_max_${group.suffix}`, 'Maksimum ' + group.label)}
      </View>)}
      {(stale || conflict) && <View style={{gap: 7}}><Text accessibilityRole="alert" style={styles.error}>Ambang server berubah. Muat versi terbaru dan tinjau perubahan.</Text>
        <Action secondary label="Muat ambang terbaru" disabled={busy} onPress={() => Alert.alert('Muat pengaturan terbaru?',
          'Perubahan yang sedang diedit akan diganti dengan nilai backend.', [{text: 'Batal', style: 'cancel'},
            {text: 'Muat', onPress: () => {void threshold.refetch().then(result => {if (result.data) load(result.data);});}}])}/>
      </View>}
      <View style={styles.wrap}><Action label={busy ? 'Menyimpan…' : 'Simpan ambang'} disabled={busy || !dirty || !!stale || conflict || !!threshold.error}
        onPress={() => void save(false)}/>
        <Action secondary label="Pulihkan bawaan" disabled={busy || !!stale || conflict || !!threshold.error}
          onPress={() => Alert.alert('Pulihkan ambang bawaan?', 'Semua ambang tanaman ini akan memakai nilai demo.', [
            {text: 'Batal', style: 'cancel'}, {text: 'Pulihkan', onPress: () => void save(true)},
          ])}/>
      </View>
    </>}
    {!!message && <Text accessibilityLiveRegion="polite" style={styles.muted}>{message}</Text>}
  </View>;
}

type Preferences = {android_push_enabled: boolean; telegram_enabled: boolean};
function PlantNotifications() {
  const {api} = useAuth();
  const {plant} = useScope();
  const preferences = usePlantQuery<{delivery_preferences: Preferences}>('notifications?limit=1');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const value = preferences.data?.delivery_preferences;
  async function save(channel: keyof Preferences, enabled: boolean) {
    if (!api || !plant || !value || busy) return;
    setBusy(true); setMessage('');
    try {
      await api(plantUrl(plant.id, 'notifications/preferences'), {method: 'PUT', body: {...value, [channel]: enabled}});
      await preferences.refetch();
    } catch (error) {setMessage(explain(error));}
    finally {setBusy(false);}
  }
  return <View style={styles.card}>
    <Text accessibilityRole="header" style={styles.heading}>Pengiriman untuk {plant?.name}</Text>
    <Problem error={preferences.error} retry={() => void preferences.refetch()}/>
    {value ? <>
      <View style={styles.row}><Text style={[styles.text, styles.grow]}>Android push tanaman</Text>
        <Switch accessibilityLabel="Android push tanaman" disabled={busy || !!preferences.error} value={value.android_push_enabled}
          onValueChange={enabled => void save('android_push_enabled', enabled)}/></View>
      <View style={styles.row}><Text style={[styles.text, styles.grow]}>Telegram tanaman</Text>
        <Switch accessibilityLabel="Telegram tanaman" disabled={busy || !!preferences.error} value={value.telegram_enabled}
          onValueChange={enabled => void save('telegram_enabled', enabled)}/></View>
    </> : preferences.isLoading ? <Waiting/> : null}
    {!!message && <Text accessibilityRole="alert" style={styles.error}>{message}</Text>}
  </View>;
}

export function Devices() {
  const {api} = useAuth();
  const {plant, source} = useScope();
  const devices = useAccountQuery<Device[]>('/devices');
  const latest = usePlantQuery<Latest>('latest');
  const [target, setTarget] = useState<number>();
  const [name, setName] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  async function save(id: number) {
    if (!api || busy || !name.trim()) return;
    setBusy(true); setMessage('');
    try {await api('/devices/' + id, {method: 'PATCH', body: {device_name: name.trim()}}); await devices.refetch(); setTarget(undefined);}
    catch (error) {setMessage(explain(error));}
    finally {setBusy(false);}
  }
  const rows = devices.data?.filter(device => device.plant_id === plant?.id) ?? [];
  return <Page refresh={() => {void devices.refetch(); if (plant) void latest.refetch();}} loading={devices.isRefetching || latest.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Perangkat</Text><PlantChoice/>
    <Problem error={devices.error ?? latest.error} retry={() => {void devices.refetch(); void latest.refetch();}}/>
    {devices.isLoading && <Waiting/>}
    {!!plant && !devices.isLoading && !devices.error && !rows.length && <Text style={styles.muted}>Belum ada perangkat pada tanaman ini.</Text>}
    {rows.map(device => {
      const state = latest.data?.devices.find(item => item.device_id === device.device_identifier);
      return <View key={device.id} style={styles.card}>
        <Text style={styles.heading}>{device.device_name}</Text>
        <Text style={styles.text}>{device.device_identifier}</Text>
        <Text style={styles.badge}>{source} · {source === 'SIMULASI' ? 'Virtual ESP32' : device.device_kind}</Text>
        <Text style={styles.muted}>{!device.is_active ? 'Nonaktif' : latest.error ? 'Status belum diketahui' :
          state?.status === 'ONLINE' ? 'Terhubung' : state?.status === 'OFFLINE' ? 'Offline' : 'Belum terhubung'}</Text>
        <Text style={styles.muted}>Terlihat terakhir {wib(state?.last_seen_at)}</Text>
        <Text style={styles.muted}>Pengukuran valid terakhir {wib(state?.last_valid_at)}</Text>
        {target === device.id ? <>
          <Field label="Nama perangkat" value={name} onChangeText={setName} editable={!busy} maxLength={100}/>
          <View style={styles.wrap}><Action secondary label="Batal" onPress={() => setTarget(undefined)} disabled={busy}/>
            <Action label="Simpan nama" onPress={() => void save(device.id)} disabled={busy || !name.trim()}/></View>
        </> : <Action secondary label="Ubah nama" disabled={busy || !device.is_active} onPress={() => {
          setTarget(device.id); setName(device.device_name); setMessage('');
        }}/>}
      </View>;
    })}
    {!!message && <Text accessibilityRole="alert" style={styles.error}>{message}</Text>}
  </Page>;
}

export function Settings({devices, bot, inbox}: {devices: () => void; bot: () => void; inbox: () => void}) {
  const {account, logout, busy} = useAuth();
  const {plant, source, refresh} = useScope();
  const query = useQueryClient();
  return <Page refresh={() => {refresh(); void query.invalidateQueries({queryKey: ['plant']}); void query.invalidateQueries({queryKey: ['installation']});}}>
    <Text accessibilityRole="header" style={styles.title}>Setelan</Text><PlantChoice/>
    <View style={styles.card}>
      <Text accessibilityRole="header" style={styles.heading}>Akun</Text>
      <Text style={styles.text}>{account?.display_name}</Text>
      <Text style={styles.muted}>{account?.username}</Text>
      <Action secondary label="Keluar" icon="log-out-outline" disabled={busy} onPress={() => Alert.alert('Keluar dari PlantIQ?',
        'Sesi dan akses push instalasi ini akan dicabut.', [{text: 'Batal', style: 'cancel'},
          {text: 'Keluar', style: 'destructive', onPress: () => void logout()}])}/>
    </View>
    {plant && <ThresholdForm key={'threshold-' + plant.id}/>}
    <View style={styles.card}><Text accessibilityRole="header" style={styles.heading}>Perangkat</Text>
      <Action secondary label="Lihat perangkat" icon="hardware-chip-outline" onPress={devices}/></View>
    <PushSettings/>
    {plant && <PlantNotifications key={'delivery-' + plant.id}/>}
    <View style={styles.card}>
      <Action secondary label="Preferensi Telegram" icon="paper-plane-outline" onPress={bot}/>
      <Action secondary label="Pusat notifikasi" icon="notifications-outline" onPress={inbox}/>
    </View>
    <View style={styles.card}><Text style={styles.heading}>PlantIQ 0.7.0</Text>
      <Text style={styles.muted}>{source ?? 'Mode belum dimuat'} · {__DEV__ ? 'Build pengembangan' : 'Build Android'}</Text></View>
  </Page>;
}
