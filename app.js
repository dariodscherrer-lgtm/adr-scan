// ADR Scan – App-Logik
// Produktdaten kommen aus produkte.js (Variable PRODUCTS).
// Rechnung entspricht der Excel «ADR_Befoerderungspapier» (Blatt «Eingabe & Berechnung»).

const DEFAULT_ADDR = "KIBAG Bauleistungen AG\nBischofszellerstrasse 311\n9212 Arnegg";
const QR_PREFIX = "KIBAG-ADR:";

// ---------- Firmen ----------
// Jede Firma hat eigene Daten (Ladung, Einstellungen, gelernte Codes) auf dem Handy.
// Produktliste und QR-Etiketten sind für beide gleich.
const FIRMS = [
  {id:'kibag',      name:'KIBAG',      demo:false},
  {id:'kibag-demo', name:'KIBAG Demo', demo:true },
];
const ls = {
  get(k, d){ try{ const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; }catch(e){ return d; } },
  set(k, v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){} }
};
let firm = FIRMS.find(f=>f.id===ls.get('adr_firm','kibag')) || FIRMS[0];
const store = {
  // KIBAG echt nutzt weiterhin die bisherigen Speicher-Schlüssel (keine Daten gehen verloren)
  key(k){ return firm.id==='kibag' ? 'adr_'+k : 'adr_'+firm.id+'_'+k; },
  get(k, d){ return ls.get(this.key(k), d); },
  set(k, v){ ls.set(this.key(k), v); }
};
let positions, head, learned, lastPer, settings;
function loadFirmData(){
  positions = store.get('positions', []);
  head = store.get('head', {});
  learned = store.get('learned', {});
  lastPer = store.get('lastPer', {});
  settings = store.get('settings', {abs:DEFAULT_ADDR, emp:DEFAULT_ADDR, bef:DEFAULT_ADDR});
}
loadFirmData();
function renderFirm(){
  document.getElementById('firmName').textContent = firm.name;
  document.body.classList.toggle('is-demo', firm.demo);
}
function openFirms(){
  document.getElementById('firmList').innerHTML = FIRMS.map(f=>`
    <button class="firmbtn ${f.id===firm.id?'on':''}" onclick="switchFirm('${f.id}')">
      <span class="t"><b>${esc(f.name)}</b><small>${f.demo?'Zum Zeigen und Testen – echte Daten bleiben unberührt':'Echter Betrieb'}</small></span>
      ${f.demo?'<span class="demotag">DEMO</span>':''}${f.id===firm.id?ic('check'):''}
    </button>`).join('');
  openOv('firmOv');
}
function switchFirm(id){
  saveHead();
  firm = FIRMS.find(f=>f.id===id); ls.set('adr_firm', id);
  loadFirmData(); loadHead(); renderFirm(); render(); closeOv('firmOv'); toast('Firma: '+firm.name);
}

PRODUCTS.forEach((p,i)=>{ p.id = i; p.fam = p.n.split(' – ')[0].trim(); p.variant = p.n.includes(' – ') ? p.n.split(' – ').slice(1).join(' – ') : ''; });
const slug = s => s.normalize('NFD').replace(/[̀-ͯ]/g,'').toUpperCase().replace(/[^A-Z0-9]+/g,'-').replace(/^-|-$/g,'');
const families = {};
PRODUCTS.forEach(p=>{ const k = slug(p.fam); (families[k] = families[k] || {key:k, name:p.fam, items:[]}).items.push(p); });
const defaultOf = fam => fam.items.find(p=>/Grundklassierung/i.test(p.variant)) || fam.items.find(p=>p.frei!=='BEDINGT') || fam.items[0];
const isManualL = p => p.modus === 'Manuell Liter';
const isKg = p => p.basis === 'kg';
const perUnit = p => isManualL(p) ? 'L' : 'kg';
const esc = s => String(s??'').replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const r2 = x => Math.round(x*100)/100;
const fmt = (x, d=2) => (x===null||x===undefined||isNaN(x)) ? '' : Number(x).toLocaleString('de-CH',{maximumFractionDigits:d});

