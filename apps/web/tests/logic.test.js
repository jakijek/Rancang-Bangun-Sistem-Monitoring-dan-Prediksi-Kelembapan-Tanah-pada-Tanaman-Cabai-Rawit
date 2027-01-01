import assert from 'node:assert/strict';
import test from 'node:test';
import {ApiError, createAPI, describeError} from '../assets/js/api.js';
import {buildCSV, chartPoints, csvCell, csvName, dateFilter, fmt, localTime, routeFrom,
  sensorPresentation, sourceFor} from '../assets/js/data.js';
import {createPoller} from '../assets/js/poll.js';

const timestamp = '2026-12-29T18:36:10.000Z';

test('formats API timestamps in WIB and separates zero from missing data', () => {
  assert.match(localTime(timestamp), /30 Des 2026.*01[.:]36[.:]10 WIB/);
  assert.equal(localTime(null), '—');
  assert.equal(fmt(null), '—');
  assert.equal(fmt(0), '0');
  assert.equal(fmt(31.25), '31,25');
  assert.equal(fmt(NaN), '—');
});

test('validates inclusive WIB filter inputs and rejects reversed or rolled dates', () => {
  assert.deepEqual(dateFilter('2026-12-30T01:36', '2026-12-30T07:00'), {
    start: '2026-12-29T18:36:00.000Z', end: '2026-12-30T00:00:00.000Z',
  });
  assert.throws(() => dateFilter('2026-12-30T01:36', '2026-12-29T07:00'));
  assert.throws(() => dateFilter('2026-02-30T01:36', ''));
  assert.equal(routeFrom('#history'), 'history');
  assert.equal(routeFrom('#new-route'), 'dashboard');
});

test('keeps sensor provenance distinct and marks conflicting mode unknown', () => {
  assert.equal(sourceFor({mode: 'REAL', source: 'REAL'}, [{source: 'REAL'}]), 'REAL');
  assert.equal(sourceFor({mode: 'SIMULATION', source: 'SIMULASI'}, []), 'SIMULASI');
  assert.equal(sourceFor({mode: 'SIMULATION', source: 'SIMULASI'}, [{source: 'REAL'}]), null);
  assert.equal(sourceFor({}, []), null);
});

test('renders stale, invalid and disconnected state without substituting values', () => {
  const valid = {soil_moisture_pct: 0, device_id: 'test'};
  const data = {latest_valid: valid, latest_received: {quality: 'INVALID', device_id: 'test'},
    latest_valid_state: {freshness: 'STALE'}, devices: [{status: 'OFFLINE', device_id: 'test'}]};
  assert.equal(sensorPresentation(data, true).reading, valid);
  assert.match(sensorPresentation(data, true).quality, /tidak valid.*pembaruan gagal/);
  assert.equal(sensorPresentation(data).connection, 'Offline');
  assert.equal(sensorPresentation({...data, latest_received: valid}).quality, 'Data terakhir · stale');
});

test('charts are chronological with explicit gaps and nonfabricated null values', () => {
  const later = '2026-12-29T18:56:10.000Z';
  const rows = [{timestamp: later, quality: 'INVALID', humidity_pct: 42},
    {timestamp, quality: 'VALID', humidity_pct: 0}];
  const points = chartPoints(rows, 'humidity_pct');
  assert.deepEqual(points, [
    {x: Date.parse(timestamp), y: 0}, {x: Date.parse(timestamp) + 1, y: null},
    {x: Date.parse(later), y: null},
  ]);
});

