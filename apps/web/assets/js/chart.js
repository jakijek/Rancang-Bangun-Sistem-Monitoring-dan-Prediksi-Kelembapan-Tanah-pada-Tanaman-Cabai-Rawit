import {axisTime, chartPoints, fmt, localTime} from './data.js';

export function createChart(root) {
  let instance = null;
  let key = '';
  const canvas = root.querySelector('canvas');
  const empty = root.querySelector('[data-chart="empty"]');

  function clear(message) {
    instance?.destroy();
    instance = null;
    key = '';
    canvas.hidden = true;
    empty.hidden = false;
    empty.textContent = message;
  }

  function render(rows, metric, {hours, staleAfter, pending, forecast}) {
    const points = chartPoints(rows, metric.key, staleAfter);
    const estimate = metric.key === 'soil_moisture_pct' && forecast && Number.isFinite(forecast.predicted_soil_moisture_pct) ?
      {x: Date.parse(forecast.target_timestamp), y: forecast.predicted_soil_moisture_pct} : null;
    if (!points.some(point => point.y !== null)) {
      clear(pending ? 'Memuat grafik…' : 'Belum ada pembacaan valid untuk rentang ini.');
      return;
    }
    if (!globalThis.Chart) {
      clear('Grafik tidak dapat dimuat. Data tersedia di tabel.');
      return;
    }
    const signature = JSON.stringify([metric.key, hours, points, estimate]);
    if (signature === key) return;
    key = signature;
    empty.hidden = true;
    canvas.hidden = false;
    canvas.setAttribute('aria-label', 'Grafik ' + metric.label + ', ' + metric.unit + ', waktu WIB');
    const limits = metric.key === 'temperature_c' ? {suggestedMin: 0, suggestedMax: 40} :
      metric.key === 'light_lux' ? {suggestedMin: 0, suggestedMax: 10000} : {min: 0, max: 100};
    const dataset = {
      label: metric.label, data: points, parsing: false, borderColor: '#9f7b42', borderWidth: 2.4,
      pointRadius: points.filter(point => point.y !== null).length === 1 ? 4 : 0,
      pointHoverRadius: 4, spanGaps: false, fill: 'origin',
      backgroundColor({chart}) {
        const area = chart.chartArea;
        if (!area) return '#c1a36833';
        const shades = chart.ctx.createLinearGradient(0, area.top, 0, area.bottom);
        shades.addColorStop(0, '#c1a36855');
        shades.addColorStop(1, '#c1a36806');
        return shades;
      },
    };
    const scales = {
      x: {type: 'linear', bounds: 'data', grid: {display: false},
        ...(!estimate && points[0].x === points.at(-1).x ? {min: points[0].x - 1000, max: points[0].x + 1000} : {}),
        ticks: {maxTicksLimit: 5, color: '#746f66', callback: value => axisTime(value, hours > 24)}},
      y: {...limits, grid: {color: '#e7e5e2'}, ticks: {maxTicksLimit: 5, color: '#746f66', callback: fmt}},
    };
    const tooltip = {callbacks: {
      title: items => localTime(items[0]?.parsed.x),
      label: item => (item.datasetIndex === 1 ? 'Prediksi ' + forecast.source : metric.label) + ': ' + fmt(item.parsed.y) + ' ' + metric.unit,
    }};
    const datasets = estimate ? [dataset, {label: 'Prediksi ' + forecast.source, data: [estimate], parsing: false,
      showLine: false, pointRadius: 6, pointHoverRadius: 8, pointStyle: 'triangle', pointBackgroundColor: '#634d28'}] : [dataset];
    if (instance) {
      instance.data.datasets = datasets;
      instance.options.scales = scales;
      instance.options.plugins.tooltip = tooltip;
      instance.update('none');
    } else {
      instance = new globalThis.Chart(canvas, {type: 'line', data: {datasets}, options: {
        responsive: true, maintainAspectRatio: false, animation: false, scales,
        interaction: {mode: 'nearest', axis: 'x', intersect: false},
        plugins: {legend: {display: false}, tooltip},
      }});
    }
  }

  return {render, clear, destroy: () => instance?.destroy()};
}
