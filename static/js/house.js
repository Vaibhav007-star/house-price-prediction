import { GeoPriceMap3D } from '/static/js/geo3d.js';

let map3d = null;

async function init() {
  map3d = new GeoPriceMap3D(
    document.getElementById('geo3d'),
    (msg) => { document.getElementById('hover3d').textContent = msg; }
  );

  const [m, geo] = await Promise.all([
    fetch('/api/metrics').then((r) => r.json()),
    fetch('/api/geo').then((r) => r.json()),
  ]);

  document.getElementById('kpiSales').textContent = m.total_sales.toLocaleString();
  document.getElementById('kpiR2').textContent = m.r2.toFixed(4);
  document.getElementById('kpiMed').textContent = `$${m.median_price.toLocaleString()}`;
  document.getElementById('kpiMape').textContent = `${m.mape_pct}%`;
  document.getElementById('kpiMae').textContent = `MAE $${m.mae.toLocaleString()}`;

  map3d.renderHomes(geo);

  new Chart(document.getElementById('impChart'), {
    type: 'bar',
    data: {
      labels: (m.top_features || []).map((f) => f.feature),
      datasets: [{ data: (m.top_features || []).map((f) => f.importance), backgroundColor: '#34d399', borderRadius: 5 }],
    },
    options: {
      responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { color: '#94a3b8' }, grid: { color: 'rgba(148,163,184,0.1)' } }, x: { ticks: { color: '#94a3b8' }, grid: { display: false } } },
    },
  });

  document.getElementById('valForm').addEventListener('submit', (e) => { e.preventDefault(); runPredict(); });
  document.getElementById('themeBtn').addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme');
    document.documentElement.setAttribute('data-theme', cur === 'dark' ? 'light' : 'dark');
  });

  await runPredict();
}

async function runPredict() {
  const payload = {
    sqft_living: Number(document.getElementById('sqft').value),
    grade: Number(document.getElementById('grade').value),
    bedrooms: Number(document.getElementById('beds').value),
    bathrooms: Number(document.getElementById('baths').value),
    yr_built: Number(document.getElementById('yr').value),
    waterfront: Number(document.getElementById('wf').value),
    lat: Number(document.getElementById('lat').value),
    long: Number(document.getElementById('lon').value),
  };

  const res = await fetch('/api/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).then((r) => r.json());

  document.getElementById('valOut').innerHTML = `
    <div style="font-size:12px;color:var(--text-muted)">Estimated Market Value</div>
    <div style="font-size:28px;font-weight:700;font-family:var(--font-mono);color:var(--emerald)">$${res.predicted_price.toLocaleString()}</div>
    <div style="font-family:var(--font-mono);font-size:12px;color:var(--text-muted)">$${res.price_per_sqft} / sqft</div>
  `;
}

init();