test('CSV preserves UTC and numeric types, escapes quotes/newlines and protects text formulas', () => {
  assert.equal(csvCell('=2+3'), '"\'=2+3"');
  assert.equal(csvCell('  @text'), '"\'  @text"');
  assert.equal(csvCell('A,"B"\nC'), '"A,""B""\nC"');
  assert.equal(csvCell(-4), '-4');
  assert.equal(csvCell(null), '');
  const csv = buildCSV([{timestamp, device_id: '=text', humidity_pct: 0, quality: 'VALID', source: 'REAL'}]);
  assert.match(csv, /^\uFEFFtimestamp,device_id,soil_adc,soil_moisture_pct,temperature_c,humidity_pct,quality,source\r\n/);
  assert.ok(csv.includes(timestamp));
  assert.ok(csv.includes(',0,"VALID","REAL"'));
  assert.equal(csvName('../../Cabai', {offset: 15, limit: 15, end: timestamp}, 'REAL'), 'plantiq-Cabai-real-awal_2026-12-29-halaman-2.csv');
});

test('API creates bounded queries, rejects malformed pages and normalizes failures', async () => {
  const observed = [];
  const api = createAPI({base: '/api/v1', token: () => 'fixture', unauthorised: () => {},
    transport: async (url, options) => {
      observed.push({url, options});
      return Response.json({items: [], limit: 15, offset: 15, has_more: false});
    }});
  const page = await api.history(2, {device_id: 4, limit: 15, offset: 15, start: timestamp});
  assert.equal(page.has_more, false);
  assert.match(observed[0].url, /\/plants\/2\/readings\?device_id=4&limit=15&offset=15&start=/);
  assert.equal(observed[0].options.headers.Authorization, 'Bearer fixture');
  assert.equal(observed[0].options.cache, 'no-store');
  const bad = createAPI({base: '/api/v1', token: () => null, unauthorised: () => {},
    transport: async () => Response.json({items: [], limit: 15, offset: 0})});
  await assert.rejects(bad.history(2, {limit: 15, offset: 0}), {kind: 'schema'});
  assert.match(describeError(new ApiError('network')), /terganggu/);
  assert.match(describeError(new ApiError('http', 403)), /ditolak/);
  assert.throws(() => createAPI({base: '//another.test', token: () => null, unauthorised: () => {}}));
});

test('API invalidates authenticated 401 only, preserves cancellation and enforces a timeout', async () => {
  const invalid = [];
  const api = createAPI({base: '/api/v1', token: () => 'fixture', unauthorised: value => invalid.push(value),
    transport: async () => new Response(null, {status: 401})});
  await assert.rejects(api.login('fixture', 'fixture'), {status: 401});
  assert.deepEqual(invalid, []);
  await assert.rejects(api.me(), {status: 401});
  assert.deepEqual(invalid, ['fixture']);
  const slow = createAPI({base: '/api/v1', token: () => null, unauthorised: () => {}, timeout: 1,
    transport: async (_url, {signal}) => new Promise((_, reject) => {
      const keepAlive = setTimeout(() => {}, 100);
      signal.addEventListener('abort', () => {clearTimeout(keepAlive); reject(signal.reason);}, {once: true});
    })});
  await assert.rejects(slow.me(), {kind: 'timeout'});
});

test('polling cancels superseded runs, does not overlap and backs off transient errors', async () => {
  const queue = new Map();
  let id = 0;
  let hidden = false;
  let oldSignal;
  let release;
  const first = new Promise(resolve => { release = resolve; });
  const poll = createPoller({hidden: () => hidden, schedule: (fn, delay) => {
    queue.set(++id, {fn, delay}); return id;
  }, cancel: key => queue.delete(key)});
  const previous = poll.start(signal => { oldSignal = signal; return first; }, 1000);
  poll.visibility();
  assert.equal(queue.size, 0);
  await poll.start(async () => false, 1000);
  assert.equal(oldSignal.aborted, true);
  release(true);
  await previous;
  assert.equal(queue.size, 1);
  assert.equal([...queue.values()][0].delay, 2000);
  hidden = true;
  poll.visibility();
  assert.equal(queue.size, 0);
  hidden = false;
  poll.visibility();
  await Promise.resolve();
  assert.equal(queue.size, 1);
  poll.stop();
  assert.equal(queue.size, 0);
});