// ---------- Rechnen (gleiche Logik wie Excel) ----------
function calc(pos){
  const p = PRODUCTS[pos.pid];
  const out = {p, n:pos.n, per:pos.per, netto:null, menge:null, unit:p.basis, punkte:null, errors:[]};
  if(!pos.n || pos.n<=0) out.errors.push('Anzahl fehlt');
  if(!pos.per || pos.per<=0) out.errors.push(isManualL(p) ? 'Liter je Gebinde fehlt – Etikett prüfen' : 'Gewicht je Gebinde fehlt – Etikett prüfen');
  else if(pos.n>0){
    if(isManualL(p)) out.menge = r2(pos.n*pos.per);
    else {
      out.netto = r2(pos.n*pos.per);
      if(isKg(p)) out.menge = out.netto;
      else if(p.d>0) out.menge = r2(out.netto/p.d);
      else out.errors.push('Dichte fehlt');
    }
  }
  if(out.menge!==null && p.f!=null) out.punkte = r2(out.menge*p.f);
  if(p.max && out.menge!==null && pos.n>0 && out.menge/pos.n > p.max) out.errors.push('Grenze je Verpackung ('+p.max+') überschritten – Grundklassierung wählen');
  if(p.frei==='NEIN') out.errors.push('Stoff nicht freigegeben');
  return out;
}
function assess(rows){
  const pts = r2(rows.reduce((s,r)=>s+(r.punkte||0),0));
  if(!rows.length) return {cls:'info', tag:'Bereit', text:'Noch nichts geladen', sub:'Tippe unten auf «Scannen», um das erste Gebinde zu erfassen.', pts};
  if(rows.some(r=>r.errors.length)) return {cls:'bad', tag:'Stopp', text:'Angaben unvollständig', sub:'Rot markierte Positionen antippen und ergänzen.', pts};
  if(rows.some(r=>r.p.bk===0)) return {cls:'bad', tag:'Voll-ADR', text:'Keine Freistellung – BK 0', sub:'Vorgesetzten fragen.', pts};
  if(rows.some(r=>r.p.frei==='BEDINGT')) return {cls:'warn', tag:'Prüfen', text:'Sonderregel gewählt', sub:(pts<=1000?'Freistellung 1.1.3.6 möglich':'Über 1000 Punkte – Voll-ADR')+'. Nur wenn Bedingungen sicher erfüllt.', pts};
  if(rows.every(r=>r.p.bk===4)) return {cls:'ok', tag:'ADR-frei', text:'Nur ADR-freie Produkte', sub:'Kein Beförderungspapier nötig.', pts};
  if(pts<=1000) return {cls:'ok', tag:'Freigestellt', text:'Freistellung nach ADR 1.1.3.6 möglich', sub:'Beförderungspapier mitführen.', pts};
  return {cls:'bad', tag:'Voll-ADR', text:'Mehr als 1000 Punkte', sub:'Ladung aufteilen oder Vorgesetzten fragen.', pts};
}

