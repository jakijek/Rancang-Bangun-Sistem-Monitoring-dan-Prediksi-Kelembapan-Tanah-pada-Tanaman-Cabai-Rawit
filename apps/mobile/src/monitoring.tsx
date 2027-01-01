import React, {useRef, useState} from 'react';
import {Modal, Pressable, StyleSheet, Text, View} from 'react-native';
import Ionicons from '@expo/vector-icons/Ionicons';
import {useQueryClient} from '@tanstack/react-query';
import {randomUUID} from 'expo-crypto';
import {File, Paths} from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import Svg, {Circle, Line, Path, Text as SvgText} from 'react-native-svg';
import {ApiError, explain, plantUrl, type Latest, type Metric, type Page as ApiPage, type Prediction, type Reading, type Watering, type WateringPage} from './api';
import {chartPoints, csv, fmt, metrics, thresholdLabels, verification, wib} from './domain';
import {useAuth, useScope} from './state';
import {Action, colors, Field, Page, PlantChoice, Problem, styles, usePlantQuery, Waiting} from './ui';

const recommendations: Record<string, string> = {NORMAL: 'Kelembapan normal', EARLY_WARNING: 'Peringatan dini',
  LOW_MOISTURE: 'Kelembapan rendah', UNKNOWN: 'Status belum diketahui', STALE: 'Data kedaluwarsa'};
const deviceStatuses: Record<string, string> = {ONLINE: 'Terhubung', OFFLINE: 'Offline', INACTIVE: 'Nonaktif', NEVER_SEEN: 'Belum terhubung'};

