const TOP_TICKERS = [
  {t: 'AAPL', name: 'Apple'}, {t: 'MSFT', name: 'Microsoft'}, {t: 'AMZN', name: 'Amazon'},
  {t: 'NVDA', name: 'NVIDIA'}, {t: 'GOOGL', name: 'Alphabet'}, {t: 'TSLA', name: 'Tesla'},
  {t: 'META', name: 'Meta Platforms'}, {t: 'JPM', name: 'JPMorgan'}, {t: 'BAC', name: 'Bank of America'},
  {t: 'WMT', name: 'Walmart'}, {t: 'DIS', name: 'Disney'}, {t: 'NFLX', name: 'Netflix'},
  {t: 'PYPL', name: 'PayPal'}, {t: 'INTC', name: 'Intel'}, {t: 'CSCO', name: 'Cisco'},
  {t: 'ADBE', name: 'Adobe'}, {t: 'ORCL', name: 'Oracle'}, {t: 'CRM', name: 'Salesforce'},
  {t: 'KO', name: 'Coca-Cola'}, {t: 'PEP', name: 'PepsiCo'}, {t: 'NKE', name: 'Nike'},
  {t: 'TSM', name: 'TSMC'}, {t: 'BABA', name: 'Alibaba'}, {t: 'UBER', name: 'Uber'},
];

// grid list (same as top tickers for now)
const TICKERS = TOP_TICKERS.slice();

function el(tag, cls, txt){const e=document.createElement(tag); if(cls) e.className=cls; if(txt) e.textContent=txt; return e}

async function postForecast(ticker){
  const horizon = parseInt(document.getElementById('horizon').value || '30');
  const include_news = document.getElementById('include_news').checked;
  const body = { ticker, horizon_days: horizon, include_news };
  const target = document.getElementById('forecast');
  target.innerHTML = 'Requesting forecast...';
  try{
    const resp = await fetch('/forecast', {method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)});
    if(!resp.ok) throw new Error(await resp.text());
    const json = await resp.json();
    renderForecast(json);
  }catch(err){
    target.innerHTML = `<div class='panel'><strong class='muted'>Error:</strong> ${err}</div>`;
  }
}

function renderForecast(data){
  const target = document.getElementById('forecast');
  const panel = el('div','panel');
  const title = el('div','result-row');
  title.appendChild(el('div','ticker', data.ticker));
  title.appendChild(el('div','muted', `horizon ${data.horizon_days}d`));
  panel.appendChild(title);

  const priceRow = el('div','result-row');
  priceRow.appendChild(el('div','muted','Current:'));
  priceRow.appendChild(el('div','price', data.current_price?.toFixed(2) ?? 'N/A'));
  priceRow.appendChild(el('div','muted','Expected:'));
  priceRow.appendChild(el('div','price', data.expected_price?.toFixed(2) ?? 'N/A'));
  panel.appendChild(priceRow);

  const bounds = el('div');
  bounds.innerHTML = `<div class='muted'>Lower / Upper:</div><div>${data.lower_bound?.toFixed(2) ?? 'N/A'} — ${data.upper_bound?.toFixed(2) ?? 'N/A'}</div>`;
  panel.appendChild(bounds);

  const conf = el('div','muted'); conf.textContent = `Confidence: ${(data.confidence*100).toFixed(1)}%`;
  panel.appendChild(conf);

  const expl = el('pre'); expl.style.whiteSpace='pre-wrap'; expl.textContent = data.explanation || '';
  panel.appendChild(el('h3', null, 'Explanation'));
  panel.appendChild(expl);

  // helper to render a possibly long list with a show-more toggle
  function renderListWithToggle(titleText, items, maxItems=4){
    if(!items || !items.length) return;
    panel.appendChild(el('h3', null, titleText));
    const ul = el('ul');
    const toShow = items.slice(0, maxItems);
    toShow.forEach(v=>{ const li=el('li'); li.textContent=v; ul.appendChild(li); });
    if(items.length > maxItems){
      const hiddenUl = el('ul'); hiddenUl.style.display='none';
      items.slice(maxItems).forEach(v=>{ const li=el('li'); li.textContent=v; hiddenUl.appendChild(li); });
      const toggle = el('button','btn','Show more'); toggle.style.marginTop='8px';
      toggle.onclick = ()=>{
        if(hiddenUl.style.display === 'none'){ hiddenUl.style.display='block'; toggle.textContent='Show less'; }
        else { hiddenUl.style.display='none'; toggle.textContent='Show more'; }
      };
      panel.appendChild(ul); panel.appendChild(hiddenUl); panel.appendChild(toggle);
    }else{
      panel.appendChild(ul);
    }
  }

  renderListWithToggle('Risks', data.risks || [], 4);
  renderListWithToggle('Notes', data.data_notes || [], 4);

  target.innerHTML=''; target.appendChild(panel);
}