// ---------- Anzeige ----------
function gauge(pts, cls){
  const R=48, C=2*Math.PI*R, frac=Math.min(pts/1000,1);
  const col = {ok:'#22c55e', warn:'#ffb347', bad:'#ff5a4f', info:'#3a3d44'}[cls];
  return `<div class="gauge"><svg viewBox="0 0 112 112"><circle cx="56" cy="56" r="${R}" stroke="#2f3238" stroke-width="10" fill="none"/>
    <circle cx="56" cy="56" r="${R}" stroke="${col}" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="${C}" stroke-dashoffset="${C*(1-frac)}" style="transition:stroke-dashoffset .6s"/></svg>
    <div class="val"><b>${fmt(Math.round(pts),0)}</b><span>von 1000 Pkt.</span></div></div>`;
}
function render(){
  store.set('positions', positions);
  const rows = positions.map(calc);
  const a = assess(rows);
  document.getElementById('hero').innerHTML = gauge(a.pts||0, a.cls) +
    `<div class="st"><span class="pill ${a.cls}">${a.tag}</span><h2>${a.text}</h2><p>${a.sub}</p></div>`;
  const tot = rows.reduce((s,r)=>s+(r.n||0),0);
  document.getElementById('cnt').textContent = rows.length ? `${tot} Gebinde · ${rows.length} Produkt${rows.length>1?'e':''}` : '';
  const el = document.getElementById('positions');
  if(!rows.length){
    el.innerHTML = `<div class="empty"><svg viewBox="0 0 120 90" fill="none" stroke="#c9c5bc" stroke-width="2.5" stroke-linejoin="round"><path d="M20 30 60 14l40 16-40 16z" fill="#efece6"/><path d="M20 30v34l40 16 40-16V30M60 46v34"/><path d="M78 52v14M83 50v14M88 48v14" stroke="#ff8a00"/></svg><b>Noch keine Gebinde</b>Scanne den QR-Code am Regal oder den Strichcode auf dem Gebinde.</div>`;
    return;
  }
  el.innerHTML = rows.map((r,i)=>`
    <div class="item ${r.errors.length?'has-err':''}">
      <div class="qty" onclick="editPos(${i})"><b>${r.n}</b><span>${esc((r.p.vp||'Gebinde').slice(0,7))}</span></div>
      <div class="txt" onclick="editPos(${i})">
        <div class="nm">${esc(r.p.n)}</div>
        <div class="meta">
          ${r.p.bk===4?'<span class="tag bk4">ADR-frei</span>':`<span class="tag bk${r.p.bk}">BK ${r.p.bk}</span>`}
          ${r.menge!==null?`<span class="tag">${fmt(r.menge)} ${r.unit==='kg'?'kg':'L'}</span>`:''}
          ${r.p.bk!==4&&r.punkte!==null?`<span class="tag">${fmt(r.punkte)} Pkt.</span>`:''}
        </div>
        ${r.errors.map(e=>`<div class="err">${e}</div>`).join('')}
      </div>
      <button class="del" onclick="delPos(${i})" aria-label="Entfernen">${ic('x')}</button>
    </div>`).join('');
}
function toast(msg){ const t=document.getElementById('toast'); t.innerHTML = ic('check')+esc(msg); t.classList.add('show'); clearTimeout(toast._t); toast._t=setTimeout(()=>t.classList.remove('show'),1800); }
function delPos(i){ const n = positions[i]; positions.splice(i,1); render(); toast(PRODUCTS[n.pid].fam+' entfernt'); }
function newTransport(){
  dialog('Neuer Transport?', 'Alle erfassten Gebinde und Transportangaben werden gelöscht.', 'Alles löschen', ()=>{
    positions = []; head = {datum: today()}; loadHead(); saveHead(); render();
  });
}
function dialog(title, text, okText, onOk){
  document.getElementById('dlgSheet').innerHTML = `<div class="grab"></div><h2>${title}</h2><div class="lead">${text}</div>
    <button class="btn danger" id="dlgOk">${okText}</button><button class="btn ghost" onclick="closeOv('dlgOv')">Abbrechen</button>`;
  document.getElementById('dlgOk').onclick = ()=>{ closeOv('dlgOv'); onOk(); };
  openOv('dlgOv');
}
const today = () => { const d=new Date(); return new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,10); };
function loadHead(){ ['fz','ort','datum'].forEach(k=>document.getElementById(k).value = head[k]||''); if(!head.datum) document.getElementById('datum').value = today(); }
function saveHead(){ ['fz','ort','datum'].forEach(k=>head[k]=document.getElementById(k).value); store.set('head', head); }
function openOv(id){ document.getElementById(id).classList.add('open'); }
function closeOv(id){ document.getElementById(id).classList.remove('open'); }