export function Home({prediction, watering, settings, history}: {
  prediction: () => void; watering: () => void; settings: () => void; history: () => void;
}) {
  const {plant, source, refresh} = useScope();
  const [metric, setMetric] = useState<Metric>('soil_moisture_pct');
  const latest = usePlantQuery<Latest>('latest');
  const forecast = usePlantQuery<Prediction>('predictions?limit=1');
  const logs = usePlantQuery<WateringPage>('watering?limit=5');
  const trends = usePlantQuery<ApiPage<Reading>>('readings?limit=72');
  const plotted = metrics.find(item => item.key === metric)!;
  const data = latest.data?.latest_valid?.source === source ? latest.data?.latest_valid : null;
  const plan = forecast.data?.source === source && !forecast.error ? forecast.data : undefined;
  const recommendation = plan?.recommendation;
  const fresh = !!data && latest.data?.latest_valid_state.freshness === 'FRESH' && !latest.error;
  const invalid = latest.data?.latest_received?.quality === 'INVALID';
  const safeReading = fresh && !invalid && latest.data?.devices.some(device =>
    device.device_id === data.device_id && device.status === 'ONLINE');
  const value = safeReading && plan?.prediction_status === 'AVAILABLE' ? plan.prediction?.predicted_soil_moisture_pct : null;
  function reload() {refresh(); void latest.refetch(); void forecast.refetch(); void logs.refetch(); void trends.refetch();}
  return <Page refresh={plant ? reload : refresh} loading={latest.isRefetching || forecast.isRefetching}>
    {plant && <View style={styles.row}>
      <View style={styles.grow}><Text accessibilityRole="header" style={styles.title}>{plant.name}</Text>
        <Text style={styles.muted}>{plant.species}{data ? ' · ' + data.device_id : ''}</Text></View>
      <View style={styles.symbol}><Ionicons name="leaf-outline" size={21} color={colors.brown}/></View>
    </View>}
    <PlantChoice showMode={false}/>
    {plant && <>
      <Problem error={latest.error ?? forecast.error ?? logs.error} retry={reload}/>
      {latest.isLoading ? <Waiting/> : <View style={styles.wrap}>
        <Text style={styles.muted}>{data ? 'Pembacaan valid ' + wib(data.timestamp) : 'Menunggu pembacaan valid'}</Text>
        {latest.data?.devices.map(device => <Text key={device.device_id} style={styles.badge}>{deviceStatuses[device.status] ?? device.status}</Text>)}
        {invalid && <Text style={styles.error}>Pembacaan terakhir tidak valid.</Text>}
        {!!data && !fresh && <Text style={styles.error}>Data kedaluwarsa atau koneksi terputus.</Text>}
      </View>}
      <View style={[styles.card, local.focus]}>
        <View style={styles.row}>
          <View style={styles.grow}><Text accessibilityRole="header" style={[styles.heading, local.gold]}>Kelembapan tanah</Text>
            <Text style={local.gold}>Ambang {fmt(recommendation?.minimum)} %</Text></View>
          <Action secondary label="Atur" onPress={settings}/>
        </View>
        <View style={styles.row}>
          <View style={styles.grow}><Text style={local.gold}>{data && !safeReading ? 'Valid terakhir' : 'Saat ini'}</Text>
            <Text style={local.heroValue}>{fmt(data?.soil_moisture_pct)} %</Text><Text style={local.gold}>Indeks relatif</Text></View>
          <View style={[styles.grow, local.predictionNumber]}><Text style={local.gold}>Prediksi +30 menit</Text>
            <Text style={[local.heroValue, local.goldValue]}>{fmt(value)} %</Text>
            {source === 'SIMULASI' && <Text style={local.gold}>Prediction Simulator</Text>}</View>
        </View>
        <View style={local.recommendation}>
          <Text style={[local.white, {fontWeight: '700'}]}>{safeReading && recommendation ? recommendations[recommendation.status] : 'Status belum diketahui'}</Text>
          {safeReading && recommendation && <><Text style={local.white}>{recommendation.message}</Text>
            {!!recommendation.detail && <Text style={local.gold}>{recommendation.detail}</Text>}</>}
        </View>
        {!!logs.data?.pending && <Text style={local.gold}>{verification.PENDING}</Text>}
        <View style={styles.wrap}>
          <Action secondary label={logs.data?.pending ? 'Lihat verifikasi' : 'Catat penyiraman'} icon="water-outline" onPress={watering}/>
          <Action secondary label="Riwayat" icon="time-outline" onPress={watering}/>
        </View>
        <Pressable accessibilityRole="button" accessibilityLabel="Lihat detail prediksi" onPress={prediction} style={local.link}>
          <Text style={local.gold}>Lihat detail prediksi</Text><Ionicons name="arrow-forward-outline" color={colors.champagne} size={16}/>
        </Pressable>
      </View>
      <View style={styles.row}><Text accessibilityRole="header" style={[styles.heading, styles.grow]}>Sensor lingkungan</Text>
        <Text style={styles.muted}>Ketuk untuk grafik</Text></View>
      <View style={local.sensors}>
      {metrics.filter(item => item.key !== 'soil_moisture_pct').map((item, index) => <Pressable key={item.key} accessibilityRole="button"
        accessibilityLabel={item.title + ', ' + fmt(data?.[item.key]) + ' ' + item.unit}
        accessibilityState={{selected: metric === item.key}} onPress={() => setMetric(item.key)}
        style={[styles.row, local.sensor, index > 0 && local.sensorBorder, metric === item.key && {backgroundColor: colors.paper}]}>
        <View style={styles.symbol}><Ionicons name={item.icon} size={20} color={colors.brown}/></View>
        <View style={styles.grow}><Text style={styles.text}>{item.title}</Text><Text style={styles.muted}>{item.hardware}</Text></View>
        <View style={{maxWidth: '42%', alignItems: 'flex-end'}}>
          <Text style={styles.value}>{fmt(data?.[item.key])} <Text style={styles.muted}>{item.unit}</Text></Text>
          <Text style={[styles.muted, {textAlign: 'right'}]}>{safeReading ?
            thresholdLabels[latest.data?.threshold_status[item.limit]?.status ?? 'UNKNOWN'] ?? 'Status belum diketahui' :
            data ? 'Pembacaan valid terakhir' : 'Belum ada data'}</Text>
        </View>
      </Pressable>)}
      </View>
      <View style={styles.row}><Text accessibilityRole="header" style={[styles.heading, styles.grow]}>Tren pembacaan</Text>
        {metric !== 'soil_moisture_pct' && <Action secondary label="Tanah" onPress={() => setMetric('soil_moisture_pct')}/>}</View>
      <View style={styles.card}><Text style={styles.heading}>{plotted.title}</Text>
        <Problem error={trends.error} retry={() => void trends.refetch()}/>
        <Trend key={metric} points={chartPoints(trends.data?.items.filter(row => row.source === source) ?? [], metric)}
          unit={plotted.unit} threshold={metric === 'soil_moisture_pct' ? recommendation?.minimum : undefined}/>
      </View>
      <Action secondary label="Riwayat sensor" icon="bar-chart-outline" onPress={history}/>
    </>}
  </Page>;
}

