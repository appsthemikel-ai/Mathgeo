const $ = (q) => document.querySelector(q);
const $$ = (q) => [...document.querySelectorAll(q)];

// Theme & language
const langSel = $('#lang');
const themeToggle = $('#themeToggle');
const state = { lang: 'es', theme: (localStorage.getItem('theme')||'light') };
document.documentElement.setAttribute('data-theme', state.theme);
langSel.value = (localStorage.getItem('lang')||'es');
state.lang = langSel.value;
themeToggle.addEventListener('click', () => {
  state.theme = state.theme === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', state.theme);
  localStorage.setItem('theme', state.theme);
});
langSel.addEventListener('change', () => {
  state.lang = langSel.value;
  localStorage.setItem('lang', state.lang);
});

// Navigation
function showView(name){ $$('.view').forEach(v => v.classList.remove('active')); const el = $(`#view-${name}`); if(el) el.classList.add('active'); }
$$('nav button').forEach(b => b.addEventListener('click', () => { showView(b.getAttribute('data-view')); }));
$$('[data-view-link]')?.forEach?.(b => b.addEventListener('click', () => { showView(b.getAttribute('data-view-link')); }));

// Graphing
async function saveHistory(category, input, output){
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category, input, output, language: state.lang })}); }catch(e){}
}

$('#btn-plot').addEventListener('click', async () => {
  const functions = $('#graph-functions').value.split(';').map(s => s.trim()).filter(Boolean);
  const xmin = parseFloat($('#graph-xmin').value);
  const xmax = parseFloat($('#graph-xmax').value);
  const res = await fetch('/graph/functions', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ functions, xmin, xmax })});
  const data = await res.json();
  if (data.image_base64) $('#graph-img').src = 'data:image/png;base64,' + data.image_base64;
  saveHistory('graph', {functions, xmin, xmax}, data);
});
$('#btn-save').addEventListener('click', async () => {
  const functions = $('#graph-functions').value.split(';').map(s => s.trim()).filter(Boolean);
  const xmin = parseFloat($('#graph-xmin').value);
  const xmax = parseFloat($('#graph-xmax').value);
  const res = await fetch('/graph/save', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ functions, xmin, xmax, filename: 'grafica.png' })});
  const data = await res.json();
  alert('Guardado en: ' + data.path);
});

// Export buttons
$('#btn-export-graph').addEventListener('click', async () => {
  const functions = $('#graph-functions').value.split(';').map(s => s.trim()).filter(Boolean);
  const xmin = parseFloat($('#graph-xmin').value);
  const xmax = parseFloat($('#graph-xmax').value);
  const output = { preview: $('#graph-img').src || null };
  const body = { record: { created_at: new Date().toISOString(), category: 'graph', input: {functions, xmin, xmax}, output, language: state.lang } };
  const res = await fetch('/history/export_single', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) });
  const data = await res.json();
  alert('PDF: ' + data.path);
});

// Math
$$('#view-math .row button').forEach(btn => btn.addEventListener('click', async () => {
  const expr = $('#math-expr').value.replace('^','**');
  const op = btn.getAttribute('data-op');
  const payload = { expr, include_steps:true, include_preview:true };
  const res = await fetch('/math/' + op, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
  const data = await res.json();
  $('#math-output').textContent = JSON.stringify(data, null, 2);
  if (data.preview_base64) $('#math-preview').src = 'data:image/png;base64,' + data.preview_base64;
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'math', input:{op, expr}, output:data, language: state.lang })}); }catch(e){}
}));

$('#math-explain').addEventListener('click', async () => {
  const expr = $('#math-expr').value.replace('^','**');
  const op = $('#math-explain-op').value;
  const body = { op, expr };
  const res = await fetch('/explain', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) });
  const data = await res.json();
  $('#math-steps').textContent = (data.steps||[]).join('\n');
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'explain', input:{op, expr}, output:data, language: state.lang })}); }catch(e){}
});

$('#math-export').addEventListener('click', async () => {
  const expr = $('#math-expr').value;
  const output = JSON.parse($('#math-output').textContent || '{}');
  const body = { record: { created_at: new Date().toISOString(), category: 'math', input: {expr}, output, language: state.lang } };
  const res = await fetch('/history/export_single', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) });
  const data = await res.json();
  alert('PDF: ' + data.path);
});