// ---------- Scanner ----------
let scanner = null, scanBusy = false;
function setMsg(h){ document.getElementById('scanMsg').innerHTML = h; }
function openScanner(){
  document.getElementById('scanOv').classList.add('open'); scanBusy = false;
  setMsg('Kamera wird gestartet …');
  try{
    const F = Html5QrcodeSupportedFormats;
    scanner = new Html5Qrcode('reader', {formatsToSupport:[F.QR_CODE,F.EAN_13,F.EAN_8,F.CODE_128,F.CODE_39,F.UPC_A,F.UPC_E,F.ITF,F.DATA_MATRIX], experimentalFeatures:{useBarCodeDetectorIfSupported:true}, verbose:false});
    scanner.start({facingMode:'environment'}, {fps:12, qrbox:(w,h)=>{ const s=Math.floor(Math.min(w,h)*0.7); return {width:s, height:Math.floor(s*0.75)}; }}, onCode, ()=>{})
      .then(()=>setMsg('QR-Etikett oder Strichcode in den Rahmen halten'))
      .catch(()=>setMsg('<b>Kamera nicht verfügbar.</b><br>Kamerazugriff erlauben oder «Foto vom Code machen» benutzen.'));
  }catch(e){ setMsg('Scanner konnte nicht starten.'); }
}
async function stopScanner(){ try{ if(scanner){ if(scanner.isScanning) await scanner.stop(); scanner.clear(); } }catch(e){} scanner = null; }
async function closeScanner(){ await stopScanner(); document.getElementById('scanOv').classList.remove('open'); }
async function scanPhoto(inp){
  const f = inp.files[0]; inp.value=''; if(!f) return;
  await stopScanner();
  try{ const s = new Html5Qrcode('reader'); const txt = await s.scanFile(f, false); s.clear(); onCode(txt); }
  catch(e){ setMsg('<b>Kein Code erkannt.</b> Näher ran und scharf fotografieren.'); }
}
async function onCode(text){
  if(scanBusy) return; scanBusy = true;
  try{ navigator.vibrate && navigator.vibrate(60); }catch(e){}
  await closeScanner();
  text = String(text).trim();
  let famKey = text.startsWith(QR_PREFIX) ? text.slice(QR_PREFIX.length) : learned[text];
  if(famKey && families[famKey]) openAdd(defaultOf(families[famKey]).id);
  else openSearch(text);
}

// ---------- Suche ----------
let learnCode = null;
function openSearch(code){
  learnCode = (typeof code==='string') ? code : null;
  document.getElementById('searchTitle').textContent = learnCode ? 'Neuer Code' : 'Produkt suchen';
  document.getElementById('searchHint').innerHTML = learnCode ? `Code <b>${esc(learnCode)}</b> ist noch unbekannt. Einmal das Produkt wählen – danach wird er automatisch erkannt.` : 'Name oder UN-Nummer eintippen.';
  document.getElementById('q').value=''; renderSearch(); openOv('searchOv');
}
function renderSearch(){
  const q = document.getElementById('q').value.toLowerCase().trim();
  const list = Object.values(families).filter(f=>!q || f.name.toLowerCase().includes(q) || f.items.some(p=>(p.adr||'').toLowerCase().includes(q)));
  document.getElementById('searchList').innerHTML = list.map(f=>{
    const p = defaultOf(f);
    return `<button onclick="pickFam('${f.key}')">${p.bk===4?'<span class="tag bk4">frei</span>':`<span class="tag bk${p.bk}">BK ${p.bk}</span>`}<span class="t"><b>${esc(f.name)}</b><small>${p.bk===4?'ADR-frei gemäss SDB':esc(p.adr||'')}</small></span></button>`;
  }).join('') || '<div class="empty"><b>Nichts gefunden</b>Anderen Suchbegriff versuchen.</div>';
}
function pickFam(key){
  if(learnCode){ learned[learnCode] = key; store.set('learned', learned); learnCode = null; }
  closeOv('searchOv'); setTimeout(()=>openAdd(defaultOf(families[key]).id), 120);
}