type Point = {time: number; timestamp: string; value: number | null};
export function Trend({points, unit, threshold, predicted}: {
  points: Point[]; unit: string; threshold?: number; predicted?: Point;
}) {
  const [selected, setSelected] = useState<Point>();
  const [width, setWidth] = useState(300);
  const chart = [...points, ...(predicted ? [predicted] : [])];
  const valid = chart.filter(point => point.value !== null);
  if (!valid.length) return <Text style={styles.muted}>Belum ada titik valid untuk ditampilkan.</Text>;
  const first = chart[0].time;
  const end = Math.max(...chart.map(point => point.time));
  const values = valid.map(point => point.value!);
  if (threshold !== undefined) values.push(threshold);
  const bottom = Math.min(...values);
  const top = Math.max(...values);
  const x = (time: number) => 38 + (time - first) / Math.max(end - first, 1) * (width - 56);
  const y = (value: number) => 116 - (value - bottom) / Math.max(top - bottom, 1) * 94;
  let drawing = false;
  let previousTime = first;
  const path = points.map(point => {
    if (point.value === null) {drawing = false; return '';}
    const command = drawing && point.time - previousTime < 10 * 60_000 ? 'L' : 'M';
    drawing = true;
    previousTime = point.time;
    return command + x(point.time) + ',' + y(point.value);
  }).join(' ');
  const last = [...points].reverse().find(point => point.value !== null);
  const active = selected && valid.find(point => point.time === selected.time && point.value === selected.value);
  return <View onLayout={event => setWidth(event.nativeEvent.layout.width)}>
    <Pressable accessibilityRole="button" accessibilityLabel="Periksa titik grafik"
      onPress={event => {
        const position = event.nativeEvent.locationX;
        setSelected(valid.reduce((nearest, point) =>
          Math.abs(x(point.time) - position) < Math.abs(x(nearest.time) - position) ? point : nearest));
      }}>
      <View pointerEvents="none"><Svg width={width} height={144}>
        {[22, 69, 116].map(line => <Line key={'grid-' + line} x1={36} x2={width - 8} y1={line} y2={line} stroke={colors.separator}/>)}
        <SvgText x={0} y={26} fill={colors.muted} fontSize={10}>{fmt(top)}</SvgText>
        {top !== bottom && <SvgText x={0} y={120} fill={colors.muted} fontSize={10}>{fmt(bottom)}</SvgText>}
        {threshold !== undefined && <Line x1={36} x2={width - 8} y1={y(threshold)} y2={y(threshold)}
          stroke={colors.warning} strokeDasharray="3 5"/>}
        <Path d={path} fill="none" stroke={colors.brown} strokeWidth={2.5}/>
        {points.length <= 100 && points.filter(point => point.value !== null).map((point, index) =>
          <Circle key={`reading-${point.time}-${index}`} cx={x(point.time)} cy={y(point.value!)} r={2} fill={colors.brown}/>)}
        {predicted && predicted.value !== null && <>
          {last && <Line x1={x(last.time)} y1={y(last.value!)} x2={x(predicted.time)} y2={y(predicted.value)}
            stroke={colors.success} strokeWidth={2} strokeDasharray="4 4"/>}
          <Circle cx={x(predicted.time)} cy={y(predicted.value)} r={4} fill={colors.success}/>
        </>}
        {active && <Circle cx={x(active.time)} cy={y(active.value!)} r={6} fill={colors.warning}/>}
        <SvgText x={36} y={138} fill={colors.muted} fontSize={10}>{wib(chart[0].timestamp).split(',')[0]}</SvgText>
        {end !== first && <SvgText x={width - 8} y={138} textAnchor="end" fill={colors.muted} fontSize={10}>
          {wib(chart.at(-1)?.timestamp).split(',')[0]}</SvgText>}
      </Svg></View>
    </Pressable>
    <Text accessibilityLiveRegion="polite" style={styles.muted}>{active ?
      `${wib(active.timestamp)} · ${fmt(active.value)} ${unit}` : 'Ketuk grafik untuk melihat nilai dan waktu WIB.'}</Text>
  </View>;
}