// Physics
async function loadFormulas(){
  const res = await fetch('/physics/formulas');
  const map = await res.json();
  const sel = $('#phys-formula'); sel.innerHTML = '';
  Object.keys(map).forEach(k => { const opt = document.createElement('option'); opt.value = k; opt.textContent = k; sel.appendChild(opt); });
}
loadFormulas();
$('#phys-solve').addEventListener('click', async () => {
  const formula_key = $('#phys-formula').value;
  const target = $('#phys-target').value || 'F';
  const useUnits = $('#phys-use-units').checked;
  const target_unit = $('#phys-target-unit').value || null;
  if (!useUnits){
    const assignments = {};
    $('#phys-assign').value.split(';').map(s=>s.trim()).filter(Boolean).forEach(p=>{ const [k,v] = p.split('='); assignments[k.trim()] = parseFloat(v); });
    const res = await fetch('/physics/solve', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ formula_key, target, assignments, target_unit })});
    const data = await res.json();
    $('#phys-output').textContent = JSON.stringify(data, null, 2);
    return;
  }
  const assignments = {};
  $('#phys-assign').value.split(';').map(s=>s.trim()).filter(Boolean).forEach(p=>{ const [k,unitVal] = p.split('='); const [val,unit] = unitVal.trim().split(/\s+/); assignments[k.trim()] = { value: parseFloat(val), unit: unit }; });
  const res = await fetch('/physics/solve_with_units', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ formula_key, target, assignments, target_unit })});
  const data = await res.json();
  $('#phys-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'physics', input:{ formula_key, target, useUnits, target_unit, raw: $('#phys-assign').value }, output:data, language: state.lang })}); }catch(e){}
});

$('#phys-export').addEventListener('click', async () => {
  const formula_key = $('#phys-formula').value;
  const target = $('#phys-target').value;
  const output = JSON.parse($('#phys-output').textContent || '{}');
  const body = { record: { created_at: new Date().toISOString(), category: 'physics', input: {formula_key, target}, output, language: state.lang } };
  const res = await fetch('/history/export_single', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) });
  const data = await res.json();
  alert('PDF: ' + data.path);
});

// OCR
function fileToBase64(file){ return new Promise((resolve,reject)=>{ const r=new FileReader(); r.onload=()=>resolve(r.result.split(',')[1]); r.onerror=reject; r.readAsDataURL(file); }); }
$('#ocr-run').addEventListener('click', async () => {
  const f = $('#ocr-file').files[0]; if(!f) return alert('Selecciona una imagen');
  const image_base64 = await fileToBase64(f);
  const res = await fetch('/ocr/extract', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ image_base64, lang: state.lang==='es'?'spa':'eng' })});
  const data = await res.json();
  $('#ocr-output').textContent = data.text || '(sin texto)';
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'ocr', input:{ lang: state.lang }, output:data, language: state.lang })}); }catch(e){}
});

// OCR camera capture
let mediaStream;
$('#ocr-start-camera').addEventListener('click', async () => {
  try {
    mediaStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false });
    $('#ocr-video').srcObject = mediaStream;
  } catch (e) { alert('No se pudo acceder a la cámara'); }
});

$('#ocr-capture').addEventListener('click', async () => {
  const video = $('#ocr-video');
  if (!video || !video.srcObject) return alert('Enciende la cámara primero');
  const canvas = document.createElement('canvas');
  canvas.width = video.videoWidth || 640;
  canvas.height = video.videoHeight || 480;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  const dataUrl = canvas.toDataURL('image/png');
  const image_base64 = dataUrl.split(',')[1];
  const res = await fetch('/ocr/extract', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ image_base64, lang: state.lang==='es'?'spa':'eng' })});
  const data = await res.json();
  $('#ocr-output').textContent = data.text || '(sin texto)';
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'ocr', input:{ source:'camera' }, output:data, language: state.lang })}); }catch(e){}
});

// Natural language
$('#nl-run').addEventListener('click', async () => {
  const query = $('#nl-query').value;
  const res = await fetch('/nl/solve', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ query, language: state.lang })});
  const data = await res.json();
  $('#nl-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'nl', input:{ query }, output:data, language: state.lang })}); }catch(e){}
});

