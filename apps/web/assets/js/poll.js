export function createPoller({schedule = setTimeout, cancel = clearTimeout, hidden = () => document.hidden} = {}) {
  let active = null;

  function stop() {
    if (!active) return;
    active.controller.abort();
    cancel(active.timer);
    active = null;
  }

  async function tick(run) {
    if (active !== run || hidden() || run.running) return;
    run.running = true;
    let succeeded = false;
    try {
      succeeded = await run.task(run.controller.signal) !== false;
    } catch {
      // A failed cycle is retried with bounded backoff. Tasks present their own errors.
    } finally {
      run.running = false;
      if (active === run && !hidden()) {
        run.failures = succeeded ? 0 : Math.min(run.failures + 1, 4);
        const backoff = Math.min(run.interval * (2 ** run.failures), Math.max(60000, run.interval));
        run.timer = schedule(() => tick(run), backoff);
      }
    }
  }

  function start(task, interval) {
    stop();
    const run = {task, interval, controller: new AbortController(), running: false, failures: 0, timer: null};
    active = run;
    return tick(run);
  }

  function visibility() {
    if (!active) return;
    if (hidden()) cancel(active.timer);
    else {
      cancel(active.timer);
      tick(active);
    }
  }

  return {start, stop, visibility};
}