function renderTickers(filter=''){
  const container = document.getElementById('tickers'); container.innerHTML='';
  const q = filter.trim().toLowerCase();
  const matches = TICKERS.filter(t=>!q || t.t.toLowerCase().includes(q) || t.name.toLowerCase().includes(q));
  matches.forEach(t=>{
    const card = el('div','stock-card');
    card.appendChild(el('div','ticker', t.t));
    card.appendChild(el('div','company', t.name));
    const btnRow = el('div','result-row');
    const btn = el('button','btn','Get Forecast');
    btn.onclick = ()=> postForecast(t.t);
    btnRow.appendChild(btn);
    card.appendChild(btnRow);
    container.appendChild(card);
  });

  // If user typed a filter that doesn't match known tickers, show a quick card allowing to fetch that ticker
  if(q){
    const qUpper = q.toUpperCase();
    const exactMatch = matches.find(m => m.t.toLowerCase() === q);
    if(!exactMatch){
      const card = el('div','stock-card');
      card.appendChild(el('div','ticker', qUpper));
      card.appendChild(el('div','company', 'Custom / lookup'));
      const btnRow = el('div','result-row');
      const btn = el('button','btn','Get Forecast');
      btn.onclick = ()=> postForecast(qUpper);
      btnRow.appendChild(btn);
      card.appendChild(btnRow);
      container.insertBefore(card, container.firstChild);
    }
  }
}

async function renderTopStocks(){
  const container = document.getElementById('top-stocks');
  if(!container) return;
  container.innerHTML = '';
  const show = TOP_TICKERS.slice(0,12);
  // fetch all quotes in parallel to avoid sequential rate/latency issues
  const promises = show.map(t => fetch(`/quote?ticker=${encodeURIComponent(t.t)}`).then(r => ({t, r})).catch(e => ({t, r: null})));
  const settled = await Promise.allSettled(promises);
  const results = [];
  for(const s of settled){
    if(s.status !== 'fulfilled' || !s.value) continue;
    const { t, r } = s.value;
    try{
      if(!r || !r.ok) continue;
      const j = await r.json();
      const cur = j.current; const prev = j.previous;
      if(cur == null || !Number.isFinite(cur)) continue;
      results.push({ ticker: t.t, name: t.name, current: cur, previous: prev });
    }catch(e){
      continue;
    }
  }

  // Only show badges when we have at least 5 valid quotes, otherwise show none (per preference)
  if(results.length < 5) return;

  results.slice(0,5).forEach(item => {
    const badge = el('div','stock-badge');
    const tickerEl = el('div','badge-ticker', item.ticker);
    const companyEl = el('div','badge-company', item.name);
    const priceEl = el('div','badge-price', item.current.toFixed(2));
    badge.appendChild(tickerEl); badge.appendChild(companyEl); badge.appendChild(priceEl);
    badge.onclick = ()=> postForecast(item.ticker);
    if(item.previous != null){
      if(item.current > item.previous) priceEl.classList.add('price-up');
      else if(item.current < item.previous) priceEl.classList.add('price-down');
    }
    container.appendChild(badge);
  });
}

document.getElementById('search').addEventListener('input', (e)=> renderTickers(e.target.value));
document.addEventListener('DOMContentLoaded', ()=> renderTickers());
document.getElementById('search').addEventListener('keydown', (e)=>{
  if(e.key === 'Enter'){
    const val = e.target.value.trim().toUpperCase();
    if(val) postForecast(val);
  }
});
document.addEventListener('DOMContentLoaded', ()=>{ renderTickers(); renderTopStocks(); });

let forecastChart = null;
let lastPayload = null;

