import React, {useEffect, useRef, useState} from 'react';
import {AppState, Linking, Switch, Text, View} from 'react-native';
import * as Notifications from 'expo-notifications';
import {useQuery, useQueryClient} from '@tanstack/react-query';
import {explain, type Notice, type Page as ApiPage, type Source} from './api';
import {destination, fmt, metrics, pushReference, wib} from './domain';
import {installationId, useAuth, useScope} from './state';
import {Action, colors, Page, Problem, styles, useAccountQuery, Waiting} from './ui';

const channel = 'plantiq';
const projectId = process.env.EXPO_PUBLIC_EXPO_PROJECT_ID;
type Install = {registered: boolean; enabled: boolean; session_current: boolean; simulation_opt_in: boolean;
  delivery_enabled: boolean; simulation_delivery_allowed: boolean; transport: 'mock'|'expo'};
export type InboxPage = ApiPage<Notice> & {unread: number};
export type Reference = {eventId: number; source: Source};
export const notificationRoute = destination;
const eventTitles: Record<string, string> = {EARLY_WARNING: 'Peringatan dini kelembapan tanah', LOW_MOISTURE: 'Kelembapan tanah rendah',
  DEVICE_OFFLINE: 'Perangkat offline', DEVICE_ONLINE: 'Perangkat terhubung kembali', RECOVERY: 'Kondisi pulih',
  WATERING_VERIFIED_RECOVERED: 'Verifikasi penyiraman berhasil', WATERING_VERIFIED_STILL_LOW: 'Kelembapan masih rendah'};

Notifications.setNotificationHandler({handleNotification: async () => ({
  shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false,
})});

export function useNotificationTaps(onOpen: (reference: Reference) => void) {
  const handler = useRef(onOpen);
  handler.current = onOpen;
  useEffect(() => {
    let running = true;
    const seen = new Set<string>();
    function receive(response: Notifications.NotificationResponse | null) {
      if (!running || !response) return;
      const ref = pushReference(response.notification.request.content.data);
      if (!ref) return;
      const key = ref.source + ':' + ref.eventId;
      if (!seen.has(key)) {seen.add(key); handler.current(ref);}
      void Notifications.clearLastNotificationResponseAsync().catch(() => {});
    }
    const subscription = Notifications.addNotificationResponseReceivedListener(receive);
    void Notifications.getLastNotificationResponseAsync().then(receive).catch(() => {});
    return () => {running = false; subscription.remove();};
  }, []);
}

async function ensureChannel() {
  await Notifications.setNotificationChannelAsync(channel, {name: 'Peringatan PlantIQ',
    importance: Notifications.AndroidImportance.DEFAULT, lightColor: colors.champagne});
}

function useInstallation() {
  const {api, generation} = useAuth();
  const {source} = useScope();
  const id = useQuery({queryKey: ['installation-id'], queryFn: installationId});
  const install = useQuery({queryKey: ['installation', generation, source, id.data], enabled: !!id.data && !!api && !!source,
    queryFn: ({signal}) => api!<Install>('/mobile/installations/' + id.data, {signal})});
  return {api, source, id, install};
}

function usePermission() {
  const [allowed, setAllowed] = useState<boolean>();
  useEffect(() => {
    let active = true;
    const check = () => void Notifications.getPermissionsAsync().then(value => {
      if (active) setAllowed(value.granted);
    }).catch(() => {});
    check();
    const app = AppState.addEventListener('change', state => {if (state === 'active') check();});
    return () => {active = false; app.remove();};
  }, []);
  return [allowed, setAllowed] as const;
}

export function PushMaintenance() {
  const {api, id, install} = useInstallation();
  const status = install.data;
  const [allowed] = usePermission();
  const query = useQueryClient();
  useEffect(() => {
    if (!api || !id.data || !status?.registered || !status.enabled) return;
    const installation = id.data;
    const activeApi = api;
    const simulationOptIn = status.simulation_opt_in;
    if (allowed === false) {
      void activeApi('/mobile/installations/' + installation, {method: 'PATCH',
        body: {enabled: false, simulation_opt_in: simulationOptIn}})
        .then(() => query.invalidateQueries({queryKey: ['installation']})).catch(() => {});
      return;
    }
    if (!allowed || !projectId || !status.delivery_enabled || status.transport !== 'expo') return;
    let active = true;
    async function refresh(deviceToken?: Notifications.DevicePushToken) {
      const {data: token} = await Notifications.getExpoPushTokenAsync({projectId, devicePushToken: deviceToken});
      if (!active) return;
      await activeApi('/mobile/installations/register', {method: 'POST', body: {
        installation_id: installation, push_token: token, enabled: true, simulation_opt_in: simulationOptIn,
      }});
      if (active) void query.invalidateQueries({queryKey: ['installation']});
    }
    if (!status.session_current) void refresh().catch(() => {});
    const rotate = Notifications.addPushTokenListener(deviceToken => {void refresh(deviceToken).catch(() => {});});
    return () => {active = false; rotate.remove();};
  }, [api, id.data, status?.delivery_enabled, status?.registered, status?.enabled, status?.transport,
    status?.session_current, status?.simulation_opt_in, allowed, query]);
  return null;
}