// ---------- Menge erfassen ----------
let draft = null;
function openAdd(pid, editIndex){
  const p = PRODUCTS[pid];
  const ex = editIndex!==undefined ? positions[editIndex] : null;
  draft = {pid, n: ex ? ex.n : 1, per: ex ? ex.per : (lastPer[pid] ?? (isManualL(p) ? null : (p.kg ?? null))), editIndex};
  renderAdd(); openOv('addOv');
}
function editPos(i){ openAdd(positions[i].pid, i); }
function renderAdd(){
  const p = PRODUCTS[draft.pid];
  const fam = families[slug(p.fam)];
  const vp = p.vp || 'Gebinde';
  const unit = perUnit(p);
  const chips = [...new Set([p.kg, lastPer[draft.pid]].filter(x=>x && !isManualL(p)))];
  const variants = fam.items.length>1 ? `<details class="var" ${p.frei==='BEDINGT'?'open':''}><summary>Klassierung / Sonderregel ›</summary>
      ${fam.items.map(v=>`<label class="radio"><input type="radio" name="var" ${v.id===p.id?'checked':''} onchange="switchVar(${v.id})">${esc(v.variant||'Standard')}</label>`).join('')}
      <div class="note">Im Zweifel immer <b>Grundklassierung</b>. Sonderregel nur nach Rücksprache.</div></details>` : '';
  document.getElementById('addSheet').innerHTML = `
    <div class="grab"></div>
    <h2>${esc(p.fam)}</h2>
    ${p.variant?`<div class="lead">${esc(p.variant)}</div>`:''}
    ${p.bk===4 ? `<div class="okbadge">${ic('check')} ADR-frei – kommt nicht aufs Papier</div>` : `<div class="adr">${esc(p.adr||'')}</div>`}
    <span class="lbl">Anzahl ${esc(vp)}</span>
    <div class="stepper">
      <button onclick="step(-1)" aria-label="Weniger">${ic('minus')}</button>
      <input id="nIn" type="number" inputmode="numeric" value="${draft.n}" oninput="draft.n=parseInt(this.value)||0;upd()">
      <button onclick="step(1)" aria-label="Mehr">${ic('plus')}</button>
    </div>
    <span class="lbl">${unit==='L'?'Liter':'Netto-kg'} je ${esc(vp)}</span>
    <div class="inp" id="perBox"><input id="perIn" type="text" inputmode="decimal" value="${draft.per??''}" placeholder="vom Etikett ablesen" oninput="draft.per=parseFloat(this.value.replace(',','.'))||null;upd()"><span>${unit}</span></div>
    ${chips.length?`<div class="chips">${chips.map(c=>`<button class="chip" onclick="setPer(${c})">${fmt(c)} ${unit}</button>`).join('')}</div>`:''}
    ${p.geb||p.geb2 ? `<div class="note">Übliche Gebinde: ${esc([p.geb,p.geb2].filter(Boolean).join(' · '))}</div>`:''}
    ${variants}
    <div id="prev"></div>
    <button class="btn pri" onclick="saveDraft()">${ic('check')} ${draft.editIndex!==undefined?'Speichern':'Zur Ladung hinzufügen'}</button>
    <button class="btn ghost" onclick="closeOv('addOv')">Abbrechen</button>`;
  upd();
}
function upd(){
  const r = calc({pid:draft.pid, n:draft.n, per:draft.per});
  const el = document.getElementById('prev'); if(!el) return;
  el.innerHTML = r.errors.length ? `<div class="result e">${r.errors.join('<br>')}</div>`
    : `<div class="result"><div><b>${fmt(r.menge)} ${r.unit==='kg'?'kg':'Liter'}</b></div><span>${r.p.bk===4?'ADR-frei':fmt(r.punkte)+' Punkte'}</span></div>`;
}
function setPer(v){ draft.per=v; document.getElementById('perIn').value=v; upd(); }
function step(d){ draft.n = Math.max(1,(draft.n||0)+d); document.getElementById('nIn').value = draft.n; upd(); }
function switchVar(id){ draft.pid = id; renderAdd(); }
function saveDraft(){
  if(!draft.n || draft.n<1){ document.getElementById('nIn').focus(); return; }
  if(!draft.per){ document.getElementById('perBox').classList.add('miss'); document.getElementById('perIn').focus(); return; }
  lastPer[draft.pid] = draft.per; store.set('lastPer', lastPer);
  const name = PRODUCTS[draft.pid].fam;
  if(draft.editIndex!==undefined) positions[draft.editIndex] = {pid:draft.pid, n:draft.n, per:draft.per};
  else {
    const same = positions.find(x=>x.pid===draft.pid && x.per===draft.per);
    if(same) same.n += draft.n; else positions.push({pid:draft.pid, n:draft.n, per:draft.per});
  }
  closeOv('addOv'); render(); toast(draft.editIndex!==undefined ? 'Gespeichert' : `${draft.n}× ${name} hinzugefügt`);
}

