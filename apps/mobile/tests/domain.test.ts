import assert from 'node:assert/strict';
import test from 'node:test';
import {baseUrl, client, type Notice, type Reading, type Threshold} from '../src/api.ts';
import {chartPoints, csv, destination, fmt, pushReference, telegramLink, thresholdDraft, wib} from '../src/domain.ts';

const fixture: Reading = {id: 3, timestamp: '2026-08-01T17:05:00Z', received_at: '2026-08-01T17:05:00Z',
  source: 'SIMULASI', quality: 'VALID', device_id: '=unsafe,"csv"', soil_adc: 0, soil_moisture_pct: 0,
  temperature_c: 30, humidity_pct: 67};
const threshold: Threshold = {config_version: 2, soil_min_pct: 30, temperature_min_c: 20, temperature_max_c: 35,
  temperature_enabled: true, humidity_min_pct: 50, humidity_max_pct: 85, humidity_enabled: true};
const fields = Object.fromEntries(Object.entries(threshold).map(([key, value]) => [key, String(value)]));
const flags = {temperature: true, humidity: true};

test('display preserves zero, null and Asia/Jakarta date rollover', () => {
  assert.equal(fmt(0), '0');
  assert.equal(fmt(null), '—');
  assert.match(wib(fixture.timestamp), /2 Agu 2026.*00.05.*WIB/);
  assert.equal(wib('invalid'), '—');
});

test('history sorts timestamps and keeps gaps for invalid and missing measures', () => {
  const invalid = {...fixture, timestamp: '2026-08-01T17:10:00Z', quality: 'INVALID'} as const;
  assert.deepEqual(chartPoints([invalid, fixture], 'soil_moisture_pct').map(row => row.value), [0, null]);
  assert.equal(chartPoints([{...fixture, humidity_pct: null}], 'humidity_pct')[0]?.value, null);
});

test('CSV includes actual mode, escapes formula-like text, and preserves zero', () => {
  const file = csv([fixture]);
  assert.match(file, /^\uFEFFtimestamp/);
  assert.ok(file.includes(`"'=unsafe,""csv""",0,0,30,67,"VALID","SIMULASI"\r\n`));
});

test('threshold validation matches backend boundaries, precision and ordering', () => {
  const value = thresholdDraft(threshold, {...fields, temperature_min_c: '-4,5', humidity_min_pct: '0'}, flags);
  assert.equal(value.temperature_min_c, -4.5);
  assert.equal(value.humidity_min_pct, 0);
  assert.equal(value.config_version, 2);
  assert.equal(value.humidity_enabled, true);
  const fromServer = {...threshold, plant_id: 42, updated_at: fixture.timestamp, created_at: fixture.timestamp};
  assert.deepEqual(thresholdDraft(fromServer, fields, flags), threshold);
  for (const [field, value] of [['soil_min_pct', '0'], ['soil_min_pct', '30.5'], ['temperature_max_c', '1e2'],
    ['humidity_min_pct', '90'],
    ['temperature_max_c', '19.98']] as const) {
    assert.throws(() => thresholdDraft(threshold, {...fields, [field]: value}, flags));
  }
});

test('accepts only known push references and Telegram deep links', () => {
  assert.deepEqual(pushReference({eventId: 5, source: 'REAL', url: 'https://example.test'}), {eventId: 5, source: 'REAL'});
  for (const payload of [null, {}, {eventId: '5', source: 'REAL'}, {eventId: 0, source: 'REAL'},
    {eventId: 1.2, source: 'SIMULASI'}, {eventId: 5, source: 'staging'}, {eventId: Infinity, source: 'REAL'}]) {
    assert.equal(pushReference(payload), null);
  }
  assert.equal(telegramLink('https://t.me/PlantIQBot?start=a_B-0'), 'https://t.me/PlantIQBot?start=a_B-0');
  for (const url of ['https://t.me.evil.test/PlantIQBot?start=a_B-0', 'https://t.me/PlantIQBot?start=x&bad=y',
    'http://t.me/PlantIQBot?start=a_B-0', 'plant://example.test']) assert.equal(telegramLink(url), null);
  const event = {parameter: 'soil', event_type: 'EARLY_WARNING'} as Notice;
  assert.equal(destination(event), 'Prediksi');
  assert.equal(destination({...event, parameter: 'device'}), 'Device');
  assert.equal(destination({...event, event_type: 'RECOVERY'}), 'Watering');
  assert.equal(destination({...event, event_type: 'LOW_MOISTURE'}), 'Beranda');
});

test('API origin rejects cleartext release and unsafe or nonlocal URLs', () => {
  assert.equal(baseUrl('https://plants.example.test', false), 'https://plants.example.test');
  assert.equal(baseUrl('http://10.0.2.2:18707', true), 'http://10.0.2.2:18707');
  assert.throws(() => baseUrl('http://10.0.2.2:18707', false));
  for (const url of ['http://public.example.test', 'https://a.b/some/path', 'https://user:password@a.b', 'https://a.b/?foo=bar']) {
    assert.throws(() => baseUrl(url, true));
  }
});

test('401 clears authenticated scope while network failure is reported separately', async context => {
  const request = context.mock.method(globalThis, 'fetch', async () =>
    new Response(JSON.stringify({error: {code: 'AUTH_REQUIRED'}}), {status: 401}));
  const onExpired = context.mock.fn();
  const api = client('https://plants.example.test', 'fixture', onExpired);
  await assert.rejects(api('/auth/me'), {code: 'AUTH_REQUIRED', status: 401});
  assert.equal(onExpired.mock.callCount(), 1);
  const [url, options] = request.mock.calls[0]!.arguments as unknown as [string, RequestInit];
  assert.equal(url, 'https://plants.example.test/api/v1/auth/me');
  assert.equal(new Headers(options.headers).get('Authorization'), 'Bearer fixture');
  assert.equal(options.redirect, 'error');
  request.mock.mockImplementation(async () => {throw new TypeError('offline');});
  await assert.rejects(api('/auth/me'), {code: 'NETWORK', status: 0});
  assert.equal(onExpired.mock.callCount(), 1);
});