export function PushSettings() {
  const {api, source, id, install} = useInstallation();
  const [allowed, setAllowed] = usePermission();
  const [optIn, setOptIn] = useState(false);
  const [message, setMessage] = useState('');
  const lock = useRef(false);
  const mounted = useRef(true);
  const [busy, setBusy] = useState(false);
  const status = install.data;
  useEffect(() => {
    if (status?.registered) setOptIn(status.simulation_opt_in);
  }, [status?.registered, status?.simulation_opt_in]);

  useEffect(() => {
    mounted.current = true;
    return () => {mounted.current = false;};
  }, []);

  async function register(enabled: boolean, simulation: boolean) {
    if (!api || !id.data || lock.current) return;
    lock.current = true; setBusy(true); setMessage('');
    try {
      if (!enabled || status?.registered && status.enabled && simulation !== status.simulation_opt_in) {
        await api('/mobile/installations/' + id.data, {method: 'PATCH',
          body: {enabled, simulation_opt_in: source === 'SIMULASI' && simulation}});
      } else {
        if (!projectId || !status?.delivery_enabled || status.transport !== 'expo') {
          setMessage('Remote push memerlukan konfigurasi Expo/FCM dan backend Expo.'); return;
        }
        await ensureChannel();
        const permission = await Notifications.requestPermissionsAsync();
        setAllowed(permission.granted);
        if (!permission.granted) {setMessage('Izin Android ditolak. Anda dapat mengubahnya pada pengaturan sistem.'); return;}
        const token = await Notifications.getExpoPushTokenAsync({projectId});
        if (!mounted.current) return;
        await api('/mobile/installations/register', {method: 'POST',
          body: {installation_id: id.data, push_token: token.data, enabled: true, simulation_opt_in: source === 'SIMULASI' && simulation}});
      }
      await install.refetch();
      setMessage('Preferensi push tersimpan.');
    } catch (error) {setMessage(explain(error));}
    finally {lock.current = false; setBusy(false);}
  }

  async function localTest() {
    if (lock.current) return;
    lock.current = true; setBusy(true); setMessage('');
    try {
      await ensureChannel();
      const permission = await Notifications.requestPermissionsAsync();
      setAllowed(permission.granted);
      if (!permission.granted) {setMessage('Izin Android dibutuhkan untuk uji lokal.'); return;}
      await Notifications.scheduleNotificationAsync({
        content: {title: 'PlantIQ · UJI LOKAL', body: 'Notifikasi perangkat untuk pengujian tampilan.'},
        trigger: {type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: 1, channelId: channel},
      });
      setMessage('Uji notifikasi lokal dijadwalkan.');
    } catch (error) {setMessage(explain(error));}
    finally {lock.current = false; setBusy(false);}
  }
  return <View style={styles.card}>
    <Text accessibilityRole="header" style={styles.heading}>Notifikasi</Text>
    <Text style={styles.text}>Pusat notifikasi menyimpan peringatan dari backend.</Text>
    <Text style={styles.muted}>Android push · {status?.enabled ? 'Aktif' : 'Nonaktif'} · izin sistem {allowed === undefined ? 'belum diketahui' : allowed ? 'diizinkan' : 'belum diizinkan'}</Text>
    {status?.transport === 'mock' && <Text style={styles.badge}>MOCK • ANTREAN BACKEND</Text>}
    {(!status?.delivery_enabled || status.transport !== 'expo' || !projectId) &&
      <Text style={styles.muted}>Remote push belum dikonfigurasi.</Text>}
    <Problem error={id.error ?? install.error} retry={() => {void id.refetch(); void install.refetch();}}/>
    {source === 'SIMULASI' && <View style={styles.row}>
      <Text style={[styles.text, styles.grow]}>Izinkan push SIMULASI</Text>
      <Switch accessibilityLabel="Izinkan push SIMULASI" value={optIn} disabled={busy}
        onValueChange={value => {if (status?.registered && status.enabled) void register(true, value); else setOptIn(value);}}/>
    </View>}
    {source === 'SIMULASI' && status?.simulation_delivery_allowed === false &&
      <Text style={styles.muted}>Backend masih memblokir push SIMULASI.</Text>}
    <View style={styles.wrap}>
      <Action label={status?.enabled ? 'Nonaktifkan push' : 'Aktifkan push'} disabled={busy || !id.data || !status ||
        (!status.enabled && (!projectId || !status.delivery_enabled || status.transport !== 'expo'))}
        onPress={() => void register(!status?.enabled, optIn)}/>
      <Action secondary label="Uji notifikasi lokal" disabled={busy} onPress={() => void localTest()}/>
      {allowed === false && <Action secondary label="Pengaturan izin Android" onPress={() => {void Linking.openSettings().catch(() => setMessage('Pengaturan sistem tidak dapat dibuka.'));}}/>}
    </View>
    {!!message && <Text accessibilityLiveRegion="polite" style={styles.muted}>{message}</Text>}
  </View>;
}