// ---------- Beförderungspapier ----------
function showPaper(){
  saveHead();
  const rows = positions.map(calc), a = assess(rows);
  const adrRows = rows.filter(r=>r.p.bk!==4);
  const dt = head.datum ? head.datum.split('-').reverse().join('.') : '';
  const sum = bk => r2(rows.filter(r=>r.p.bk===bk).reduce((s,r)=>s+(r.menge||0),0));
  const sumP = bk => r2(rows.filter(r=>r.p.bk===bk).reduce((s,r)=>s+(r.punkte||0),0));
  const netto = r2(rows.reduce((s,r)=>s+(r.netto||0),0));
  document.getElementById('paper').innerHTML = `<div class="paper">
    ${firm.demo?'<div class="wm">DEMO</div><div class="demobar">DEMO – nicht für echte Transporte verwenden</div>':''}
    <div class="ph"><div class="plate"></div><h1>BEFÖRDERUNGSPAPIER GEFÄHRLICHE GÜTER – ADR / SDR</h1></div>
    <div class="assess">${esc(a.text)}</div>
    <table>
      <tr><th style="width:18%">Fahrzeug / Kennzeichen</th><td style="width:32%">${esc(head.fz)}</td><th style="width:18%">Datum</th><td>${esc(dt)}</td></tr>
      <tr><th>Absender</th><td class="addr">${esc(settings.abs)}</td><th>Empfänger</th><td class="addr">${esc(settings.emp)}</td></tr>
      <tr><th>Beförderer</th><td class="addr">${esc(settings.bef)}</td><th>Lade-/Entladeort</th><td>${esc(head.ort)}</td></tr>
    </table>
    <table>
      <tr><th>Pos.</th><th>ADR-Beschreibung</th><th>Anzahl</th><th>Art der Versandstücke</th><th>Gesamtmenge</th><th>Einheit</th><th>BK</th><th>Berechneter Wert</th></tr>
      ${adrRows.map((r,i)=>`<tr><td>${i+1}</td><td>${esc(r.p.adr)}<br><span style="color:#555">(${esc(r.p.n)})</span></td><td class="num">${r.n}</td><td>${esc(r.p.vp||'Gebinde')}</td><td class="num">${fmt(r.menge)}</td><td>${esc(r.unit)}</td><td>${r.p.bk}</td><td class="num">${fmt(r.punkte)}</td></tr>`).join('') || '<tr><td colspan="8">Keine ADR-pflichtigen Positionen</td></tr>'}
    </table>
    <h4>Zusammenfassung nach ADR 1.1.3.6</h4>
    <table>
      <tr><th>BK</th><th>Gesamtmenge</th><th>Berechneter Wert</th><th>Hinweis</th></tr>
      ${[[0,'Keine Freistellung'],[1,'Stoffspezifischer Faktor'],[2,'Üblicher Faktor 3'],[3,'Faktor 1'],[4,'Faktor 0']].map(([b,h])=>`<tr><td>${b}</td><td class="num">${fmt(sum(b))}</td><td class="num">${fmt(sumP(b))}</td><td>${h}</td></tr>`).join('')}
      <tr><th colspan="2">Erfasstes Gesamt-Netto [kg]</th><td class="num">${fmt(netto)}</td><td></td></tr>
      <tr><th colspan="2">Gesamte ADR-Punkte</th><td class="num"><b>${fmt(a.pts||0)}</b></td><td>Grenze 1'000 Punkte</td></tr>
    </table>
    <p style="font-size:9.5px;line-height:1.35">Kontrollhinweis: Berechnung der Mengenfreistellung nach ADR 1.1.3.6. ADR-freie BK-4-Positionen werden nicht ausgedruckt. Sondervorschrift 375 gilt nur bis 5 L/kg je Einzel- oder Innenverpackung; die 450-Liter-Regel gilt je Einzelverpackung. Verpackung, Kennzeichnung, Zusammenladung, Ladungssicherung, Fahrzeugausrüstung, Fahrerqualifikation und Tunnelroute separat prüfen.</p>
    <table class="sign"><tr><th style="width:20%">Kontrolliert durch</th><td></td><th style="width:20%">Datum / Unterschrift</th><td></td></tr></table>
  </div>`;
  showView('paperView');
}
function showView(id){ document.querySelectorAll('.view').forEach(v=>v.style.display='none'); document.getElementById(id).style.display='block'; ['app'].forEach(x=>document.getElementById(x).style.display='none'); document.querySelector('.appbar').style.display='none'; document.querySelector('.dock').style.display='none'; window.scrollTo(0,0); }
function hideView(){ document.querySelectorAll('.view').forEach(v=>v.style.display='none'); document.getElementById('app').style.display=''; document.querySelector('.appbar').style.display=''; document.querySelector('.dock').style.display=''; }
function doPrint(kind){ document.body.className = 'print-'+kind; try{ window.print(); }catch(e){} }