const windows = [{label: '6 jam', hours: 6}, {label: '24 jam', hours: 24}, {label: '7 hari', hours: 168}, {label: '30 hari', hours: 720}];
const timestamp = (date: string, end: boolean) => {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return null;
  const parsed = new Date(date + 'T00:00:00Z');
  if (!Number.isFinite(+parsed) || parsed.toISOString().slice(0, 10) !== date) return null;
  return new Date(date + (end ? 'T23:59:59+07:00' : 'T00:00:00+07:00')).toISOString();
};
export function History() {
  const {api} = useAuth();
  const {plant, source} = useScope();
  const [metric, setMetric] = useState<Metric>('soil_moisture_pct');
  const [hours, setHours] = useState(6);
  const [anchor, setAnchor] = useState(() => Date.now());
  const [custom, setCustom] = useState(false);
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [range, setRange] = useState<{start: string; end: string}>();
  const [offset, setOffset] = useState(0);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const start = range?.start ?? new Date(anchor - hours * 3600_000).toISOString();
  const end = range?.end ?? '';
  const filter = '&start=' + encodeURIComponent(start) + (end ? '&end=' + encodeURIComponent(end) : '');
  const history = usePlantQuery<ApiPage<Reading>>(`readings?limit=30&offset=${offset}${filter}`);
  const graph = usePlantQuery<ApiPage<Reading>>(`readings?limit=100&offset=0${filter}`);
  const selected = metrics.find(item => item.key === metric)!;
  const rows = history.data?.items.filter(row => row.source === source) ?? [];

  function applyDates() {
    const lower = timestamp(from, false), upper = timestamp(to, true);
    if (!lower || !upper || lower > upper || Date.parse(upper) - Date.parse(lower) >= 31 * 86400_000) {
      setMessage('Masukkan tanggal WIB yang valid dengan rentang maksimal 31 hari.');
      return;
    }
    setRange({start: lower, end: upper}); setOffset(0); setMessage('');
  }

  async function exportData() {
    if (!api || !plant || !source || busy) return;
    setBusy(true); setMessage('');
    let file: File | undefined;
    try {
      if (!await Sharing.isAvailableAsync()) throw new Error('Berbagi file tidak tersedia.');
      const exported: Reading[] = [];
      const snapshot = end || new Date().toISOString();
      const bounds = '&start=' + encodeURIComponent(start) + '&end=' + encodeURIComponent(snapshot);
      for (let startAt = 0; startAt < 10000; startAt += 100) {
        const result = await api<ApiPage<Reading>>(plantUrl(plant.id, `readings?limit=100&offset=${startAt}${bounds}`));
        exported.push(...result.items.filter(row => row.source === source));
        if (!result.has_more) break;
        if (startAt === 9900) throw new Error('Rentang ekspor melebihi 10.000 pembacaan. Pilih rentang yang lebih pendek.');
      }
      if (exported.length === 0) throw new Error('Tidak ada data pada rentang yang dipilih.');
      file = new File(Paths.cache, `PlantIQ-${source}-${plant.id}-${randomUUID()}.csv`);
      file.create();
      file.write(csv(exported));
      await Sharing.shareAsync(file.uri, {mimeType: 'text/csv', dialogTitle: 'Bagikan data ' + source});
    } catch (error) {setMessage(error instanceof ApiError ? explain(error) : error instanceof Error ? error.message : explain(error));}
    finally {try {if (file?.exists) file.delete();} catch {} setBusy(false);}
  }

  return <Page refresh={() => {setAnchor(Date.now()); void history.refetch(); void graph.refetch();}} loading={history.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Data Sensor</Text>
    <PlantChoice/>
    {plant && <>
      <View style={styles.wrap}>
        {windows.map(window => <Action key={window.hours} label={window.label} secondary={custom || hours !== window.hours}
          onPress={() => {setCustom(false); setRange(undefined); setHours(window.hours); setAnchor(Date.now()); setOffset(0); setMessage('');}}/>)}
        <Action label="Tanggal" secondary={!custom} onPress={() => setCustom(true)}/>
      </View>
      {custom && <View style={styles.card}>
        <Field label="Dari tanggal WIB" placeholder="YYYY-MM-DD" value={from} onChangeText={setFrom} maxLength={10}/>
        <Field label="Sampai tanggal WIB" placeholder="YYYY-MM-DD" value={to} onChangeText={setTo} maxLength={10}/>
        <Action label="Terapkan rentang" onPress={applyDates}/>
      </View>}
      <View style={styles.card}><Text accessibilityRole="header" style={styles.heading}>Grafik Pembacaan</Text>
        <View style={styles.wrap}>{metrics.map(item => <Action key={item.key} label={item.title}
          secondary={metric !== item.key} onPress={() => setMetric(item.key)}/>)}</View>
        <Text style={styles.muted}>Hingga 100 pembacaan terbaru · {selected.unit}</Text>
        <Trend key={metric} unit={selected.unit} points={chartPoints(graph.data?.items.filter(row => row.source === source) ?? [], metric)}/>
      </View>
      <Problem error={history.error ?? graph.error} retry={() => {void history.refetch(); void graph.refetch();}}/>
      <View style={styles.row}><Text accessibilityRole="header" style={[styles.heading, styles.grow]}>Riwayat</Text>
        <Action secondary label={busy ? 'Menyiapkan CSV…' : 'Ekspor CSV'} icon="share-outline" disabled={busy || !!history.error} onPress={() => void exportData()}/></View>
      {!!message && <Text accessibilityRole="alert" style={styles.error}>{message}</Text>}
      {history.isLoading && <Waiting/>}
      {!history.isLoading && !rows.length && !history.error && <Text style={styles.muted}>Belum ada pembacaan pada rentang ini.</Text>}
      {rows.map(row => <View key={row.id} style={styles.card}>
        <View style={styles.row}><Text style={[styles.text, styles.grow]}>{wib(row.timestamp)}</Text>
          <Text style={styles.badge}>{row.quality === 'VALID' ? 'Valid' : 'Invalid'}</Text></View>
        <Text style={styles.muted}>{row.device_id} · {row.source}</Text>
        <View style={styles.wrap}>{metrics.map(item => <Text key={item.key} style={styles.muted}>
          {item.title} {fmt(row[item.key])} {item.unit}</Text>)}</View>
      </View>)}
      <View style={styles.wrap}>
        <Action label="Sebelumnya" secondary disabled={offset === 0} onPress={() => setOffset(offset - 30)}/>
        <Action label="Berikutnya" secondary disabled={!history.data?.has_more} onPress={() => setOffset(offset + 30)}/>
      </View>
    </>}
  </Page>;
}

export function Forecast() {
  const {plant, source} = useScope();
  const forecast = usePlantQuery<Prediction>('predictions?limit=20');
  const history = usePlantQuery<ApiPage<Reading>>('readings?limit=30');
  const plan = forecast.data?.source === source ? forecast.data : undefined;
  const calculation = plan?.prediction;
  const actual = chartPoints(history.data?.items.filter(row => row.source === source) ?? [], 'soil_moisture_pct');
  const predictionPoint = plan?.prediction_status === 'AVAILABLE' && calculation && calculation.predicted_soil_moisture_pct !== null && !forecast.error ?
    {time: Date.parse(calculation.target_timestamp), timestamp: calculation.target_timestamp, value: calculation.predicted_soil_moisture_pct} : undefined;
  return <Page refresh={plant ? () => {void forecast.refetch(); void history.refetch();} : undefined} loading={forecast.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Prediksi</Text><PlantChoice/>
    {plant && <>
      <Problem error={forecast.error ?? history.error} retry={() => {void forecast.refetch(); void history.refetch();}}/>
      {forecast.isLoading && <Waiting/>}
      <View style={styles.card}><Text accessibilityRole="header" style={styles.heading}>Kelembapan Tanah +30 Menit</Text>
        <Text style={styles.value}>{fmt(predictionPoint?.value)} %</Text>
        <Text style={styles.muted}>Pembacaan terkait {fmt(plan?.recommendation.current)} %</Text>
        <Text style={styles.text}>{predictionPoint ? 'Prediksi tersedia' : 'Prediksi belum tersedia'}</Text>
        {plan?.unavailable_reason && <Text style={styles.muted}>{plan.unavailable_reason}</Text>}
        {!!calculation && <>
          <Text style={styles.muted}>Pembacaan sumber {wib(calculation.source_timestamp)}</Text>
          <Text style={styles.muted}>Target {wib(calculation.target_timestamp)}</Text>
          <Text style={styles.muted}>Dihasilkan {wib(calculation.generated_at)}</Text>
          <Text style={styles.muted}>{source === 'SIMULASI' ? 'Prediction Simulator' : calculation.model_provider} · {calculation.provider_version}</Text>
        </>}
        <Text style={styles.muted}>Ambang minimum {fmt(plan?.recommendation.minimum)} %</Text>
        <Trend points={predictionPoint ? actual.filter(point => point.time <= Date.parse(calculation!.source_timestamp)) : actual}
          unit="%" threshold={plan?.recommendation.minimum} predicted={predictionPoint}/>
        <Text style={styles.muted}>Garis penuh pembacaan · garis putus-putus prediksi dan ambang minimum</Text>
      </View>
      {!!plan?.recommendation && !forecast.error && <View style={styles.card}>
        <Text style={styles.heading}>{recommendations[plan.recommendation.status]}</Text>
        <Text style={styles.text}>{plan.recommendation.message}</Text>
        {!!plan.recommendation.detail && <Text style={styles.muted}>{plan.recommendation.detail}</Text>}
      </View>}
      {!!plan?.items.length && <>
        <Text accessibilityRole="header" style={styles.heading}>Riwayat Prediksi</Text>
        {plan.items.filter(entry => entry.source === source).map(entry => <View key={entry.id} style={styles.card}>
          <Text style={styles.text}>{wib(entry.target_timestamp)}</Text>
          <Text style={styles.muted}>{entry.predicted_soil_moisture_pct === null ? 'Prediksi belum tersedia' :
            fmt(entry.predicted_soil_moisture_pct) + ' %'} · {entry.source}</Text>
        </View>)}
      </>}
    </>}
  </Page>;
}

export function WateringScreen() {
  const {api} = useAuth();
  const {plant, source} = useScope();
  const [offset, setOffset] = useState(0);
  const logs = usePlantQuery<WateringPage>(`watering?limit=20&offset=${offset}`);
  const query = useQueryClient();
  const [open, setOpen] = useState(false);
  const [volume, setVolume] = useState('');
  const [note, setNote] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [uncertain, setUncertain] = useState(false);
  const request = useRef<{signature: string; key: string}>(null);
  const submitLock = useRef(false);
  async function record() {
    if (!api || !plant || !source || submitLock.current) return;
    const raw = volume.trim().replace(',', '.');
    const quantity = raw ? Number(raw) : null;
    if (quantity !== null && (!/^\d+(\.\d+)?$/.test(raw) || !Number.isFinite(quantity) || quantity <= 0 || quantity > 10000)) {
      setMessage('Isi volume lebih dari 0 hingga 10.000 mL, atau kosongkan.'); return;
    }
    const input = {volume_ml: quantity, note: note.trim() || null};
    const signature = JSON.stringify({plant: plant.id, ...input});
    if (!request.current || request.current.signature !== signature) request.current = {signature, key: randomUUID()};
    submitLock.current = true; setBusy(true); setMessage('');
    try {
      const result = await api<Watering>(`/mobile/plants/${plant.id}/watering`,
        {method: 'POST', body: {...input, idempotency_key: request.current.key}});
      if (result.source !== source) throw new Error('Data mode berubah.');
      request.current = null; setOpen(false); setVolume(''); setNote('');
      setUncertain(false);
      setMessage('Catatan penyiraman tersimpan.');
      await query.invalidateQueries({queryKey: ['plant']});
    } catch (error) {
      if (error instanceof ApiError && (error.status === 0 || error.status >= 500)) {
        setUncertain(true);
        setMessage(explain(error) + ' Hasil penyimpanan belum diketahui. Coba ulangi catatan yang sama.');
      } else {
        setUncertain(false);
        setMessage(explain(error));
      }
      void logs.refetch();
    }
    finally {submitLock.current = false; setBusy(false);}
  }
  function close() {if (!busy) setOpen(false);}
  return <Page refresh={plant ? () => void logs.refetch() : undefined} loading={logs.isRefetching}>
    <Text accessibilityRole="header" style={styles.title}>Penyiraman Manual</Text><PlantChoice/>
    {plant && <>
      <Problem error={logs.error} retry={() => void logs.refetch()}/>
      <View style={styles.card}><Text style={styles.text}>Catat setelah tanaman benar-benar disiram. Verifikasi menggunakan pembacaan valid baru dan prediksi terkait.</Text>
        {!!logs.data?.pending && <Text style={styles.badge}>{verification.PENDING}</Text>}
        <Action label="Catat penyiraman" icon="water-outline" disabled={!logs.data || !!logs.error || !!logs.data?.pending}
          onPress={() => {setMessage(''); setOpen(true);}}/>
        {!open && !!message && <Text accessibilityLiveRegion="polite" style={styles.muted}>{message}</Text>}
      </View>
      <Text accessibilityRole="header" style={styles.heading}>Riwayat Penyiraman</Text>
      {logs.isLoading && <Waiting/>}
      {logs.data?.items.length === 0 && <Text style={styles.muted}>Belum ada pencatatan.</Text>}
      {logs.data?.items.filter(log => log.source === source).map(log => <View key={log.id} style={styles.card}>
        <Text style={styles.heading}>{verification[log.verification_status] ?? log.verification_status}</Text>
        <Text style={styles.text}>{wib(log.occurred_at)}</Text>
        <Text style={styles.muted}>{log.source} · {log.recorded_via}{log.volume_ml !== null ? ' · ' + fmt(log.volume_ml) + ' mL' : ''}</Text>
        {!!log.note && <Text style={styles.muted}>{log.note}</Text>}
      </View>)}
      <View style={styles.wrap}>
        <Action label="Sebelumnya" secondary disabled={offset === 0} onPress={() => setOffset(offset - 20)}/>
        <Action label="Berikutnya" secondary disabled={!logs.data?.has_more} onPress={() => setOffset(offset + 20)}/>
      </View>
    </>}
    <Modal visible={open} transparent animationType="fade" onRequestClose={close}>
      <View style={local.overlay}><View accessibilityViewIsModal style={[styles.card, {width: '100%', maxWidth: 440}]}>
        <Text accessibilityRole="header" style={styles.heading}>Konfirmasi penyiraman manual</Text>
        <Text style={styles.text}>Tanaman {plant?.name} sudah disiram? Tindakan ini mencatat penyiraman di {source}.</Text>
        <Field label="Volume air (mL, opsional)" value={volume} onChangeText={setVolume} keyboardType="decimal-pad" maxLength={10} editable={!busy && !uncertain}/>
        <Field label="Catatan (opsional)" value={note} onChangeText={setNote} maxLength={200} editable={!busy && !uncertain}/>
        {!!message && <Text accessibilityRole="alert" style={styles.error}>{message}</Text>}
        <View style={styles.wrap}><Action label="Batal" secondary onPress={close} disabled={busy}/>
          <Action label={busy ? 'Menyimpan…' : uncertain ? 'Coba ulangi catatan' : 'Sudah disiram'} onPress={() => void record()} disabled={busy}/></View>
      </View></View>
    </Modal>
  </Page>;
}

const local = StyleSheet.create({
  focus: {backgroundColor: colors.dark, borderColor: colors.dark, gap: 12},
  gold: {color: colors.champagne, fontSize: 13}, white: {color: colors.paper, fontSize: 15},
  heroValue: {fontSize: 38, color: colors.paper, fontWeight: '800'},
  goldValue: {color: colors.champagne},
  predictionNumber: {borderLeftWidth: 1, borderLeftColor: '#6b6254', paddingLeft: 12},
  recommendation: {borderTopWidth: 1, borderColor: '#6b6254', paddingTop: 12, gap: 5},
  link: {flexDirection: 'row', alignItems: 'center', gap: 7, minHeight: 44},
  sensors: {borderRadius: 14, borderColor: colors.separator, borderWidth: 1, backgroundColor: colors.white, overflow: 'hidden'},
  sensor: {minHeight: 64, paddingHorizontal: 12, paddingVertical: 8},
  sensorBorder: {borderTopWidth: 1, borderTopColor: colors.separator},
  overlay: {flex: 1, padding: 18, alignItems: 'center', justifyContent: 'center', backgroundColor: '#241e1980'},
});