export function Inbox({reference, open}: {reference?: Reference; open: (event: Notice) => void}) {
  const {api} = useAuth();
  const {source} = useScope();
  const query = useQueryClient();
  const [offset, setOffset] = useState(0);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const page = useAccountQuery<InboxPage>(`/mobile/notifications?limit=20&offset=${offset}`);
  const detail = useAccountQuery<Notice>(reference && source === reference.source ?
    '/mobile/notifications/' + reference.eventId : '', false);
  const selected = reference && detail.data?.id === reference.eventId && detail.data?.source === source ? detail.data : undefined;
  const rows = page.data?.items.filter(event => event.source === source && event.id !== selected?.id) ?? [];
  const opened = useRef<number | undefined>(undefined);
  const openRef = useRef(open);
  openRef.current = open;
  useEffect(() => {
    if (!api || !selected || opened.current === selected.id) return;
    opened.current = selected.id;
    let current = true;
    const read = selected.read ? Promise.resolve() : api('/mobile/notifications/' + selected.id + '/read', {method: 'PATCH'});
    void read.then(() => {
      if (!current) return;
      void query.invalidateQueries({queryKey: ['account']});
      openRef.current(selected);
    }).catch(error => {if (current) setMessage(explain(error));});
    return () => {current = false;};
  }, [api, selected, query]);

  async function mark(event?: Notice, navigate = false) {
    if (!api || busy) return;
    setBusy(true); setMessage('');
    try {
      if (event) {
        if (!event.read) await api(`/mobile/notifications/${event.id}/read`, {method: 'PATCH'});
      } else await api('/mobile/notifications/read-all', {method: 'POST'});
      await query.invalidateQueries({queryKey: ['account']});
      if (event && navigate) open(event);
    } catch (error) {setMessage(explain(error));}
    finally {setBusy(false);}
  }

  function item(event: Notice) {
    const metric = metrics.find(item => item.limit === event.parameter);
    return <View key={event.id} style={styles.card}>
      <View style={styles.wrap}><Text style={styles.badge}>{event.source}</Text>
        {event.active && <Text style={styles.badge}>Peringatan aktif</Text>}
        {!event.active && event.episode_id !== null && <Text style={styles.badge}>Peringatan selesai</Text>}
        {!event.read && <Text style={styles.badge}>Belum dibaca</Text>}</View>
      <Text style={styles.heading}>{eventTitles[event.event_type] ?? metric?.title ?? 'Pembaruan pemantauan'}</Text>
      <Text style={styles.text}>{event.message}</Text><Text style={styles.muted}>{wib(event.created_at)}</Text>
      {metric && event.current_value !== null && <Text style={styles.muted}>{fmt(event.current_value)} {metric.unit}</Text>}
      <View style={styles.wrap}>
        {!event.read && <Action secondary label="Tandai dibaca" disabled={busy} onPress={() => void mark(event)}/>}
        <Action secondary label="Lihat detail" disabled={busy} onPress={() => void mark(event, true)}/>
      </View>
    </View>;
  }
  return <Page refresh={() => {void page.refetch(); if (reference) void detail.refetch();}} loading={page.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Notifikasi</Text>
    <Text style={styles.muted}>{page.data ? page.data.unread + ' belum dibaca' : 'Peringatan dan riwayat'}</Text>
    {!!reference && (selected ? item(selected) : source !== reference.source ?
      <Text style={styles.error}>Notifikasi berasal dari mode lain.</Text> : detail.isLoading ? <Waiting/> :
      <Problem error={detail.error} retry={() => void detail.refetch()}/>)}
    <Problem error={page.error} retry={() => void page.refetch()}/>
    {!!message && <Text accessibilityRole="alert" style={styles.error}>{message}</Text>}
    {!!page.data?.unread && <Action secondary label="Tandai semua dibaca" disabled={busy} onPress={() => void mark()}/>}
    {page.isLoading && <Waiting/>}
    {!page.isLoading && !page.error && !rows.length && <Text style={styles.muted}>Belum ada notifikasi.</Text>}
    {!!rows.some(event => event.active) && <Text accessibilityRole="header" style={styles.heading}>Peringatan aktif</Text>}
    {rows.filter(event => event.active).map(item)}
    <Text accessibilityRole="header" style={styles.heading}>Riwayat</Text>
    {rows.filter(event => !event.active).map(item)}
    <View style={styles.wrap}>
      <Action label="Sebelumnya" secondary disabled={!offset} onPress={() => setOffset(offset - 20)}/>
      <Action label="Berikutnya" secondary disabled={!page.data?.has_more} onPress={() => setOffset(offset + 20)}/>
    </View>
  </Page>;
}