// ---------- Etiketten ----------
function qrSvg(text){ const q = qrcode(0,'M'); q.addData(text); q.make(); return q.createSvgTag({cellSize:4, margin:2, scalable:true}); }
function showLabels(){
  closeOv('menuOv');
  document.getElementById('labelGrid').innerHTML = Object.values(families).map(f=>{
    const p = defaultOf(f);
    return `<div class="lab"><div class="hd">ADR SCAN</div>${qrSvg(QR_PREFIX+f.key)}<b>${esc(f.name)}</b><span>${p.bk===4?'ADR-frei':esc((p.adr||'').split(',')[0])}</span></div>`;
  }).join('');
  showView('labelView');
}

// ---------- Menü ----------
function openMenu(){
  sAbs.value = settings.abs; sEmp.value = settings.emp; sBef.value = settings.bef;
  learnCount.textContent = Object.keys(learned).length; learnTxt.value = JSON.stringify(learned);
  openOv('menuOv');
}
function saveSettings(){ settings = {abs:sAbs.value, emp:sEmp.value, bef:sBef.value}; store.set('settings', settings); closeOv('menuOv'); toast('Gespeichert'); }
function importLearned(){ try{ Object.assign(learned, JSON.parse(learnTxt.value)); store.set('learned', learned); learnCount.textContent = Object.keys(learned).length; toast('Codes übernommen'); }catch(e){ toast('Text ungültig'); } }
document.querySelectorAll('.ov').forEach(o=>o.addEventListener('click', e=>{ if(e.target===o) closeOv(o.id); }));

document.getElementById('nProd').textContent = PRODUCTS.length;
if('serviceWorker' in navigator && (location.protocol==='https:' || location.hostname==='localhost')){ navigator.serviceWorker.register('sw.js').catch(()=>{}); }
renderFirm(); loadHead(); render();
