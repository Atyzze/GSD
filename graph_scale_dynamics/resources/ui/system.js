(() => {
  'use strict';
  const cfg = window.GSD_UI_CONFIG || {};
  const build = String(cfg.buildNumber || '176');
  const fingerprint = String(cfg.runtimeFingerprint || '');
  const shortFingerprint = String(cfg.runtimeShort || fingerprint.slice(0, 8) || '????????');
  const basePath = String(cfg.basePath || '');
  const selfScript=[...document.scripts].find(x=>/\/assets\/system\.js(?:[?#]|$)/.test(x.src));
  const scriptPrefix=(()=>{try{const u=new URL(selfScript?.src||'',location.href);return u.pathname.replace(/\/assets\/system\.js$/, '').replace(/\/$/,'')}catch(_){return ''}})();
  const externalBase = basePath || scriptPrefix || '';
  const DOOR = (() => {
    const KEY = 'gsd-admin', TAB = 'tab', BROWSER = 'browser', LINK = 'link', PASSPHRASE = 'passphrase';
    const box = kind => { try { return kind === TAB ? sessionStorage : localStorage; } catch (_e) { return null; } };
    const kept = kind => { try { return box(kind).getItem(KEY) || ''; } catch (_e) { return ''; } };
    const keep = (kind, value) => {
      try { if (value) box(kind).setItem(KEY, value); else box(kind).removeItem(KEY); return true; } catch (_e) { return false; }
    };
    const address = change => {
      try {
        const here = new URL(location.href), hash = new URLSearchParams(here.hash.slice(1));
        const found = change(here, hash);
        here.hash = hash.toString();
        if (here.toString() !== location.href) history.replaceState(history.state, '', here.toString());
        return found;
      } catch (_e) { return null; }
    };
    const held = {token: '', how: '', sure: false, kept: false, refused: ''};
    const fromStore = () => {
      const tab = kept(TAB), browser = tab ? '' : kept(BROWSER);
      Object.assign(held, {token: tab || browser, how: tab ? PASSPHRASE : browser ? LINK : '', sure: false, kept: !!(tab || browser)});
      return !!held.token;
    };
    const typed = address((here, hash) => {
      const snek = hash.get('snek') || here.searchParams.get('snek'), linked = hash.get('admin');
      hash.delete('snek'); here.searchParams.delete('snek');
      return linked ? [LINK, linked] : snek ? [PASSPHRASE, snek] : null;
    });
    if (typed) Object.assign(held, {how: typed[0], token: typed[1]});
    else fromStore();
    function heard(offered, link, by) {
      if (!offered || offered !== held.token) return false;
      if (link === 'current') {
        const how = by === PASSPHRASE ? PASSPHRASE : LINK;
        Object.assign(held, {sure: true, refused: '', how, kept: keep(how === PASSPHRASE ? TAB : BROWSER, offered)});
        address((_here, hash) => { if (held.kept) hash.delete('admin'); else hash.set('admin', offered); });
        return false;
      }
      if (link !== 'stale') return false;
      const was = held.how;
      for (const kind of [TAB, BROWSER]) if (kept(kind) === offered) keep(kind, '');
      address((_here, hash) => { hash.delete('admin'); });
      if (fromStore()) return true;
      Object.assign(held, {token: '', how: '', sure: false, kept: false, refused: was || LINK});
      return false;
    }
    function signOut() {
      keep(TAB, ''); keep(BROWSER, '');
      address((_here, hash) => { hash.delete('admin'); });
      Object.assign(held, {token: '', how: '', sure: false, kept: false, refused: ''});
    }
    function elsewhere(value) {
      if ((held.how === PASSPHRASE && held.token) || (value || '') === held.token) return false;
      Object.assign(held, {token: value || '', how: value ? LINK : '', sure: false, kept: !!value, refused: ''});
      return true;
    }
    return {KEY, LINK, PASSPHRASE, held, heard, signOut, elsewhere,
            offered: () => held.token,
            headers: () => (held.sure && held.token ? {'X-GSD-Admin-Token': held.token} : {}),
            carried: () => (held.sure && !held.kept ? held.token : '')};
  })();
  let doorOpened = Promise.resolve();
  const api = p => cfg.relativeApi ? cfg.relativeApi.replace(/\/$/, '') + p : externalBase + p;
  const pageName = () => (window.GSD_ACTIVE_PAGE || (location.pathname.replace(/^\/+/, '').split('/')[0] || 'home'));
  const headers = () => Object.assign({'X-GSD-Page': pageName()}, DOOR.headers());
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const fmt = n => Number(n || 0).toLocaleString();
  const num = n => (n === null || n === undefined || n === '' || !Number.isFinite(+n)) ? null : +n;
  const unit = (n, render) => { const v = num(n); return v === null ? '—' : render(v); };
  const gib = n => unit(n, v => (v / 1073741824).toFixed(1) + ' GiB');
  const pct = n => unit(n, v => Math.round(v) + '%');
  const watts = n => unit(n, v => v.toFixed(0) + ' W');
  const temp = n => unit(n, v => v.toFixed(0) + '°C');
  const gbps = n => unit(n, v => v.toFixed(1) + ' GB/s');
  const mbps = n => unit(n, v => (v / 1048576).toFixed(v >= 104857600 ? 0 : 1) + ' MiB/s');

  function route(path) {
    const clean = path.startsWith('/') ? path : '/' + path;
    const url = externalBase + (clean === '/' ? '/' : clean);
    const carried = DOOR.carried();
    return carried ? url.split('#')[0] + '#admin=' + encodeURIComponent(carried) : url;
  }
  function spark(values) {
    const vals = (values || []).map(num).filter(v => v !== null);
    if (!vals.length) return '<span class="gsd-spark-empty">—</span>';
    const chars = '▁▂▃▄▅▆▇█', max = Math.max(...vals, 1e-9), min = Math.min(...vals, 0);
    return vals.slice(-18).map(v => chars[Math.max(0, Math.min(7, Math.round((v-min)/(max-min||1)*7)))]).join('');
  }
  function navLink(label, key, href) {
    return `<a class="gsd-nav-link" data-gsd-page="${esc(key)}" href="${esc(route(href))}">${esc(label)}</a>`;
  }
  function makeHeader() {
    const host = document.getElementById('gsdSystemHeader');
    if (!host) return null;
    host.className = 'gsd-system-header';
    host.innerHTML = `
      <div class="gsd-header-top">
        <a class="gsd-build-home build-identity" data-gsd-page="home" href="${esc(route('/'))}" data-base-title="Runtime fingerprint ${esc(fingerprint || shortFingerprint)}." title="Runtime fingerprint ${esc(fingerprint || shortFingerprint)}. The short #${esc(shortFingerprint)} code is the first 8 hexadecimal characters of the SHA-256-derived identity of this executable runtime payload. The complete fingerprint is shown on System / Provenance.">
          <span class="gsd-build-dot"></span><span title="build ${esc(build)}: a law's full code is this build, its campaign and its graph, B${esc(build)}-C6-G7">GSD B${esc(build)}</span><span class="gsd-build-hash">#${esc(shortFingerprint)}</span>${cfg.devMode?'<span class="gsd-dev-mode" title="GSD_DEV_MODE is set: the science freeze is advisory and policy epochs are mutable. Every decision, report and bundle from this run is stamped development_mode=true.">DEV MODE</span>':''}
        </a>
        <nav class="gsd-main-nav">
          ${navLink('Home','home','/')}${navLink('Dex','classes','/dex')}${navLink('Top','top','/top')}${navLink('Custom','custom','/custom')}${navLink('Engines','engines','/engines')}${navLink('Campaigns','campaigns','/campaigns')}${navLink('Explorer','explorer','/explorer')}${navLink('Calibration','calibration','/calibration')}${navLink('System','system','/system')}
        </nav>
        <div class="gsd-header-actions">
          <span id="gsdClock" class="gsd-clock" title="the server's time on its last answer, in your time zone (${esc(zoneName())}): it moves while the page hears the server, and turns amber when it has not for twelve seconds">—</span>
          <span id="gsdAdmin" class="gsd-admin-link" hidden></span>
          <button id="gsdSignOut" class="gsd-control gsd-sign-out" type="button" hidden title="Forget the admin token this browser keeps and the passphrase this tab keeps. This page stops being admin now, and the browser's other tabs with it.">sign out</button>
          <button id="gsdTheme" class="gsd-control" title="Toggle light/dark theme">☼</button>
        </div>
      </div>
      <div class="gsd-header-stats">
        <div class="gsd-stat"><span>CPU</span><strong id="gsdCpu">—</strong><small id="gsdCpuDetail">—</small></div>
        <div class="gsd-stat"><span>RAM</span><strong id="gsdRam">—</strong><small id="gsdRamDetail">—</small></div>
        <div id="gsdMembwTile" class="gsd-stat gsd-stat-wide"><span>MEM BW</span><strong id="gsdMembw">—</strong><small id="gsdMembwHistory">—</small></div>
        <div class="gsd-stat"><span>WORKERS</span><strong id="gsdCompute">—</strong><small id="gsdComputeDetail">—</small></div>
        <div class="gsd-stat"><span>DISK I/O</span><strong id="gsdDisk">—</strong><small id="gsdDiskDetail">—</small></div>
        <div class="gsd-stat"><span>GRAPHS · ALL CAMPAIGNS</span><strong id="gsdGraphs">—</strong><small id="gsdGraphsDetail">—</small></div>
        <div class="gsd-stat"><span>FRESHNESS</span><strong id="gsdFresh">—</strong><small id="gsdApiDetail">API warming</small></div>
      </div>`;
    return host;
  }

  function renderIncidentBanner(items, refreshError, heading) {
    let host = document.getElementById('gsdIncidentBanner');
    if (!items.length && !refreshError) { if (host) host.remove(); return; }
    if (!host) {
      host = document.createElement('div');
      host.id = 'gsdIncidentBanner';
      host.className = 'gsd-incident-banner';
      const shell = document.querySelector('.gsd-app-page:not([hidden])')
        || document.querySelector('.candidate-content') || document.body;
      shell.insertBefore(host, shell.firstChild);
    }
    const top = items[0];
    const origin = top && top.origin ? ` · ${top.origin}` : '';
    const repeat = top && top.count > 1 ? ` · seen ${top.count}x` : '';
    host.innerHTML =
      `<strong>${esc(heading || 'the dashboard is serving a stale snapshot')}</strong>`
      + `<span>${esc(top ? `${top.where}: ${top.error}` : refreshError)}${esc(origin)}${esc(repeat)}</span>`
      + (items.length > 1 ? `<span class="gsd-incident-more">${items.length - 1} other active fault(s)</span>` : '');
    host.title = top && top.traceback ? top.traceback : String(refreshError || '');
  }

  function applyTheme(theme) {
    const chosen = theme === 'light' ? 'light' : 'dark';
    document.documentElement.dataset.theme = chosen;
    document.documentElement.classList.toggle('day', chosen === 'light');
    if (document.body) document.body.classList.toggle('day', chosen === 'light');
    try { localStorage.setItem('gsd-theme', chosen); } catch (_) {}
    const b = document.getElementById('gsdTheme');
    if (b) { b.textContent = chosen === 'dark' ? '☼' : '☾'; b.title = `Switch to ${chosen === 'dark' ? 'light' : 'dark'} theme`; }
  }
  function zoneName() {
    try { return Intl.DateTimeFormat().resolvedOptions().timeZone || 'local'; } catch (_) { return 'local'; }
  }
  const HEARD = {server: null, at: null};
  function heardServer(response) {
    const said = response && response.headers && typeof response.headers.get === 'function' ? response.headers.get('Date') : null;
    const at = said ? Date.parse(said) : NaN;
    if (Number.isFinite(at)) { HEARD.server = at; HEARD.at = Date.now(); }
  }
  function clockLocal(value, {date = false, seconds = false} = {}) {
    const parsed = value instanceof Date ? value : (typeof value === 'number' ? new Date(value) : parseUtc(value));
    if (!parsed || Number.isNaN(parsed.getTime())) return value == null ? '' : String(value);
    const two = n => String(n).padStart(2, '0');
    const time = `${two(parsed.getHours())}:${two(parsed.getMinutes())}${seconds ? ':' + two(parsed.getSeconds()) : ''}`;
    return date ? `${parsed.getFullYear()}-${two(parsed.getMonth() + 1)}-${two(parsed.getDate())} ${time}` : time;
  }
  function showClock() {
    const el = document.getElementById('gsdClock');
    if (!el || HEARD.server == null) return;
    const quiet = Date.now() - HEARD.at;
    el.textContent = clockLocal(HEARD.server, {date: true, seconds: true});
    if (el.classList) { if (quiet > STALE_AFTER_MS) el.classList.add('stale-reading'); else el.classList.remove('stale-reading'); }
  }
  const TICK_MS = 250, ASK_MS = 1000, HEARTBEAT_MS = 4000, REST_SHARE = 4, SEEN_MOST = 240;
  const GET_DEADLINE_MS = 35000, POST_DEADLINE_MS = 330000, BACKOFF_SECONDS = 4;
  const BACKOFF = {until: 0, said: 0};
  const pageHidden = () => typeof document !== 'undefined' && !!document.hidden;
  function backOff(r) {
    if (!r || r.status !== 503) return;
    const told = Number(r.headers && typeof r.headers.get === 'function' ? r.headers.get('Retry-After') : NaN);
    const seconds = Number.isFinite(told) && told > 0 ? told : BACKOFF_SECONDS;
    BACKOFF.said += 1;
    BACKOFF.until = Math.max(BACKOFF.until, Date.now() + seconds * 1000 * (1 + 0.5 * Math.random()));
  }
  function deadlineSignal(limitMs) {
    if (typeof AbortSignal !== 'undefined' && AbortSignal && typeof AbortSignal.timeout === 'function') return AbortSignal.timeout(limitMs);
    if (typeof AbortController !== 'function') return null;
    const ctl = new AbortController();
    setTimeout(() => ctl.abort(), limitMs);
    return ctl.signal;
  }
  async function timedFetch(url, init, limitMs) {
    const signal = deadlineSignal(limitMs);
    if (!signal) return fetch(url, init);
    try { return await fetch(url, Object.assign({}, init, {signal})); }
    catch (error) {
      if (!signal.aborted) throw error;
      const late = new Error(`${(init && init.method) || 'GET'} ${url} → no answer in ${Math.round(limitMs / 1000)} s`);
      late.status = 0; late.retryable = true; throw late;
    }
  }
  const BOXES = new Map();
  const HEADER = 'header';
  const LIVE = {ticks: 0, asked: 0, unchanged: 0, changed: 0, patched: 0, replaced: 0, kept: 0, deltas: 0, frames: 0, pulses: 0};
  const DELTA = 'gsd-delta-1', DELTA_STATUS = 226;
  function applied(old, delta) {
    if (delta == null) return old;
    const [kind, first] = delta;
    if (kind === 0) return first;
    if (kind === 1) {
      const made = Object.assign({}, old);
      for (const [key, found] of Object.entries(first)) made[key] = applied(old[key], found);
      return delta.length < 3 ? made : Object.fromEntries(delta[2].map(key => [key, made[key]]));
    }
    const made = kind === 2 ? old.slice() : first.flatMap(run => Array.isArray(run) ? old.slice(run[0], run[0] + run[1]) : run.new);
    for (const [at, found] of Object.entries(delta[delta.length - 1])) made[at] = applied(made[at], found);
    return made;
  }
  function createHttpClient({resolve=api, requestHeaders=headers, capacity=SEEN_MOST, copy=false, stats=LIVE}={}) {
    const seen=new Map(), pending=new Map();
    const clone=value=>copy?(typeof structuredClone==='function'?structuredClone(value):JSON.parse(JSON.stringify(value))):value;
    function remember(path,entry){ seen.delete(path); if(entry) seen.set(path,entry); while(seen.size>capacity) seen.delete(seen.keys().next().value); }
    async function request(path,method='GET',body,extra={}){
      if(DOOR.held.token&&!DOOR.held.sure) await doorOpened;
      const h={...requestHeaders(),...extra};
      if(method==='POST') h['Content-Type']='application/json';
      const r=await timedFetch(resolve(path),{method,cache:'no-store',headers:h,...(method==='POST'?{body:JSON.stringify(body)}:{})},method==='POST'?POST_DEADLINE_MS:GET_DEADLINE_MS);
      heardServer(r);
      backOff(r);
      return r;
    }
    async function requireOk(r,path,method){
      if(r.ok)return;
      let detail=''; try{const j=await r.json(); detail=[j.error,j.detail,j.hint].filter(Boolean).join(' · ')}catch(_){}
      const e=new Error(`${method} ${path} → HTTP ${r.status}${detail?': '+detail:''}`);
      e.status=r.status; e.retryable=r.status===503; e.said=detail; throw e;
    }
    async function json(path,method='GET',body){const r=await request(path,method,body); await requireOk(r,path,method); return r.json()}
    async function read(path){
      const known=seen.get(path), r=await request(path,'GET',undefined,Object.assign({'A-IM':DELTA},known?{'If-None-Match':known.tag}:{})); stats.asked++;
      if(r.status===304&&known){stats.unchanged++;remember(path,known);return {data:known.data,changed:false,tag:known.tag}}
      await requireOk(r,path,'GET');
      const said=await r.json(), tag=r.headers&&typeof r.headers.get==='function'?r.headers.get('ETag'):null, partial=r.status===DELTA_STATUS&&!!known;
      const data=partial?applied(known.data,said):said;
      stats.changed++; if(partial)stats.deltas++; remember(path,tag?{tag,data}:null);
      return {data,tag,changed:!known||!tag||known.tag!==tag};
    }
    async function getFresh(path){
      if(!pending.has(path)){
        const work=read(path).finally(()=>pending.delete(path)); pending.set(path,work);
      }
      const result=await pending.get(path); return {...result,data:clone(result.data)};
    }
    return {getFresh,getJson:async path=>(await getFresh(path)).data,postJson:(path,body)=>json(path,'POST',body)};
  }
  const HTTP=createHttpClient();
  const getFresh=Object.assign(HTTP.getFresh,{applied}), getJson=HTTP.getJson, postJson=HTTP.postJson;
  function liveResource({endpoint,current,accept,onError,hasNote,render}){
    let pending=null, generation=0, forceDraw=false, suspended=0;
    function refresh(force=false){
      if(suspended)return Promise.resolve();
      forceDraw=forceDraw||force;
      if(pending)return pending;
      const started=generation;
      pending=(async()=>{
        let changed=true;
        try{const got=await getFresh(typeof endpoint==='function'?endpoint():endpoint); if(started!==generation)return; changed=got.changed||current()==null;accept(got.data)}
        catch(e){if(started===generation)onError(String((e&&e.message)||e))}
        finally{pending=null;const draw=forceDraw;forceDraw=false;if(started===generation&&(changed||draw||hasNote()))render()}
      })();
      return pending;
    }
    return {refresh,suspend(){suspended++;generation++},resume(){suspended=Math.max(0,suspended-1)}};
  }
  function lawHref(law,campaign,query={}){
    const [path,fragment]=route('/law/'+encodeURIComponent(law??'')).split('#'),asked=campaign!=null&&campaign!==''&&String(campaign)!=='study'?{campaign,...query}:query;
    const said=Object.entries(asked).filter(([,value])=>value!=null).map(([key,value])=>encodeURIComponent(key)+'='+encodeURIComponent(value)).join('&');
    return path+(said?'?'+said:'')+(fragment?'#'+fragment:'');
  }
  async function copyText(text){
    if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(text);return true}
    const area=document.createElement('textarea');area.value=text;area.style.position='fixed';area.style.opacity='0';area.style.left='-10000px';document.body.appendChild(area);area.select();
    try{return document.execCommand('copy')}finally{area.remove()}
  }
  const twoDigits=v=>String(v).padStart(2,'0');
  const durationParts=s=>({h:Math.floor(s/3600),m:Math.floor(s%3600/60),r:s%60});
  function duration(seconds,style='live'){
    const valid=seconds!=null&&isFinite(+seconds), s=Math.max(0,Number(seconds)||0), h=s/3600;
    const {h:hours,m,r}=durationParts(s);
    const roundPair=(total,scale,left,right)=>{const a=Math.floor(total/scale), b=Math.round(total-a*scale);return b===scale?`${a+1}${left}00${right}`:`${a}${left}${twoDigits(b)}${right}`};
    const roundedMinutes=()=>roundPair(s,60,'m','s');
    const roundedHours=()=>roundPair(s/60,60,'h','m');
    if(style==='budget'){const {h,m,r}=durationParts(Math.round(s));return [h?`${h}h`:'',m?`${m}m`:'',r||(!h&&!m)?`${r}s`:''].join('')}
    if(style==='ladder')return s<60?`${s.toFixed(1)}s`:s<3600?roundedMinutes():roundedHours();
    if(style==='probe'&&s<1)return s>=0.001?`${Math.round(1000*s)}ms`:`${Math.round(1e6*s)}µs`;
    if(style==='band'||style==='probe')return s<10?`${s.toFixed(1)}s`:s<60?`${Math.round(s)}s`:s<600?roundedMinutes():s<3600?`${Math.round(s/60)}m`:s<36000?roundedHours():`${Math.round(h)}h`;
    if(style==='clock'){
      if(!valid)return '';const whole=Math.round(s), parts=durationParts(whole);
      return whole<60?`${whole} s`:whole<3600?`${parts.m}:${twoDigits(parts.r)}`:`${parts.h} h ${twoDigits(parts.m)} min`;
    }
    if(style==='long'){const minutes=Math.round(s/60);return s<90?`${Math.round(s)} s`:minutes<90?`${minutes} min`:`${Math.floor(minutes/60)} h ${twoDigits(minutes%60)} min`}
    if(style==='dex-hours')return s<=0?'0':h<0.1?`${Math.max(1,Math.round(s/60))} min`:h<10?`${h.toFixed(1)} h`:`${Math.round(h)} h`;
    if(style==='age-hours'){const v=+seconds;return seconds==null?'unknown':v<1?`${Math.round(v*60)} min`:v<48?`${v.toFixed(1)} h`:`${(v/24).toFixed(1)} days`}
    if(style==='place'){const v=+seconds;return !valid?'?':v<90?`${Math.round(v)} s`:v<5400?`${Math.round(v/60)} min`:`${(v/3600).toFixed(1)} h`}
    return s<60?`${s.toFixed(1)}s`:s<3600?`${m}m${r.toFixed(1).padStart(4,'0')}s`:`${hours}h${twoDigits(m)}m${twoDigits(Math.floor(r))}s`;
  }
  function tableSort(rows,{value,direction=1,numeric=false,compareText=(a,b)=>a.localeCompare(b),missing=v=>v==null||v==='',tie=()=>0,tieMissing=false,tieEquivalentText=true}){
    return rows.map((row,i)=>({row,i,v:value(row)})).sort((a,b)=>{
      const x=missing(a.v),y=missing(b.v);if(x!==y)return x?1:-1;
      if(x&&y&&!tieMissing)return a.i-b.i;
      const cmp=x?0:numeric?Number(a.v)-Number(b.v):compareText(String(a.v),String(b.v));
      return (cmp?direction*cmp:(!numeric&&!x&&!tieEquivalentText&&String(a.v)!==String(b.v)?0:tie(a.row,b.row)))||(a.i-b.i);
    }).map(x=>x.row);
  }
  function tableFilter(rows,fields,filters){
    const wanted=Object.entries(filters).map(([k,v])=>[k,String(v||'').trim().toLowerCase()]).filter(([k,v])=>v&&fields[k]);
    return rows.filter(row=>wanted.every(([k,v])=>String(fields[k](row)).toLowerCase().includes(v)));
  }
  function tableNextSort(state,key,direction=1){return {key,dir:state.key===key?-state.dir:direction}}
  function tableArrow(active,direction){return active?(direction<0?'▼':'▲'):''}
  function tableRows(rows,columns,cell,attributes=()=>''){return rows.map((row,i)=>`<tr${attributes(row,i)}>${columns.map(col=>cell(row,col,i)).join('')}</tr>`).join('')}
  function tableHtml({attributes,head,extraHead='',body,bodyAttributes=''}){return `<table${attributes}><thead><tr>${head}</tr>${extraHead}</thead><tbody${bodyAttributes}>${body}</tbody></table>`}
  function progressState(elapsed,span,{typical=span,ended=null}={}){
    let fraction=span>0?Math.max(0,Math.min(1,(elapsed||0)/span)):0;
    let cls=typical==null?'unknown':elapsed>typical?'overdue':'live';
    if(ended){cls=ended.cls==='failed'?'failed':'done';if(ended.cls==='done')fraction=1}
    return {fraction,cls};
  }
  function progressBar({classes,fraction,fillClass='',extra='',attributes='',decimals=null}){
    return `<span class="${classes}"${attributes}><span${fillClass?' class='+fillClass:''} style="width:${decimals==null?+(100*fraction).toFixed(1):(100*fraction).toFixed(decimals)}%"></span>${extra}</span>`;
  }
  function phaseOf(key) {
    let h = 2166136261;
    for (const ch of String(key)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
    return h % TICK_MS;
  }
  function untilNext(phase, now = Date.now()) {
    const wait = (phase - (now % TICK_MS) + TICK_MS) % TICK_MS;
    return wait < 50 ? wait + TICK_MS : wait;
  }
  function stopEvery(key) {
    const box = BOXES.get(key);
    if (!box) return;
    if (box.timer) clearTimeout(box.timer);
    BOXES.delete(key);
  }
  function every(key, fn, {phase = null, now = true, rest = () => ASK_MS, apart = ASK_MS / 2} = {}) {
    stopEvery(key);
    const box = {key, busy: false, timer: null, runs: 0, rests: 0, told: true, asked: 0,
                 phase: phase == null ? phaseOf(key) : Math.max(0, Math.min(TICK_MS - 1, Math.round(+phase)))};
    BOXES.set(key, box);
    const run = async () => {
      box.timer = null;
      if (BOXES.get(key) !== box) return;
      const began = Date.now(), since = began - box.asked + TICK_MS / 2, due = since > (box.told ? apart : rest());
      if (due && !pageHidden() && !box.busy && began >= BACKOFF.until && began >= box.rests) {
        Object.assign(box, {busy: true, told: false, asked: began, runs: box.runs + 1}); LIVE.ticks += 1;
        try { await fn(); } catch (_) {} finally { box.busy = false; box.rests = Date.now() + REST_SHARE * (Date.now() - began); }
      }
      if (BOXES.get(key) === box) box.timer = setTimeout(run, untilNext(box.phase));
    };
    box.timer = setTimeout(run, now ? 0 : untilNext(box.phase));
    return () => stopEvery(key);
  }
  function tell(...keys) { for (const [key, box] of BOXES) if (!keys.length || keys.includes(key)) box.told = true; }
  const FRAMES = new Map();
  let frameTimer = null;
  function drawFrame() {
    frameTimer = setTimeout(drawFrame, untilNext(0));
    if (pageHidden()) return;
    LIVE.frames += 1;
    for (const draw of FRAMES.values()) { try { draw(Date.now()); } catch (_) {} }
  }
  function frame(key, draw) {
    FRAMES.set(key, draw);
    if (frameTimer == null) frameTimer = setTimeout(drawFrame, untilNext(0));
    return () => FRAMES.delete(key);
  }
  Object.assign(every, {tell, frame});
  function boxes() { return [...BOXES.values()].map(b => ({key: b.key, phase: b.phase, runs: b.runs, busy: b.busy})); }
  const HANDLERS = ['onclick', 'onchange', 'oninput', 'onsubmit', 'onkeydown', 'onkeyup', 'ontoggle', 'onpointerdown'];
  const USER_HELD = {DETAILS: ['open'], DIALOG: ['open']};
  function keyOf(node) {
    if (!node || node.nodeType !== 1) return null;
    return node.getAttribute('data-key') || node.getAttribute('id') || null;
  }
  function sameKind(a, b) { return !!a && !!b && a.nodeType === b.nodeType && a.nodeName === b.nodeName; }
  function written(node) { return node.nodeName === 'INPUT' || node.nodeName === 'TEXTAREA' || node.nodeName === 'SELECT'; }
  function handled(node) { return HANDLERS.some(name => typeof node[name] === 'function'); }
  function carryFolds(from, to) {
    if (typeof from.querySelectorAll !== 'function' || typeof to.querySelectorAll !== 'function') return;
    const before = [...from.querySelectorAll('details')], after = [...to.querySelectorAll('details')];
    if (from.nodeName === 'DETAILS') before.unshift(from);
    if (to.nodeName === 'DETAILS') after.unshift(to);
    if (before.length !== after.length) return;
    before.forEach((was, i) => { after[i].open = was.open; });
  }
  function replaced(from, to) {
    carryFolds(from, to);
    from.replaceWith(to);
    LIVE.replaced += 1;
    return to;
  }
  function patchAttributes(from, to) {
    const held = USER_HELD[from.nodeName] || [];
    const typed = written(from);
    const valueMoved = typed && from.getAttribute('value') !== to.getAttribute('value');
    const checkMoved = typed && from.hasAttribute('checked') !== to.hasAttribute('checked');
    for (const {name} of [...from.attributes]) {
      if (!to.hasAttribute(name) && !held.includes(name)) from.removeAttribute(name);
    }
    for (const {name, value} of [...to.attributes]) {
      if (held.includes(name)) continue;
      if (from.getAttribute(name) !== value) from.setAttribute(name, value);
    }
    if (typed && from !== document.activeElement) {
      if (valueMoved) from.value = to.value;
      if (checkMoved) from.checked = to.checked;
    }
  }
  function patchNode(from, to) {
    if (!sameKind(from, to)) return replaced(from, to);
    if (from.nodeType === 3 || from.nodeType === 8) {
      if (from.nodeValue !== to.nodeValue) from.nodeValue = to.nodeValue;
      return from;
    }
    if (from.nodeType !== 1) return from;
    if (from.hasAttribute('data-keep') && to.hasAttribute('data-keep')) { LIVE.kept += 1; return from; }
    const drawn = to.getAttribute('data-drawn');
    if (drawn != null) {
      if (from.getAttribute('data-drawn') === drawn) { LIVE.kept += 1; return from; }
      return replaced(from, to);
    }
    if (handled(from) || handled(to)) {
      if (from.outerHTML === to.outerHTML) { LIVE.kept += 1; return from; }
      if (written(from) && from === document.activeElement) {
        for (const name of HANDLERS) if (typeof to[name] === 'function') from[name] = to[name];
        patchAttributes(from, to);
        return from;
      }
      return replaced(from, to);
    }
    patchAttributes(from, to);
    patchChildren(from, to);
    return from;
  }
  function patchChildren(from, to) {
    const fresh = [...to.childNodes];
    const keyed = new Map();
    for (const child of from.childNodes) { const k = keyOf(child); if (k != null && !keyed.has(k)) keyed.set(k, child); }
    let cursor = from.firstChild;
    for (const node of fresh) {
      const k = keyOf(node);
      let match = null;
      if (k != null) { match = keyed.get(k) || null; if (match) keyed.delete(k); }
      else if (cursor && keyOf(cursor) == null && sameKind(cursor, node)) match = cursor;
      if (!match) { from.insertBefore(node, cursor); continue; }
      if (match === cursor) cursor = cursor.nextSibling;
      else from.insertBefore(match, cursor);
      patchNode(match, node);
    }
    while (cursor) { const next = cursor.nextSibling; cursor.remove(); cursor = next; }
    LIVE.patched += 1;
    return from;
  }
  function patch(from, to) { return patchNode(from, to); }
  function patchHtml(host, html) {
    if (!host) return host;
    const made = document.createElement('template');
    if (!made || !made.content || typeof host.cloneNode !== 'function' || !host.childNodes) {
      host.innerHTML = String(html ?? '');
      return host;
    }
    made.innerHTML = String(html ?? '');
    const fresh = host.cloneNode(false);
    fresh.append(made.content);
    return patchChildren(host, fresh);
  }
  const INNER = typeof Element !== 'undefined' && Element.prototype
    ? Object.getOwnPropertyDescriptor(Element.prototype, 'innerHTML') : null;
  function liveHost(host) {
    if (!host || !INNER || host.__gsdLive) return host;
    try {
      Object.defineProperty(host, 'innerHTML', {configurable: true,
        get() { return INNER.get.call(this); }, set(value) { patchHtml(this, value); }});
      host.__gsdLive = true;
    } catch (_) {}
    return host;
  }
  function liveHosts(ids) {
    return ids.map(id => liveHost(document.getElementById(id))).filter(host => host && host.__gsdLive).length;
  }
  function drawnSign(text) {
    let h = 2166136261;
    const s = String(text ?? '');
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
    return h.toString(36) + ':' + s.length.toString(36);
  }

  let campaign = null, overview = null;
  function setText(id, text) { const e=document.getElementById(id); if(e&&e.textContent!==String(text))e.textContent=text; }
  function setActivePage(page) {
    document.querySelectorAll('[data-gsd-page]').forEach(a => a.classList.toggle('active', a.dataset.gsdPage === page));
  }
  window.GSD_SET_ACTIVE_PAGE = setActivePage;
  const coreHours = v => ((Number.isFinite(v) ? v : 0) / 3600);
  function computeHours(counts) {
    const seconds = ((counts || {}).compute || {}).core_seconds;
    if (!seconds) return 'warming';
    const hours = coreHours(seconds);
    return (hours >= 10 ? Math.round(hours) : hours.toFixed(1)) + ' core-h accumulated';
  }
  const lastCpu = {value: null, at: 0};
  function cpuShown(value, busy, now = Date.now()) {
    const missed = !Number.isFinite(value) || (value === 0 && busy > 0);
    if (!missed) { lastCpu.value = value; lastCpu.at = now; return {text: pct(value), stale: false}; }
    if (lastCpu.value == null) return {text: pct(value), stale: false};
    return {text: pct(lastCpu.value), stale: true, age: Math.max(0, Math.round((now - lastCpu.at) / 1000))};
  }
  const STUDY_COUNT_FIELDS = ['graph_jobs_created', 'graphs_finished_last_hour', 'completed_graph_realizations',
    'burned_graph_ordinals', 'simulation_leases', 'simulation_executions', 'claims_without_execution'];
  function studyCounts(d) {
    const listed = Array.isArray(d.campaigns) && d.campaigns.length;
    const rows = listed ? d.campaigns.map(c => ({id: String(c.campaign_id), counts: c.runtime_counts || {}}))
      : [{id: String(d.campaign_id ?? campaign ?? ''), counts: d.runtime_counts || {}}];
    const total = {campaigns: rows, compute: {}};
    for (const {counts} of rows) {
      for (const key of STUDY_COUNT_FIELDS) {
        if (counts[key] != null) total[key] = (total[key] || 0) + (Number(counts[key]) || 0);
      }
      for (const [key, value] of Object.entries(counts.compute || {})) {
        total.compute[key] = (total.compute[key] || 0) + (Number(value) || 0);
      }
    }
    return total;
  }
  function paintHost(r) {
    const util = (overview || {}).compute_utilization || {}, bw = r.memory_bandwidth || {}, iowait = ((overview || {}).io_summary || {}).cpu_iowait_percent;
    const cpu = cpuShown(num(r.cpu_percent), Number(util.active_total ?? ((util.simulation_busy||0)+(util.analysis_busy||0))));
    setText('gsdCpu', cpu.text);
    const cpuNode = document.getElementById('gsdCpu');
    if (cpuNode) { if (cpu.stale) cpuNode.classList.add('stale-reading'); else cpuNode.classList.remove('stale-reading'); }
    setText('gsdCpuDetail', `${temp(r.cpu_temperature_celsius)} · ${watts(r.cpu_power_watts)}`);
    setText('gsdRam', `${gib(r.memory_used_bytes)} / ${gib(r.memory_total_bytes)}`);
    setText('gsdRamDetail', `${pct(r.memory_load_percent)} used · ${gib(r.memory_free_bytes)} available`);
    setText('gsdMembw', gbps(bw.bandwidth_gbps));
    const history = `${spark(bw.history_gbps)} ${bw.utilization_percent==null?'':Math.round(bw.utilization_percent)+'%'}`.trim();
    const bwNode = document.getElementById('gsdMembwHistory'); if (bwNode && bwNode.innerHTML !== history) bwNode.innerHTML = history;
    setText('gsdDisk', r.disk_write_bytes_per_second==null ? '—' : `W ${mbps(r.disk_write_bytes_per_second)}`);
    setText('gsdDiskDetail', r.disk_read_bytes_per_second==null ? 'rate warming' : `R ${mbps(r.disk_read_bytes_per_second)} · ${iowait==null?'—':iowait+'%'} wait`);
    return cpu;
  }
  function updateHeader(d, roundtripMs) {
    overview = d;
    const r = d.system_resources || {}, bw = r.memory_bandwidth || {}, util = d.compute_utilization || {};
    const counts = studyCounts(d), cpu = paintHost(r);
    const cpuTile = document.getElementById('gsdCpu');
    const side = r.cpu_power_sidecar || {};
    const sidecarBecause = side.no_watts_because ? `\nWhy: ${side.no_watts_because}` : '';
    const withdrawn = side.watts_withdrawn_age_seconds == null ? ''
      : `\nLast wattage drawn ${Math.round(side.watts_withdrawn_age_seconds)}s ago and withheld since`;
    const startedWhere = side.started_by
      ? `\nSidecar started by the ${side.started_by}, ${side.exec_inside_scratch_namespace
          ? 'inside the scratch namespace' : 'outside the scratch namespace'}`
        + `; btop carries ${(side.btop_capabilities || []).join(', ') || 'no capabilities'}`
      : '';
    const sidecarWhy = side.last_error ? `\nSidecar: ${side.last_error}${sidecarBecause}${withdrawn}${startedWhere}`
      : (side.running === false ? `\nSidecar: not running${sidecarBecause}${startedWhere}`
        : (side.running && side.watts == null
          ? sidecarBecause + withdrawn
            + `\nSidecar running (pid ${side.pid ?? '?'}), ${side.frames_without_watts ?? 0} frame(s) drawn with a temperature and no watts`
            + startedWhere
            + (side.config_seeded_from ? `\nbtop config seeded from ${side.config_seeded_from}` : '\nbtop config is ours, not yours: it has none to copy')
            + (side.cpu_line_without_watts ? `\nLast CPU line: ${side.cpu_line_without_watts.slice(-160)}` : '')
          : ''));
    if (cpuTile) cpuTile.title =
      (cpu.stale ? `CPU ${cpu.text} is the last good reading, ${cpu.age} s ago: the newest sample had none.\n` : '')
      + (r.cpu_power_watts == null
        ? `No CPU package power reading. ${r.cpu_power_detail || 'no detail reported'}${sidecarWhy}`
        : `CPU package power from ${r.cpu_power_source || 'an unnamed source'}: ${r.cpu_power_detail || ''}`)
      + (r.cpu_power_limit_watts == null ? '' : `\nPackage limit ${r.cpu_power_limit_watts} W.`)
      + (r.cpu_temperature_source ? `\nTemperature from ${r.cpu_temperature_source}` : '')
      + (r.cpu_temperature_path ? ` (${r.cpu_temperature_path})` : '')
      + '\nRun `main.py hardware` outside the fleet to compare.';
    const bwTile = document.getElementById('gsdMembwTile');
    const bwZeros = (bw.history_gbps || []).length >= 3 && (bw.history_gbps || []).every(v => +v === 0);
    if (bwTile) bwTile.title =
      (bw.available ? `Memory bandwidth from ${bw.source || 'an unnamed collector'}`
        + (bw.sample_age_seconds == null ? '' : `, its sample ${bw.sample_age_seconds} s old`)
        : `No memory-bandwidth reading: ${bw.status || 'no collector reported'}`)
      + (bw.cap_gbps == null ? '' : `\nCap ${bw.cap_gbps} GB/s (${bw.cap_source || 'unnamed'})`)
      + (bw.available && bw.status ? `\nCollector status: ${bw.status}` : '')
      + (bwZeros ? '\nEvery recent sample reads 0: a collector reading zeros has usually lost the AMD UMC counters '
        + 'to another perf session; `pgrep -af umc_mem_bandwidth` names every one.' : '');
    const active = util.active_total ?? ((util.simulation_busy||0)+(util.film_busy||0)+(util.analysis_busy||0));
    const exposed = util.total_slots ?? util.scheduler_total_slots;
    const runnable = (util.queued_simulations||0) + (util.claimable_analyses||0);
    const bottleneck = d.operational_bottleneck || {};
    const analysesBusy = Number(util.analysis_busy || 0);
    setText('gsdComputeDetail', (analysesBusy ? `${analysesBusy} analys${analysesBusy === 1 ? 'is' : 'es'} · ` : '')
      + computeHours(counts));
    if (util.scheduler_snapshot_inconsistent || (num(exposed) !== null && num(active) > num(exposed))) {
      setText('gsdCompute', `${active} active · updating`);
      const warming = document.getElementById('gsdCompute');
      if (warming) warming.title =
        `${active} executor slots report busy while the scheduler snapshot is still settling, `
        + `so the cap is not quoted.\n${runnable} unit(s) of work runnable.`;
    } else {
      const sim = Number(util.simulation_busy || 0), film = Number(util.film_busy || 0), ana = Number(util.analysis_busy || 0);
      setText('gsdCompute', `${active} active · cap ${exposed ?? '—'}`);
      const computeTile = document.getElementById('gsdCompute');
      if (computeTile) computeTile.title =
        `${active} of ${exposed ?? '—'} executor slots busy: ${sim} running a chain, `
        + `${film ? `${film} visualizing a seed, ` : ''}${ana} running probes.\n`
        + `Capacity verdict: ${bottleneck.state || 'warming'}.`
        + (bottleneck.explanation ? `\n${bottleneck.explanation}` : '')
        + '\nThe full verdict and its storage attribution are on the System page.'
        + '\nThe core-hours below are every campaign of this folder, as GRAPHS is.';
    }
    const ioLabel = bottleneck.state==='DISK_IO_LIMITED' ? 'I/O limiting' : 'not I/O-limited';
    const diskTile = document.getElementById('gsdDisk');
    if (diskTile) diskTile.title =
      `Physical device aggregate. ${ioLabel}.\n`
      + 'Whether disk is the constraint is the capacity verdict, which is on the '
      + 'System page together with the PostgreSQL and scratch-tier attribution '
      + 'that says which writer is responsible.';
    const created = counts.graph_jobs_created || 0;
    const done = counts.completed_graph_realizations || 0;
    const burned = counts.burned_graph_ordinals || 0;
    setText('gsdGraphs', fmt(created));
    const churn = counts.claims_without_execution || 0;
    const spend = counts.compute || {};
    const perHour = counts.graphs_finished_last_hour;
    setText('gsdGraphsDetail', perHour == null ? 'rate warming' : `${fmt(perHour)}/h over the last hour`);
    const graphsTile = document.getElementById('gsdGraphs');
    const shown = counts.campaigns.filter(row => row.id);
    const perCampaign = shown.length > 1 ? '\n\n' + shown.slice()
      .sort((a, b) => a.id.localeCompare(b.id, undefined, {numeric: true}))
      .map(({id, counts: c}) => `${campaignName(id)}: ${fmt(c.graph_jobs_created || 0)} simulations created, `
        + `${fmt(c.completed_graph_realizations || 0)} finished, ${fmt(c.graphs_finished_last_hour || 0)} in the last hour`)
      .join('\n') : '';
    const scope = counts.campaigns.length === 1
      ? (shown.length ? `${campaignName(shown[0].id)}, the folder's only campaign` : "the folder's one campaign")
      : `the ${fmt(counts.campaigns.length)} campaigns of this folder`;
    if (graphsTile) graphsTile.title =
      `${fmt(created)} simulations created in ${scope}, ${fmt(done)} of them finished, ${fmt(perHour || 0)} in the last hour. `
      + 'A simulation grows one graph: one law from one start on one seed at one size. It is created when its size is bought, '
      + 'so the count steps up as sizes are bought and the finished count follows. '
      + 'A seed run again as a longer chain is a second simulation of the same graph, so each campaign\'s row on the '
      + 'Campaigns page gives both: its graphs (each seed of each start of a law at a size once) and its simulations, the '
      + 'finished ones this tile adds up.'
      + perCampaign + '\n\n'
      + (burned
         ? `${fmt(burned)} ordinals were reserved and never used, so codes run ahead of the graph count.`
         : 'No ordinals have been reserved and left unused, so an ensemble code counts graphs.')
      + `\n\n${fmt(counts.simulation_leases || 0)} simulation leases taken, `
      + `${fmt(counts.simulation_executions || 0)} of which started a child process. `
      + 'A lease is counted when a worker claims the row, before anything decides it will run: '
      + 'a job refused on memory or whose lease expires is counted and released without executing.'
      + (churn ? `\n${fmt(churn)} claims were taken and never ran.` : '')
      + `\n\nCompute spent: ${fmt(Math.round(spend.core_seconds || 0))} core-seconds of wall time `
      + 'summed across every attempt. One worker occupies one configured CPU slot, so wall time '
      + 'per attempt is core time.\n'
      + `Simulation ${coreHours(spend.simulation_core_seconds).toFixed(2)} core-h, `
      + `analysis ${coreHours(spend.analysis_core_seconds).toFixed(2)} core-h, `
      + `of which ${coreHours(spend.unsuccessful_core_seconds).toFixed(2)} core-h ended in a `
      + 'non-zero exit. Failed and cancelled attempts are included because they were paid for.';
    setText('gsdFresh', Number.isFinite(roundtripMs) ? Math.round(roundtripMs)+' ms' : 'live');
    setText('gsdApiDetail', 'API round-trip');
    const chip=document.getElementById('gsdCampaignState'); if(chip){chip.textContent=d.paused?'PAUSED':'RUNNING';chip.classList.toggle('paused',!!d.paused)}
    const identity=document.querySelector('.gsd-build-home');
    if(identity){
      identity.classList.toggle('paused',!!d.paused);
      identity.classList.add('build-identity');
      const base=identity.dataset.baseTitle||'';
      identity.title=(d.paused?'FLEET PAUSED \u00b7 ':'')+base;
    }
    window.dispatchEvent(new CustomEvent('rr:overview',{detail:d}));
  }
  let campaignRows = [];
  function studyOf(camp) {
    const row = (campaignRows || []).find(x => String(x.campaign_id) === String(camp));
    const study = row && row.study;
    return study == null || study === '' ? null : String(study);
  }
  const WORK_OF_PART = {N: 'zone neighbours', S: 'more seeds', E: 'zone edges', V: 'the dex check', C: 'central laws', D: 'depth', P: 'the push'};
  function campaignName(id) {
    const row = (campaignRows || []).find(x => String(x.campaign_id) === String(id)) || {};
    return WORK_OF_PART[row.focus_part] || (row.design_kind === 'seed' ? 'the dex' : row.name === 'campaign-standing-controls' ? 'standing controls'
      : row.design_kind === 'blind' ? 'the blind draw' : row.hand_fed ? 'laws put in by hand' : `campaign ${id}`);
  }
  const VIDEOS = '.cls-films', GOING_ON = new WeakSet();
  const videosOf = group => group && typeof group.querySelectorAll === 'function' ? [...group.querySelectorAll('video')] : [];
  const onAPhone = typeof matchMedia === 'function' && matchMedia('(hover: none) and (pointer: coarse)').matches;
  const videoSize = url => onAPhone ? `${url}&size=small` : url;
  const isSmallVideo = video => /[?&]size=small(&|$)/.test(String(video && video.getAttribute && video.getAttribute('src') || ''));
  const SMALL_TRIES = new WeakMap(), SMALL_WAITING = new WeakSet(), SMALL_TRIES_MOST = 200, SMALL_WAITS_MS = 3000;
  function smallVideoAgain(event) {
    const video = event.target, tries = SMALL_TRIES.get(video) || 0;
    if (!isSmallVideo(video) || tries >= SMALL_TRIES_MOST) return;
    SMALL_TRIES.set(video, tries + 1);
    if (!video.paused) SMALL_WAITING.add(video);
    setTimeout(() => {
      if (!video.isConnected || !video.error) return;
      video.load();
      if (SMALL_WAITING.delete(video)) startVideo(video);
    }, SMALL_WAITS_MS);
  }
  function startVideo(video) {
    if (!video.paused) return;
    if (video.error && isSmallVideo(video)) video.load();
    video.muted = true;
    const started = video.play();
    if (started && started.catch) started.catch(() => {});
  }
  const IN_SIGHT = typeof IntersectionObserver === 'function'
    ? new IntersectionObserver(seen => seen.forEach(({target, isIntersecting}) => isIntersecting ? startVideo(target) : (SMALL_WAITING.delete(target), target.pause()))) : null;
  function playTogether(group) {
    if (!group) return;
    GOING_ON.add(group);
    videosOf(group).forEach(video => {
      if (!IN_SIGHT) return startVideo(video);
      IN_SIGHT.unobserve(video);
      IN_SIGHT.observe(video);
    });
  }
  function playOn(group) {
    if (!IN_SIGHT || !GOING_ON.has(group) || videosOf(group).every(video => video.paused)) return;
    videosOf(group).forEach(video => IN_SIGHT.observe(video));
  }
  try {
    document.addEventListener('play', event => {
      const group = event.target && typeof event.target.closest === 'function' ? event.target.closest(VIDEOS) : null;
      if (group && videosOf(group).every(video => video === event.target || video.paused)) playTogether(group);
    }, true);
    document.addEventListener('error', smallVideoAgain, true);
    document.addEventListener('pause', event => {
      const group = event.target && !event.target.error && typeof event.target.closest === 'function' ? event.target.closest(VIDEOS) : null;
      if (group && videosOf(group).every(video => video.paused)) videosOf(group).forEach(video => SMALL_WAITING.delete(video));
    }, true);
  } catch (_) {}
  const NAMES = {laws: {}, codes: {}, at: 0, asked: null};
  const NAMES_EVERY_MS = 60000;
  function shortName(law) {
    const text = String(law || '');
    if (text.length < 16) return text;
    const middle = Math.floor((text.length - 8) / 2);
    return `${text.slice(0, 4)}~${text.slice(middle, middle + 8)}~${text.slice(-4)}`;
  }
  function classOf(law) {
    const number = NAMES.laws[String(law || '')];
    return number == null ? null : +number;
  }
  function lawName(law, number) {
    const n = number !== undefined ? number : classOf(law);
    return `C${n ?? 0} ${shortName(law)}`;
  }
  function lawFile(law) { return `${shortName(law)}.json`; }
  const HIT_CAP = 'hit d32 cap';
  function limitsHtml(lim,{of='its centre',startName=s=>s}={}) {
    if(!lim)return '';
    const run=lim.run||null,rounded=v=>v==null?'':String(Number(Number(v).toPrecision(4))),where=s=>esc(startName(s));
    const paper=e=>e.does==='ends'?`${where(e.start)} ${esc(e.to)}, not ${esc(e.from)}`:`${where(e.start)} ${esc(e.does)}${e.does==='is taken apart'?` by ${e.by==='add'?'an add':'a '+esc(e.by)}`:''}`;
    const ends=to=>{const by=new Map();for(const [s,w] of Object.entries(to||{})){if(!by.has(w))by.set(w,[]);by.get(w).push(where(s))}return [...by.entries()].map(([w,ss])=>`${ss.join(', ')} ${esc(w)}`).join('; ')};
    const told=(value,side,all)=>{const lo=Math.min(side.same_to,side.other_at),hi=Math.max(side.same_to,side.other_at),room=0.04*Math.abs(side.other_at-value);return all.find(e=>e.at>=lo-room&&e.at<=hi+room)};
    const cells=(value,side,all)=>{
      if(!side)return all.length?`<td>${rounded(all[0].at)}</td><td title="${all.slice(1).map(e=>`${rounded(e.at)}: ${paper(e)}`).join('; ')}">${paper(all[0])}${all.length>1?` <span class=muted>and ${all.length-1} beyond</span>`:''}</td>`:'<td class=muted>no edge</td><td></td>';
      if(side.other_at==null)return side.same_to===value?'<td></td><td></td>':`<td class=muted title="nothing changed as far as it was run">no edge to ${rounded(side.same_to)}</td><td></td>`;
      const e=told(value,side,all),held=side.again?Object.keys(side.to||{}).filter(s=>(side.again||{})[s]===side.to[s]).length:null,of=Object.keys(side.to||{}).length;
      return `<td title="the same to ${rounded(side.same_to)}, otherwise at ${rounded(side.other_at)}">${rounded(e?e.at:side.other_at)}</td><td title="${esc(held==null?'one seed':held===of?'the same on another seed':`${held} of ${of} the same on another seed`)}">${ends(side.to)}${e?` <span class=muted title="${esc(e.held_while||'')}">as worked out: ${paper(e)}</span>`:''}</td>`};
    const row=(key,name,value,down,up,dp=[],upp=[])=>`<tr data-key="l${esc(key)}"><td>${esc(name)}</td><td>${rounded(value)}</td>${cells(value,down,dp)}${cells(value,up,upp)}</tr>`;
    const weights=(lim.weights||[]).length?lim.weights:((run||{}).weights||[]).map(w=>({term:w.term,value:w.value,down:[],up:[]}));
    if(!weights.length)return lim.why?`<h3>How far ${of} can go</h3><div class=muted>Not told on paper: ${esc(lim.why)}. Not run yet.</div>`:'';
    const ran=i=>((run||{}).weights||[])[i]||{},nowhere=v=>({same_to:v,other_at:null});
    const rows=weights.map((w,i)=>row(i,w.term,w.value,run?ran(i).down:null,run?ran(i).up:null,w.down,w.up));
    if(run){const t=run.temperature||{},shares=[['locality','locality'],['swap','share of swaps']];
      rows.push(row('t','temperature',t.value,t.down||nowhere(t.value),t.up||nowhere(t.value)));
      for(const [key,name] of shares)if(run[key])rows.push(row(key,name,run[key].value,run[key].down,run[key].up))}
    const formulas=Object.entries(lim.formulas||{}).map(([s,all])=>`<div><b>${where(s)}</b> stays while ${all.map(f=>`<code>${esc(f)}</code>`).join(' and ')}</div>`).join('');
    const knot=!('knot' in lim)?'':`<div title="${esc(lim.knot_rule||'')}">By its degrees it should empty. ${lim.knot?`<b>${esc(lim.knot.knot.replace(/^./,c=>c.toUpperCase()))}</b> stands by itself while ${(lim.knot.while||[]).map(f=>`<code>${esc(f)}</code>`).join(' and ')}, so what is left of a start may hold together.`:'No small knot of links stands by itself, so every start that is not locked empties, given time.'}</div>`;
    const seeds=Object.entries((run||{}).seeds||{}),split=seeds.filter(([,by])=>Object.keys(by).length>1),each=seeds.length?Object.values(seeds[0][1]).reduce((s,k)=>s+k,0):0;
    const agree=!seeds.length?'':`<div class=muted>As drawn, on ${each} seeds at N=1,024: ${split.length?`${split.map(([s,by])=>`${where(s)} ${Object.entries(by).sort((a,b)=>b[1]-a[1]).map(([w,k])=>`${esc(w)} ${k}`).join(', ')}`).join('; ')}; every other start ends the same on all`:'every start ends the same on all'}.</div>`;
    const how=run?`one parameter at a time, every start run at N=1,024 (${Number(run.runs||0).toLocaleString('en-US')} runs${run.told?`, ${Number(run.told).toLocaleString('en-US')} more told by them`:''}), beside what is worked out from single moves`:`one weight at a time, worked out from what each single move costs at N=${Number(lim.n).toLocaleString('en-US')}; nothing was run for it`;
    return `<h3>How far ${of} can go <span class=muted title="${esc([lim.rule,run?lim.run_rule:''].filter(Boolean).join('. '))}">${how}</span></h3><table class="cls-table cls-limits"><thead><tr><th>parameter</th><th>its own</th><th>down to</th><th>there</th><th>up to</th><th>there</th></tr></thead><tbody>${rows.join('')}</tbody></table>${knot}${agree}${formulas?`<details class=dex-fold data-key=lf><summary>As formulas, w() a term's weight</summary>${formulas}</details>`:''}`;
  }
  function sheetsRead(read) {
    const said = (v) => (+v).toFixed(2), one = (name, [least, middle, most]) => `${name} ${said(middle)}${said(least) === said(most) ? '' : ` (${said(least)} to ${said(most)})`}`;
    return [['wide', 'wide'], ['between', 'in between'], ['long', 'long, thin']].filter(([shape]) => (read || {})[shape]).map(([shape, name]) => `${read[shape].runs} ${name}: ${['d_s', 'd_V', 'd_B', 'd_w'].filter((probe) => read[shape][probe]).map((probe) => one(probe, read[shape][probe])).join(', ')}`).join('; ');
  }
  function endWord(word) { return word === 'full' ? HIT_CAP : String(word || 'unread'); }
  function endsNamed(name) { return String(name || '').replace(/\bfull(?=:)/g, HIT_CAP); }
  function lawNameTitle(law, history) {
    const n = classOf(law);
    return `${n == null ? 'not classed by the dex yet' : `class C${n}: how the dex classes this law now`}; law ${String(law || '')}`
      + (history ? `\nits code in its study: ${history}` : '');
  }
  function renameText(text) {
    const codes = NAMES.codes || {};
    return String(text == null ? '' : text).replace(/\b(?:S[A-Za-z0-9._]+?-?)?C\d+-?(?:G\d+|[0-9a-f]{6,64})\b/g,
      code => codes[code] ? lawName(codes[code]) : code);
  }
  function nameQuery(q) {
    const text = String(q || '').trim().toLowerCase().replace(/^c(\d+|\?)\s+/, '');
    return /^[0-9a-f]{1,4}~[0-9a-f]{0,8}(~[0-9a-f]{0,4})?$/.test(text) || /^~[0-9a-f]{1,8}/.test(text) ? text : null;
  }
  function refreshNames(force) {
    if (NAMES.asked) return NAMES.asked;
    if (!force && Date.now() - NAMES.at < NAMES_EVERY_MS) return Promise.resolve(NAMES.laws);
    NAMES.asked = getFresh('/api/names').then(({data: found, changed}) => {
      NAMES.at = Date.now();
      if (changed && found && found.laws && typeof found.laws === 'object') {
        NAMES.laws = found.laws;
        NAMES.codes = found.codes && typeof found.codes === 'object' ? found.codes : {};
        NAMES.at = Date.now();
        try { document.querySelectorAll('[data-gsd-law]').forEach(node => { node.textContent = lawName(node.getAttribute('data-gsd-law')); }); } catch (_) {}
        try { window.dispatchEvent(new CustomEvent('gsd:names')); } catch (_) {}
      }
      return NAMES.laws;
    }).catch(() => NAMES.laws).finally(() => { NAMES.asked = null; });
    return NAMES.asked;
  }
  function lawCode(camp, ordinal, law, study) {
    const s = study !== undefined ? study : studyOf(camp);
    if (ordinal != null && ordinal !== '') return s ? `S${s}-C${camp}-G${ordinal}` : `C${camp}-G${ordinal}`;
    return `${s ? `S${s}-` : ''}C${camp}-${String(law || '').slice(0, 8)}`;
  }
  function lawCodeQuery(q) {
    const m = /^(?:s([a-z0-9._]+?)-?)?(?:b\d+-)?(?:c(\d+))?-?(?:g-?(\d+))?$/.exec(String(q || '').replace(/\s+/g, '').toLowerCase());
    return m && (m[2] != null || m[3] != null) ? {study: m[1] ?? null, campaign: m[2] ?? null, ordinal: m[3] != null ? +m[3] : null} : null;
  }

  function switchCampaign(next) {
    if (!next || String(next) === String(campaign)) return;
    campaign = String(next);
    window.GSD_CAMPAIGN = campaign;
    try {
      const url = new URL(location.href);
      url.searchParams.set('campaign', campaign);
      history.replaceState(null, '', url);
    } catch (err) {  }
    window.dispatchEvent(new CustomEvent('rr:campaign', { detail: { campaign } }));
    poll();
  }

  async function selectCampaign() {
    const rows = await getJson('/api/campaigns');
    campaignRows = Array.isArray(rows) ? rows : [];
    const requested = new URLSearchParams(location.search).get('campaign');
    const chosen = (requested && campaignRows.find(x=>String(x.campaign_id)===String(requested)))
      || campaignRows[0] || {};
    campaign = String(chosen.campaign_id || '1');
    if ((!requested || requested === 'study') && campaignRows.length > 1) {
      try {
        const study = await getJson('/api/landscape/study?meta=1');
        if ((study.batches || []).length > 1) campaign = 'study';
      } catch (err) {  }
    }
    window.GSD_CAMPAIGN = campaign;
    window.dispatchEvent(new CustomEvent('rr:campaign',{detail:{campaign}}));
  }

  async function refreshCampaignList(select) {
    try {
      const rows = await getJson('/api/campaigns');
      campaignRows = Array.isArray(rows) ? rows : campaignRows;
    } catch (err) { return campaignRows; }
    if (select && campaignRows.some(x => String(x.campaign_id) === String(select))) {
      switchCampaign(String(select));
    } else if (campaign !== 'study' && campaignRows.length
               && !campaignRows.some(x => String(x.campaign_id) === String(campaign))) {
      switchCampaign(String(campaignRows[0].campaign_id));
    }
    return campaignRows;
  }
  let failedPolls = 0;
  const STALE_AFTER_MS = 3 * 4000;
  function freshnessOf(response, failed) {
    if (failed >= 2) return {state: 'offline', why: 'the dashboard cannot reach its API; what is shown may be old'};
    if (!response) return {state: 'cold', why: null};
    const error = response.last_refresh_error || null;
    if (response.pending) return {state: 'cold', why: error};
    const age = Number(response.source_age_ms);
    const limit = Number(response.stale_after_ms) > 0 ? Number(response.stale_after_ms) : STALE_AFTER_MS;
    if (error || (Number.isFinite(age) && age > limit)) {
      return {state: 'stale', age, why: error || `the snapshot is ${Math.round(age / 1000)} s old`};
    }
    return {state: 'fresh', age, why: null};
  }
  function showFreshness(fresh, incidents) {
    if (document.body) document.body.dataset.gsdFreshness = fresh.state;
    if (fresh.state === 'stale') {
      setText('gsdFresh', Number.isFinite(fresh.age) ? `${Math.round(fresh.age / 1000)} s old` : 'stale');
      renderIncidentBanner(incidents, fresh.why);
    } else if (fresh.state === 'offline') {
      renderIncidentBanner([], fresh.why, 'the dashboard is offline');
    } else if (fresh.state === 'cold') {
      renderIncidentBanner(fresh.why ? incidents : [], fresh.why);
    } else {
      renderIncidentBanner([], null);
    }
  }
  const ASKED_APART = new Set(['access', 'dashboard_response', 'system_resources']);
  function sameSnapshot(was, now) {
    return !!was && String(was.campaign_id) === String(now.campaign_id) && Object.keys(now).every(key => ASKED_APART.has(key) || was[key] === now[key]);
  }
  async function poll() {
    try {
      if (!campaign) await selectCampaign();
      const asked=campaign;
      refreshNames();
      const t0=performance.now(), d=(await getFresh('/api/overview/'+encodeURIComponent(asked))).data;
      const roundtrip=performance.now()-t0;
      if (String(asked) !== String(campaign)) return;
      failedPolls = 0;
      if (!d.dashboard_response?.pending) {
        if (sameSnapshot(overview, d)) { overview = d; paintHost(d.system_resources || {}); setText('gsdFresh', Math.round(roundtrip)+' ms'); }
        else updateHeader(d,roundtrip);
        showFreshness(freshnessOf(d.dashboard_response, 0), d.dashboard_response?.incidents || []);
      } else {
        setText('gsdFresh',Math.round(roundtrip)+' ms');
        const refreshError=d.dashboard_response?.last_refresh_error;
        setText('gsdApiDetail', refreshError ? `overview refresh failed · ${refreshError}` : 'API warming');
        const apiDetail=document.getElementById('gsdApiDetail');
        if(apiDetail) apiDetail.title = refreshError
          ? `overview refresh failed\n\n${refreshError}\n\nThe dashboard is serving the last good snapshot, so every number on this page may be stale. The full traceback is on stderr and on the System page.`
          : 'API round-trip';
        showFreshness(freshnessOf(d.dashboard_response, 0), d.dashboard_response?.incidents || []);
      }
    } catch (e) {
      failedPolls += 1;
      setText('gsdFresh','offline'); setText('gsdApiDetail',String(e));
      showFreshness(freshnessOf(null, failedPolls), []);
    }
    finally { showClock(); }
  }
  const WORK_GATHER_MS = 1000;
  const EVENTS = {source: null, live: false, last: null, handlers: new Set(), timer: null, said: null, handed: 0, host: {},
                  channel: undefined, following: false, leading: false};
  const EVENTS_NAME = 'gsd-events', LEASE_MS = 6000, RENEW_MS = 2000;
  const TAB_ID = Math.random().toString(36).slice(2) + Date.now().toString(36);
  function heardWork(said) {
    EVENTS.last = Date.now();
    const was = EVENTS.said || {tables: [], readings: false, runs: false};
    EVENTS.said = {tables: [...new Set([...(was.tables || []), ...((said && said.tables) || [])])],
                   readings: !!(was.readings || (said && said.readings)), runs: !!(was.runs || (said && said.runs))};
    for (const [key, box] of BOXES) if (key !== HEADER) box.told = true;
    if (EVENTS.timer) return;
    EVENTS.timer = setTimeout(() => {
      EVENTS.timer = null; EVENTS.handed = Date.now(); const told = EVENTS.said; EVENTS.said = null;
      for (const fn of EVENTS.handlers) { try { fn(told); } catch (_) {} }
      try { window.dispatchEvent(new CustomEvent('gsd:work', {detail: told})); } catch (_) {}
    }, Math.max(EVENTS.handed + WORK_GATHER_MS - Date.now(), Math.floor(Math.random() * TICK_MS)));
  }
  function heardPulse(said) {
    LIVE.pulses += 1;
    if (Number.isFinite(said.at)) { HEARD.server = said.at; HEARD.at = Date.now(); }
    Object.assign(EVENTS.host, said.host || {});
    const moved = said.moved || [];
    if (moved.some(name => campaign === 'study' ? name.startsWith('overview:') : name === `overview:${campaign}`)) tell(HEADER);
    if (moved.length) { try { window.dispatchEvent(new CustomEvent('gsd:moved', {detail: moved})); } catch (_) {} }
    if (pageHidden()) return;
    if (said.host && overview) paintHost(Object.assign({}, overview.system_resources, EVENTS.host));
    showClock();
  }
  function eventsName() { return `${EVENTS_NAME}:${route('/')}`; }
  function tellTabs(kind, body) {
    if (!EVENTS.channel) return;
    try { EVENTS.channel.postMessage(Object.assign({kind}, body || {})); } catch (_) {}
  }
  function eventsChannel() {
    if (EVENTS.channel !== undefined) return EVENTS.channel;
    try { EVENTS.channel = typeof BroadcastChannel === 'function' ? new BroadcastChannel(eventsName()) : null; }
    catch (_) { EVENTS.channel = null; }
    if (EVENTS.channel) EVENTS.channel.onmessage = ev => {
      const told = (ev && ev.data) || {};
      if (told.kind === 'live') EVENTS.live = !!told.live;
      else if (told.kind === 'ask') { if (EVENTS.leading) tellTabs('live', {live: EVENTS.live}); }
      else if (told.kind === 'work') { EVENTS.live = true; heardWork(told.said || {}); }
      else if (told.kind === 'pulse') { EVENTS.live = true; heardPulse(told.said || {}); }
    };
    return EVENTS.channel;
  }
  function openEvents() {
    if (EVENTS.source || typeof EventSource === 'undefined') return EVENTS.source;
    try {
      const source = new EventSource(route('/api/events'));
      EVENTS.source = source; EVENTS.leading = true;
      source.addEventListener('hello', () => { EVENTS.live = true; tellTabs('live', {live: true}); });
      source.addEventListener('work', ev => {
        let said = {}; try { said = JSON.parse(ev.data); } catch (_) {}
        heardWork(said); tellTabs('work', {said});
      });
      source.addEventListener('pulse', ev => {
        let said = {}; try { said = JSON.parse(ev.data); } catch (_) {}
        heardPulse(said); tellTabs('pulse', {said});
      });
      source.onerror = () => { EVENTS.live = false; tellTabs('live', {live: false}); };
    } catch (_) { EVENTS.source = null; EVENTS.leading = false; }
    return EVENTS.source;
  }
  function closeEvents() {
    try { if (EVENTS.source) EVENTS.source.close(); } catch (_) {}
    EVENTS.source = null; EVENTS.leading = false;
  }
  function leaseKey() { return `${eventsName()}:leader`; }
  function readLease() { try { return JSON.parse(localStorage.getItem(leaseKey()) || 'null'); } catch (_) { return null; } }
  function leaseTick() {
    const now = Date.now(), lease = readLease();
    const mine = !!lease && lease.id === TAB_ID;
    if (mine || !lease || !(lease.until > now)) {
      try { localStorage.setItem(leaseKey(), JSON.stringify({id: TAB_ID, until: now + LEASE_MS})); } catch (_) { return openEvents(); }
      const kept = readLease();
      if (kept && kept.id === TAB_ID) return openEvents();
    }
    if (EVENTS.source) closeEvents();
    return null;
  }
  function leaveLease() {
    const lease = readLease();
    if (lease && lease.id === TAB_ID) { try { localStorage.removeItem(leaseKey()); } catch (_) {} }
  }
  function followEvents() {
    if (EVENTS.following || typeof EventSource === 'undefined') return EVENTS.source;
    EVENTS.following = true;
    const channel = eventsChannel();
    tellTabs('ask');
    const locks = typeof navigator !== 'undefined' && navigator ? navigator.locks : null;
    if (channel && locks && typeof locks.request === 'function') {
      try {
        Promise.resolve(locks.request(eventsName(), () => new Promise(() => { openEvents(); }))).catch(() => openEvents());
        return EVENTS.source;
      } catch (_) {}
    }
    if (channel) {
      leaseTick();
      setInterval(leaseTick, RENEW_MS);
      try { addEventListener('pagehide', leaveLease); } catch (_) {}
      return EVENTS.source;
    }
    return openEvents();
  }
  function onWork(fn) { EVENTS.handlers.add(fn); followEvents(); return () => EVENTS.handlers.delete(fn); }
  function installRouter() {
    document.addEventListener('click', ev => {
      const a=ev.target.closest('a[data-gsd-page]');
      if(!a || !window.GSD_NAVIGATE || ev.defaultPrevented || ev.button!==0 || ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.altKey) return;
      ev.preventDefault(); window.GSD_NAVIGATE(a.dataset.gsdPage, a.getAttribute('href'));
    });
  }
  let headerHeight = null;
  function measureHeaderHeight(host) {
    const el = host || document.getElementById('gsdSystemHeader');
    if (!el) return headerHeight;
    const box = typeof el.getBoundingClientRect === 'function' ? el.getBoundingClientRect() : null;
    const measured = Math.round((box && box.height) || el.offsetHeight || 0);
    if (!(measured > 0) || measured === headerHeight) return headerHeight;
    headerHeight = measured;
    document.documentElement.style.setProperty('--gsd-header-h', measured + 'px');
    try { window.dispatchEvent(new CustomEvent('rr:hero-metrics', {detail: {headerHeight: measured}})); }
    catch (_) {}
    return measured;
  }
  function watchHeaderHeight(host) {
    measureHeaderHeight(host);
    if (typeof ResizeObserver === 'function') {
      try { new ResizeObserver(() => measureHeaderHeight(host)).observe(host); } catch (_) {}
    }
    addEventListener('resize', () => measureHeaderHeight(host));
  }

  const headerHost = makeHeader();
  document.querySelectorAll('a[data-gsd-route]').forEach(a => a.setAttribute('href', route(a.dataset.gsdRoute)));
  const ADMIN_SAYS = {
    link: ['admin', 'ok', "This browser keeps this run's admin link: every page and every new tab is admin, until you sign out or the fleet starts again."],
    passphrase: ['admin, this tab', 'ok', 'This tab is admin by the passphrase, until it is closed or signed out. A new tab is not.'],
    stale: ['admin link from an earlier run', 'warn', "This page's admin link is not this run's. Every start makes a new one and the old one stops working, so the page has let it go. Open the link the run made (var/run/dashboard-admin)."],
    refused: ['passphrase not taken', 'warn', "The passphrase in this page's address was not taken, and the page has let it go. A wrong one is answered after a second, one at a time; the System page tells an admin whether a passphrase is in force."],
  };
  const ACCESS_AGAIN_MS = 1500, ACCESS_EVERY_MS = 30000, ACCESS_TRIES = 8;
  let lastAccess = null, accessTries = 0;
  function doorLines() {
    const held = DOOR.held, a = lastAccess || {}, g = a.guesses || {}, r = a.refused || {};
    const who = held.sure ? (held.how === DOOR.PASSPHRASE ? 'this tab is admin by the passphrase, until it is closed or signed out' : "this browser keeps this run's admin link: every page and new tab is admin until sign out or the next start")
      : held.refused ? (held.refused === DOOR.PASSPHRASE ? "the passphrase this page was given was not taken" : "the admin link this page was given is not this run's")
      : 'a viewer: this page changes nothing';
    const lines = [['this page', who]];
    if (a.passphrase) lines.push(['passphrase', a.passphrase.said]);
    if (lastAccess) {
      lines.push(['wrong tokens', `${fmt(g.wrong)} since this run began, each answered after ${g.wait_seconds ?? 1} s; ${fmt(g.not_judged)} not judged while one waited`]);
      lines.push(['refused changes', `${fmt(r.stale)} with an admin link not this run's, ${fmt(r.none)} with none`]);
      if (a.admin_rule) lines.push(['who is admin', a.admin_rule]);
    }
    return lines;
  }
  function paintAccess() {
    const held = DOOR.held;
    document.documentElement.dataset.admin = held.sure ? 'current' : held.refused ? 'stale' : 'none';
    const said = held.sure ? ADMIN_SAYS[held.how] : held.refused ? ADMIN_SAYS[held.refused === DOOR.PASSPHRASE ? 'refused' : 'stale'] : null;
    const badge = document.getElementById('gsdAdmin'), out = document.getElementById('gsdSignOut'), door = document.getElementById('gsdDoor');
    if (badge) {
      badge.hidden = !said;
      if (said) { badge.textContent = said[0]; badge.className = 'gsd-admin-link ' + said[1]; badge.title = said[2]; }
    }
    if (out) out.hidden = !held.sure;
    if (door) door.innerHTML = `<table class="gsd-door"><tbody>${doorLines().map(([k, v]) => `<tr><th>${esc(k)}</th><td>${esc(v)}</td></tr>`).join('')}</tbody></table>`;
  }
  async function refreshAccess() {
    const offered = DOOR.offered();
    let said = null;
    try {
      const r = await timedFetch(api('/api/access'), {cache: 'no-store', headers: Object.assign({'X-GSD-Page': pageName()}, offered ? {'X-GSD-Admin-Token': offered} : {})}, GET_DEADLINE_MS);
      if (r.ok) said = await r.json();
    } catch (_) { said = null; }
    if (!said || !said.link || said.link === 'busy') {
      if (offered && !DOOR.held.sure && accessTries++ < ACCESS_TRIES) await new Promise(done => setTimeout(done, ACCESS_AGAIN_MS)).then(refreshAccess);
      return;
    }
    accessTries = 0;
    lastAccess = said;
    const again = DOOR.heard(offered, said.link, said.by);
    paintAccess();
    if (again) await refreshAccess();
  }
  function signOut() { DOOR.signOut(); paintAccess(); return refreshAccess(); }
  try { paintAccess(); } catch (_) {}
  doorOpened = refreshAccess().catch(() => {});
  setInterval(() => { if (!pageHidden()) refreshAccess().catch(() => {}); }, ACCESS_EVERY_MS);
  try {
    addEventListener('storage', e => {
      try {
        if (!e || e.key !== DOOR.KEY || e.storageArea !== localStorage || !DOOR.elsewhere(e.newValue)) return;
        paintAccess(); refreshAccess().catch(() => {});
      } catch (_) {}
    });
  } catch (_) {}
  if (headerHost) {
    let theme='dark'; try { theme=localStorage.getItem('gsd-theme')||'dark'; } catch(_) {}
    applyTheme(theme);
    document.getElementById('gsdTheme').onclick=()=>applyTheme(document.documentElement.dataset.theme==='dark'?'light':'dark');
    document.getElementById('gsdSignOut').onclick=()=>{ signOut().catch(() => {}); };
    installRouter(); watchHeaderHeight(headerHost); followEvents(); every(HEADER, poll, {phase: 0, apart: 0, rest: () => EVENTS.live ? HEARTBEAT_MS : ASK_MS});
  }

  const LOCAL_ZONE = (() => {
    try { return Intl.DateTimeFormat().resolvedOptions().timeZone || 'local'; }
    catch (e) { return 'local'; }
  })();

  function parseUtc(value){
    if(value==null||value==='') return null;
    const text=String(value).trim();
    if(text==='—'||text==='-') return null;
    const normalised=/[Zz]$|[+-]\d{2}:?\d{2}$/.test(text)?text:text.replace(' ','T')+'Z';
    const parsed=new Date(normalised);
    return Number.isNaN(parsed.getTime())?null:parsed;
  }

  const FORMATS=new Map();
  function formatOf(opts){
    const key=JSON.stringify(opts);
    if(!FORMATS.has(key)) FORMATS.set(key,new Intl.DateTimeFormat(undefined,opts));
    return FORMATS.get(key);
  }

  function localTime(value,{seconds=true,dateOnly=false}={}){
    const parsed=parseUtc(value);
    if(!parsed) return value==null?'—':String(value);
    const opts=dateOnly
      ? {year:'numeric',month:'short',day:'2-digit'}
      : {year:'numeric',month:'short',day:'2-digit',hour:'2-digit',minute:'2-digit',
         ...(seconds?{second:'2-digit'}:{}) ,hour12:false};
    try { return formatOf(opts).format(parsed); }
    catch (e) { return String(value); }
  }

  function localTimeHtml(value,opts){
    const parsed=parseUtc(value);
    if(!parsed) return esc(value==null?'—':String(value));
    return `<span class="local-time" title="${esc(String(value))} (UTC)">`
      + `${esc(localTime(value,opts))}</span>`;
  }

  function relativeTime(value){
    const parsed=parseUtc(value);
    if(!parsed) return '';
    const seconds=Math.round((Date.now()-parsed.getTime())/1000);
    const abs=Math.abs(seconds), suffix=seconds>=0?'ago':'from now';
    if(abs<60) return `${abs}s ${suffix}`;
    if(abs<3600) return `${Math.round(abs/60)}m ${suffix}`;
    if(abs<86400) return `${Math.round(abs/3600)}h ${suffix}`;
    return `${Math.round(abs/86400)}d ${suffix}`;
  }

  const hoverRegions=new Set();
  let pinnedKey=null;

  function registerLiveRegion(element){
    if(!element||hoverRegions.has(element)) return;
    for(const known of hoverRegions){ if(known.isConnected===false) hoverRegions.delete(known); }
    hoverRegions.add(element);
    const replay=()=>{ if(element._deferredRedraw){const fn=element._deferredRedraw;element._deferredRedraw=null;fn();} };
    element.addEventListener('pointerenter',()=>{element.dataset.hovering='1';});
    element.addEventListener('pointermove',replay);
    element.addEventListener('pointerleave',()=>{ delete element.dataset.hovering; replay(); });
  }


  function deferrableRedraw(element,redraw,{force=false}={}){
    if(force||!element||!element.dataset.hovering){ if(element) element._deferredRedraw=null; return false; }
    element._deferredRedraw=redraw;
    return true;
  }

  function setPinned(key){ pinnedKey=key||null; }
  function getPinned(){ return pinnedKey; }
  window.GSD_SYSTEM={playTogether,playOn,onAPhone,videoSize,isSmallVideo,lawFile,limitsHtml,signOut,get admin(){return {sure:DOOR.held.sure,how:DOOR.held.how,kept:DOOR.held.kept,refused:DOOR.held.refused};},get access(){return lastAccess;},duration,tableSort,tableFilter,tableNextSort,tableArrow,tableRows,tableHtml,progressState,progressBar,createHttpClient,liveResource,lawHref,copyText,every,stopEvery,boxes,getFresh,patch,patchChildren,patchHtml,liveHost,liveHosts,drawnSign,TICK_MS,get live(){return Object.assign({},LIVE);},onWork,followEvents,heardWork,get eventsLive(){return EVENTS.live},get eventsLeading(){return EVENTS.leading},get backoff(){return Object.assign({},BACKOFF);},pageHidden,freshnessOf,STALE_AFTER_MS,api,getJson,postJson,headers,route,esc,fmt,gib,mbps,measureHeaderHeight,updateHeader,registerLiveRegion,deferrableRedraw,setPinned,getPinned,localTime,localTimeHtml,relativeTime,parseUtc,LOCAL_ZONE,clockLocal,showClock,heardServer,get heard(){return {server:HEARD.server,at:HEARD.at};},switchCampaign,refreshCampaignList,studyOf,campaignName,lawCode,lawCodeQuery,lawName,shortName,lawNameTitle,sheetsRead,endWord,endsNamed,classOf,refreshNames,nameQuery,renameText,set campaignRows(v){campaignRows=Array.isArray(v)?v:[];},get campaignRows(){return campaignRows;},get campaign(){return campaign;},get overview(){return overview;}};
})();