// History
$('#hist-refresh').addEventListener('click', async () => {
  const res = await fetch('/history');
  const data = await res.json();
  $('#hist-list').textContent = JSON.stringify(data, null, 2);
  $('#home-history').textContent = JSON.stringify(data.slice(-5), null, 2);
});
$('#hist-export').addEventListener('click', async () => {
  const res = await fetch('/history/export');
  const data = await res.json();
  alert('Exportado a: ' + data.path);
});

// Bottom nav
$('#nav-home').addEventListener('click', () => { showView('home'); $('#hist-refresh').click(); });
$('#nav-camera').addEventListener('click', async () => { showView('ocr'); });
$('#nav-settings').addEventListener('click', () => { showView('settings'); $('#settings-lang').value = state.lang; });

// Settings view
$('#settings-lang').addEventListener('change', () => { langSel.value = $('#settings-lang').value; langSel.dispatchEvent(new Event('change')); });
$('#settings-theme').addEventListener('click', () => { themeToggle.click(); });

// Initial history load on home
window.addEventListener('load', () => { $('#hist-refresh').click(); });

// QA
$('#qa-ask').addEventListener('click', async () => {
  const question = $('#qa-q').value;
  const language = $('#qa-lang').value;
  const res = await fetch('/qa', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ question, language })});
  const data = await res.json();
  $('#qa-a').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'qa', input:{ question, language }, output:data, language })}); }catch(e){}
});

// Algebra
$('#alg-solve').addEventListener('click', async () => {
  const variables = $('#alg-vars').value.split(',').map(s=>s.trim()).filter(Boolean);
  const equations = $('#alg-eqs').value.split(';').map(s=>s.trim()).filter(Boolean);
  const res = await fetch('/algebra/linear_system', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ variables, equations })});
  const data = await res.json();
  $('#alg-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'algebra', input:{ variables, equations }, output:data, language: state.lang })}); }catch(e){}
});

// Geometry
$('#geo-area').addEventListener('click', async () => {
  const shape = $('#geo-shape').value;
  const params = JSON.parse($('#geo-params').value || '{}');
  const res = await fetch('/geometry/area', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ shape, params })});
  const data = await res.json();
  $('#geo-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'geometry', input:{ op:'area', shape, params }, output:data, language: state.lang })}); }catch(e){}
});
$('#geo-volume').addEventListener('click', async () => {
  const shape = $('#geo-shape').value;
  const params = JSON.parse($('#geo-params').value || '{}');
  const res = await fetch('/geometry/volume', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ shape, params })});
  const data = await res.json();
  $('#geo-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'geometry', input:{ op:'volume', shape, params }, output:data, language: state.lang })}); }catch(e){}
});

// Statistics
$('#stats-summary').addEventListener('click', async () => {
  const dataArr = ($('#stats-data').value || '').split(',').map(s=>s.trim()).filter(Boolean).map(Number);
  const res = await fetch('/stats/summary', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ data: dataArr })});
  const data = await res.json();
  $('#stats-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'statistics', input:{ op:'summary', data: dataArr }, output:data, language: state.lang })}); }catch(e){}
});
$('#stats-linreg').addEventListener('click', async () => {
  const x = ($('#linreg-x').value || '').split(',').map(s=>s.trim()).filter(Boolean).map(Number);
  const y = ($('#linreg-y').value || '').split(',').map(s=>s.trim()).filter(Boolean).map(Number);
  const res = await fetch('/stats/linreg', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ x, y })});
  const data = await res.json();
  $('#stats-output').textContent = JSON.stringify(data, null, 2);
  try{ await fetch('/history', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ category:'statistics', input:{ op:'linreg', x, y }, output:data, language: state.lang })}); }catch(e){}
});

// History edit
$('#hist-edit').addEventListener('click', async () => {
  const uid = $('#hist-uid').value.trim(); if(!uid) return alert('uid requerido');
  const tags = ($('#hist-tags').value || '').split(',').map(s=>s.trim()).filter(Boolean);
  const notes = $('#hist-notes').value || undefined;
  const res = await fetch('/history/' + encodeURIComponent(uid), { method:'PATCH', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ tags, notes })});
  const data = await res.json();
  alert('Actualizado: ' + JSON.stringify(data));
});