function updateChart(payload){
  const ctx = document.getElementById('forecastChart').getContext('2d');
  // prepare series
  // convert ISO dates to Date objects for Chart.js time scale
  const history = (payload.price_history || []).map(p=>({x: new Date(p.timestamp ?? p.date), y: p.close}));
  const forecast = (payload.forecast_series || []).map(s=>({x: new Date(s.date), y: s.p50 ?? s.expected}));
  const lower = (payload.forecast_series || []).map(s=>({x: new Date(s.date), y: s.p10 ?? s.lower}));
  const upper = (payload.forecast_series || []).map(s=>({x: new Date(s.date), y: s.p90 ?? s.upper}));

  // read toggles
  const showHistory = document.getElementById('toggle-history')?.checked ?? true;
  const showMedian = document.getElementById('toggle-median')?.checked ?? true;
  const showBand = document.getElementById('toggle-band')?.checked ?? true;
  const showSims = document.getElementById('toggle-simpaths')?.checked ?? true;

  const datasets = [];
  if(history.length && showHistory){
    datasets.push({label:'History', data: history, borderColor:'#6ab04c', backgroundColor:'rgba(106,176,76,0.06)', tension:0.2, pointRadius:2});
  }
  // sample simulation paths (thin, translucent lines)
  if(payload.forecast_paths && payload.forecast_series && showSims){
    const dates = (payload.forecast_series || []).map(s=>s.date);
    const maxSims = 6; // limit number of sample paths plotted for clarity
    (payload.forecast_paths || []).slice(0, maxSims).forEach((path,idx)=>{
      const dataPoints = dates.map((d,i)=>({x:new Date(d), y: path[i]}));
      // give sims empty label so they don't clutter the legend
      datasets.push({label:'', data: dataPoints, borderColor:'rgba(255,255,255,0.06)', borderWidth:1, pointRadius:0, tension:0.15, fill:false});
    });
    if((payload.forecast_paths || []).length > maxSims){
      // add a small legend entry indicating more sims exist
      datasets.push({label:`+${(payload.forecast_paths||[]).length - maxSims} more sims`, data: [], borderColor:'rgba(255,255,255,0.02)', borderWidth:0, pointRadius:0, fill:false});
    }
  }
  if(forecast.length){
    // median expected
    if(showMedian) datasets.push({label:'Median Forecast', data: forecast, borderColor:'#00c853', borderDash:[6,4], tension:0.2, fill:false});
    // shaded band is drawn as two datasets (lower then upper) and using fill between them
    if(showBand){
      datasets.push({label:'Lower (10th)', data: lower, borderColor:'rgba(255,99,132,0.12)', backgroundColor:'rgba(255,99,132,0.04)', tension:0.1, pointRadius:0, fill:'+1'});
      datasets.push({label:'Upper (90th)', data: upper, borderColor:'rgba(54,162,235,0.12)', backgroundColor:'rgba(54,162,235,0.04)', tension:0.1, pointRadius:0, fill:false});
    }
  }

  // current and predicted markers
  if(payload.current_price && history.length && showHistory){
    const lastX = history[history.length-1].x;
    datasets.push({label:'Current', data:[{x:lastX,y:payload.current_price}], backgroundColor:'#001214', borderColor:'#fff', pointRadius:6, showLine:false});
  }
  if(payload.expected_price && forecast.length && showMedian){
    const lastFx = forecast[forecast.length-1].x;
    datasets.push({label:'Predicted', data:[{x:lastFx,y:payload.expected_price}], backgroundColor:'#00c853', borderColor:'#00c853', pointRadius:6, showLine:false});
  }

  if(forecastChart){
    forecastChart.data.datasets = datasets;
    forecastChart.update();
    return;
  }

  forecastChart = new Chart(ctx, {
    type: 'line',
    data: { datasets },
    options: {
      maintainAspectRatio: false,
      scales: {
        x: { type: 'time', time: { unit: 'day' }, ticks: { color: '#9aa6b2' } },
        y: { ticks: { color: '#9aa6b2' } }
      },
      plugins: {
        legend: {
          labels: {
            color: '#e6eef6',
            // hide entries with empty label (sample paths)
            filter: function(item, chart) { return item.text && item.text.trim() !== ''; }
          }
        }
      }
    }
  });
}

// integrate chart update into renderForecast
const _renderForecast = renderForecast;
renderForecast = function(data){
  lastPayload = data;
  _renderForecast(data);
  try{ updateChart(data); }catch(e){ console.warn('chart update failed', e); }
};

// wire toggle listeners to re-render chart when toggles change
document.addEventListener('DOMContentLoaded', ()=>{
  ['toggle-history','toggle-median','toggle-band','toggle-simpaths'].forEach(id=>{
    const el = document.getElementById(id);
    if(el) el.addEventListener('change', ()=>{ if(lastPayload) updateChart(lastPayload); });
  });
});
