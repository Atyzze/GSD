(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc;
  let data=null, busy=false, note='', wired=false, settingsOpen=false, lawsOpen=false, aloneOpen=false, foldedOpen={}, classOpen={}, dexChangesOpen=false, schemeOpen=false, universalityOpen=false, foundOpen=false, pendingTicks={}, offsetMs=0, ticking=false;
  const num=v=>Number(v).toLocaleString('en-US');
  const size=v=>v==null?'not yet':num(v);
  const radiusText=r=>{const x=Number(r);return x<1e-3?x.toExponential(0):String(x)};
  const short=id=>String(id||'').slice(0,10);
  function lawHref(law,camp){const raw=SYS.route('/candidate'),parts=raw.split('#');let u=parts[0]+'?candidate='+encodeURIComponent(law||'');if(camp!=null&&camp!=='')u+='&campaign='+encodeURIComponent(camp);return u+(parts[1]?'#'+parts[1]:'')}
  function originText(o){return o?`<span class="muted map-origin" title="seeded from ${esc(o.bundle||'its bundle')}: its code and score in study ${esc(o.study||'?')}">from ${esc(o.code||'?')}, ${esc(o.score)} there</span>`:''}
  function lawLink(law,camp,label,origin){return `<a class="candidate-link map-law" href="${esc(lawHref(law,camp))}" title="the law page of ${esc(law||'')}">${esc(label||short(law))}</a>${origin?' '+originText(origin):''}`}
  function scoreText(e){return e&&e.standing==='bundle'&&e.origin?`${esc(e.score)} <span class=muted title="it stands on its bundle's score until this folder reads it at 16,384">in study ${esc(e.origin.study||'?')}'s bundle</span>`:esc(e&&e.score)}
  function ringsText(rings){return (rings||[]).map(([r,c])=>`${radiusText(r)}:${c}`).join(', ')}
  function parseRings(text){
    const rings=String(text||'').split(',').map(part=>part.trim()).filter(Boolean).map(part=>{
      const m=/^([0-9.eE+-]+)\s*:\s*(\d+)$/.exec(part);
      if(!m||!isFinite(+m[1]))throw new Error(`"${part}" is not radius:laws`);
      return [+m[1],+m[2]]});
    if(!rings.length)throw new Error('give at least one ring, as radius:laws');
    return rings}
  function bar(row){
    const all=Math.max(1,row.laws),part=(k,cls)=>row[k]?`<span class="map-bar-${cls}" style="width:${(100*row[k]/all).toFixed(1)}%"></span>`:'';
    return `<span class=map-bar title="${esc(row.alike)} alike, ${esc(row.other)} other, ${esc(row.waiting)} waiting">${part('alike','alike')}${part('other','other')}${part('waiting','waiting')}</span>`}
  const pad=v=>String(v).padStart(2,'0');
  function forText(s){if(s==null||!isFinite(+s))return '';s=Math.max(0,Math.round(+s));if(s<60)return `${s} s`;if(s<3600)return `${Math.floor(s/60)}:${pad(s%60)}`;return `${Math.floor(s/3600)} h ${pad(Math.floor((s%3600)/60))} min`}
  function longText(s){s=Math.max(0,+s||0);if(s<90)return `${Math.round(s)} s`;const m=Math.round(s/60);return m<90?`${m} min`:`${Math.floor(m/60)} h ${pad(m%60)} min`}
  function clockText(utc){return SYS.clockLocal(utc)}
  function since(utc,seconds){return `<span class=map-since data-map-since="${esc(utc||'')}">${esc(forText(seconds))}</span>`}
  function secondsOf(utc){const at=Date.parse(String(utc||''));return isFinite(at)?Math.max(0,(Date.now()-offsetMs-at)/1000):null}
  function runBar(r){const share=r.typical?Math.min(1,(+r.seconds||0)/+r.typical):0;return r.typical?`<span class="map-run-bar${(+r.seconds||0)>+r.typical?' over':''}" title="running for its typical time at this size: past the end it runs longer than the median" data-map-since="${esc(r.started_utc||'')}" data-map-typical="${esc(r.typical)}"><span style="width:${(100*share).toFixed(1)}%"></span></span>`:''}
  function tick(){
    const root=document.getElementById('gsdMap');if(!root||root.hidden)return;
    root.querySelectorAll('[data-map-since]').forEach(el=>{const s=secondsOf(el.getAttribute('data-map-since'));if(s==null)return;const typical=+el.getAttribute('data-map-typical');
      if(typical){const fill=el.firstElementChild;if(fill)fill.style.width=`${(100*Math.min(1,s/typical)).toFixed(1)}%`;el.classList.toggle('over',s>typical)}else el.textContent=forText(s)})}
  const STAGE_ORDER=['running','queued','being read','waiting for the decider','its next size due','held','failed','decided','not started','read'];
  function whereText(w,read_n){
    const at=w.n!=null?` N=${num(w.n)}`:'';
    if(w.stage==='running')return `running at${at}: ${num(w.done||0)} of ${num(w.seeds||3)} seeds done, ${num(w.running||0)} running${w.queued?`, ${num(w.queued)} queued`:''}`;
    if(w.stage==='queued')return `queued at${at}: ${num(w.done||0)} of ${num(w.seeds||3)} seeds done, ${num(w.queued||0)} waiting for a worker`;
    if(w.stage==='being read')return `its probes being read at${at}`;
    if(w.stage==='waiting for the decider')return `${at.trim()} done and read, waiting for the decider`;
    if(w.stage==='its next size due')return `sent on to${at}, its runs not made yet`;
    if(w.stage==='held')return `<b class=warn>held at${at}</b> (${esc(w.rule||'')})`;
    if(w.stage==='failed')return `<b class=warn>failed at${at}</b>`;
    if(w.stage==='decided')return `decided at${at} (${esc(w.rule||'')}): read at the focus's next step`;
    if(w.stage==='read')return `read at N=${num(read_n)}`;
    return 'not started: no run made yet'}
  function soFarText(p){const s=p.so_far;if(!s)return '<span class=muted>no size read yet</span>';return `${esc(num(s.n))}: ${esc(s.kind)}${s.alike==null?'':s.alike?' <span class=good title="the law in focus reads the same at this size">✓</span>':` <span class=warn title="the law in focus reads ${esc(s.law_reads)} at this size">✗</span>`}`}
  function partText(p){return p.part==='neighbour'?`ring ${esc(radiusText(p.radius))}`:p.part==='term off'?`${esc(p.term)} off`:'on a line to a boundary'}
  function zoneLaws(z){
    const pts=((z&&z.points)||[]).slice().sort((a,b)=>STAGE_ORDER.indexOf(a.where.stage)-STAGE_ORDER.indexOf(b.where.stage)||(+b.where.seconds||0)-(+a.where.seconds||0));
    if(!pts.length)return '';
    const read_n=(z.ladder||[]).slice(-1)[0]||16384;
    const rows=pts.map(p=>`<tr class="map-stage-${esc(String(p.where.stage).replace(/\s+/g,'-'))}"><td>${lawLink(p.law,z.campaign,p.label)}</td><td>${partText(p)}</td><td>${whereText(p.where,read_n)}</td><td>${p.where.since?since(p.where.since,p.where.seconds):''}</td><td>${soFarText(p)}</td><td>${p.verdict==null?'<span class=muted>not yet</span>':`${esc(p.verdict)} ${p.alike?'<b class=good>alike</b>':'<b class=warn>other</b>'}`}</td></tr>`).join('');
    return `<details class=map-zone-laws id=mapZoneLaws${lawsOpen?' open':''}><summary>every law of the zone, where it stands now (${esc(num(pts.length))})</summary>
      <table class=map-zone-table><thead><tr><th>law</th><th>its part</th><th>where it stands</th><th title="how long it has stood there">for</th><th title="its kind at the largest size all its seeds have read, against the law in focus at that size">so far</th><th>read at ${esc(num(read_n))}</th></tr></thead><tbody>${rows}</tbody></table></details>`}
  function zoneStrip(d){
    const z=d&&d.zone_now;if(!z)return '';
    if(z.error)return `<div class="map-zone-now warn">the zone's live reading failed: ${esc(z.error)}</div>`;
    const w=z.workers||{}, an=z.analyses||{}, zone=z.zone;
    const who=['the N-push','zone','zone seeds','depth','Dex laws','blind','other'].filter(k=>w[k]).map(k=>`${esc(k)} <b>${esc(num(w[k]))}</b>`).join(' · ')||'<b class=warn>nothing running</b>';
    const asked='';
    const first=z.zone_first||{}, behind=((first.N||{}).waiting||0)+((first.S||{}).waiting||0);
    const earlier=(z.running||[]).filter(r=>/^an earlier law/.test(r.part||'')).length;
    const back=behind||earlier?` · <span title="runs of laws no longer in focus: they wait behind the runs of the law in focus and take a worker only when it has none queued">earlier laws' zones: ${esc(num(earlier))} running, ${esc(num(behind))} queued behind this law's</span>`:'';
    let html=`<div class=map-zone-workers>running now: ${who}${asked}${back} · probes ${esc(num(an.running||0))} running, ${esc(num(an.queued||0))} queued</div>`;
    if(zone){
      const p=zone.pace||{}, lastAt=(zone.points||[]).map(x=>x.read_at).filter(Boolean).sort().slice(-1)[0];
      const probes=zone.probes_waiting||0;
      const eta=zone.eta_seconds!=null?`about <b>${esc(longText(zone.eta_seconds))}</b> of work left at its ${esc(num(w.zone||0))} zone workers now${zone.left_unknown?', some sizes not timed yet':''} <span class=muted>(at most: a law stopped by a rule needs less)</span>`:p.read>=p.of?'every law of the zone read':probes?`its runs are done: <b>${esc(num(probes))}</b> probe readings to come, read before any other work`:w.zone?'':'<b class=warn>no zone worker is running now</b>';
      html=`<div class=map-zone-now>on it for <b>${since(p.began_utc,p.on_it_seconds)}</b>${p.began_utc?` (since ${esc(clockText(p.began_utc))})`:''} · <b>${esc(num(p.read))} of ${esc(num(p.of))}</b> of its laws read, ${esc(num(p.read_last_hour||0))} in the last hour${lastAt?`, the last ${since(lastAt,p.last_read_seconds)} ago`:''} · ${eta}</div>`+html}
    return html}
  function stageText(s){return {neighbourhood:'reading its neighbourhood',boundaries:'halving its boundaries',mapped:'mapped',unconfirmed:'a lucky hit: no zone found around it, kept to revisit',invalidated:'invalidated',parked:'parked: its class keeps a lattice, nothing to search'}[s]||String(s||'')}
  function controls(d){
    const f=d&&d.focus, studies=(d&&d.studies)||[];
    const said=note?`<div class="muted map-note">${esc(note)}</div>`:'';
    if(!f){
      const options=studies.map(s=>`<option value="${esc(s.study)}">study ${esc(s.study)} (${esc(s.campaigns)} campaigns)</option>`).join('');
      return `<div class=toolbar><span class=muted>no focus in this folder</span>${studies.length?`<select id=mapStudy data-admin-write>${options}</select><button type=button class=gsd-control data-admin-write data-map-do=start>start the focus</button>`:'<span class=muted>and no study to focus on</span>'}</div>${said}`}
    const s=f.settings||{}, next=f.next_settings;
    const camps=f.campaigns||{};
    const work=(d&&d.work)||{};
    const workText=[['N','zone worker, neighbours'],['S','zone worker, more seeds'],['P','the N-push']].map(([k,name])=>{const r=work[k]||{};return `${name} (C${esc(r.campaign||camps[k]||'?')}): running ${esc(num(r.running||0))}, queued ${esc(num(r.queued||0))}, ${esc(num(r.done||0))} done${r.deepest?`, deepest N=${esc(num(r.deepest))}`:''}`}).join(' · ');
    return `<div class="map-doing${f.failing?' warn':''}" id=mapDoing title="what the focus does now and why, read every 4 s"><b>${esc(f.doing||'the focus waits for its first step')}</b></div>
      <div class=muted>study <b>${esc(f.study)}</b> · ${f.stopped?'<b class=warn>the focus is off</b>':'the focus runs'}</div>
      ${orderLine(d)}
      <div class=muted>${workText}</div>
      <details class=map-settings id=mapSettings${settingsOpen?' open':''}><summary>the focus’s settings: how it maps a law (rarely changed; a change applies from the next law)</summary>
      <ul class="muted map-settings-words">
        <li><b>rings</b>: how far from the law its neighbours are drawn, and how many on each ring: <code>0.1:8</code> is 8 laws whose couplings differ by up to 10%.</li>
        <li><b>confirm at 0.1 by</b>: the share of the 0.1 ring that must read the law’s own kind before its kind counts as confirmed.</li>
        <li><b>deep laws</b>: how many of the best laws the focus keeps in its depth list: a law goes deeper only on the Top page's push list.</li>
        <li><b>widest ring</b>: the farthest the rings go out when a zone is mapped outward.</li>
        <li><b>inside a zone below</b>: a law closer than this share of a mapped zone’s reach to it counts as inside it, and is not focused on again.</li>
        <li><b>a type known after</b>: how many laws of a type must be mapped before the focus prefers types it knows less.</li></ul>
      <div class=toolbar><label class=muted>rings <input id=mapRings data-admin-write type=text value="${esc(ringsText((next||s).radii))}" style="width:26em"></label>
        <label class=muted>confirm at ${esc(radiusText(s.confirm_radius))} by <input id=mapConfirm data-admin-write type=number min=0.5 max=1 step=0.01 value="${esc((next||s).confirm_share)}" style="width:5em"></label>
        <label class=muted>deep laws <input id=mapContenders data-admin-write type=number min=0 max=20 step=1 value="${esc((next||s).contenders)}" style="width:4em"></label>
        <label class=muted>widest ring <input id=mapOutward data-admin-write type=number min=0.1 max=0.95 step=0.05 value="${esc((next||s).outward_most)}" style="width:5em"></label>
        <label class=muted>inside a zone below <input id=mapInside data-admin-write type=number min=0 max=1 step=0.05 value="${esc((next||s).inside_share)}" style="width:5em"> of its reach</label>
        <label class=muted title="the focus takes first the law whose type is least known; a type counts as known once this many of its laws are mapped, a one-dimensional form (a ring or a line) counting one from the start">a type known after <input id=mapPerType data-admin-write type=number min=1 max=50 step=1 value="${esc((next||s).mapped_per_type??3)}" style="width:4em"> laws</label>
        <button type=button class=gsd-control data-admin-write data-map-do=settings>apply from the next law</button></div>
      ${next?`<div class=muted>the next law takes: rings ${esc(ringsText(next.radii))}, confirmed by ${esc(next.confirm_share)}, ${esc(next.contenders)} deep laws, rings to ${esc(next.outward_most)}</div>`:''}</details>${said}`}
  function orderLine(d){
    const o=(d&&d.zone_now&&d.zone_now.order)||{}, names=o.names||['the zone of the law in focus','the N-push','the Dex laws read again','the blind draw',"earlier laws' leftovers"];
    const queued=o.queued||{};
    const steps=names.map((n,i)=>`${i+1} ${i===o.tier?`<b>${esc(n)}</b>`:esc(n)}${queued[n]!=null?` <span class=muted>(${esc(num(queued[n]))} queued)</span>`:''}`).join(' \u2192 ');
    return `<div class="map-order" title="within the mode it is in, the fleet takes its work in this order, runs and probes alike: each step takes a worker only when the steps before it have nothing queued, and a run under way is never stopped for one before it; work of another mode waits for its mode">the fleet\u2019s order within its mode: ${steps}${o.held?` \u00b7 next in line: <b>${esc(o.name)}</b>, <span class=warn>held: ${esc(o.held)}</span>`:o.name?` \u00b7 now on: <b>${esc(o.name)}</b>`:''}</div>`}
  function listTable(d,which){
    const rows=((d&&d.focus&&d.focus.lists)||{})[which]||[];
    if(!rows.length)return `<div class=empty>${which==='focus'?'no scoring law waits for the focus':'no law to take deeper yet'}</div>`;
    return `<table class=map-queue><thead><tr><th></th><th>law</th><th>score</th><th>type</th><th>identified from</th><th></th></tr></thead><tbody>${rows.map((e,i)=>`<tr><td class=muted>${i+1}</td><td>${lawLink(e.law,e.campaign,e.label,e.origin)}${e.placed?' <span class=muted title="placed by hand">\u2022</span>':''}</td><td>${scoreText(e)}</td><td>${esc(e.type||'not read yet')}</td><td>${e.identified_from?`N=${esc(num(e.identified_from))}`:'<span class=muted>not yet</span>'}</td><td><button type=button class=chip data-admin-write data-map-do=order data-map-list="${which}" data-map-move=up data-map-law="${esc(e.law)}" ${i?'':'disabled'}>\u2191</button> <button type=button class=chip data-admin-write data-map-do=order data-map-list="${which}" data-map-move=down data-map-law="${esc(e.law)}" ${i<rows.length-1?'':'disabled'}>\u2193</button>${which==='focus'?` <button type=button class=chip data-admin-write data-map-do=skip data-map-law="${esc(e.law)}">skip</button>`:(e.in_depth?' <span class=muted>in the depth campaign</span>':'')}</td></tr>`).join('')}</tbody></table><div class=toolbar><button type=button class=chip data-admin-write data-map-do=order data-map-list="${which}" data-map-move=reset title="forget the order set by hand and take the suggested one">the suggested order</button></div>`}
  function current(d){
    const c=d&&d.focus&&d.focus.current;
    if(!c&&d&&d.focus&&(d.focus.aside||[]).length)return `<div class=empty>no zone is left to begin: the focus waits for the edges read beside it</div>${waitsLine(d)}${asideBlock(d)}`;
    if(!c){const k=d&&d.focus&&d.focus.dex_check,doing=String((d&&d.focus&&d.focus.doing)||'');return `<div class=empty>${!(d&&d.focus)?'no focus in this folder':k&&!k.zone?'no law is in focus while the dex is verified: the first zone is chosen, and its centre taken, once every law of the dex has read again':doing.startsWith('idle: no law scores')?'no law is in focus now: no law scores here yet':'no law is in focus now: every scoring law is mapped, inside a mapped zone, or skipped'}</div>`}
    const z=(d.zone_now&&d.zone_now.zone)||null, live=(z&&z.rings)||{};
    const liveCells=k=>{const r=live[k];if(!r)return '<td colspan=6 class=muted>live reading not here</td>';const between=(r['waiting for the decider']||0)+(r['its next size due']||0)+(r.decided||0),stuck=(r.held||0)+(r.failed||0),seen=(r.alike_so_far||0)+(r.other_so_far||0);
      return `<td>${esc(num(r.running||0))}</td><td>${esc(num(r.queued||0))}</td><td>${esc(num((r['being read']||0)+between))}</td><td>${stuck?`<b class=warn>${esc(num(stuck))}</b>`:'0'}</td><td>${esc(num(r['not started']||0))}</td><td>${seen?`${esc(num(r.alike_so_far||0))} of ${esc(num(seen))}`:'<span class=muted>none yet</span>'}</td>`};
    const rows=Object.entries(c.radii||{}).sort((a,b)=>+a[0]-+b[0]).map(([r,row])=>`<tr><td>${esc(radiusText(r))}</td><td>${esc(row.laws)}</td><td>${esc(row.read??'')}</td><td>${esc(row.alike)}</td><td>${esc(row.other)}</td><td>${esc(row.waiting)}</td>${liveCells(r)}<td>${bar(row)}</td></tr>`).join('')
      +['term off','line'].filter(k=>live[k]).map(k=>{const r=live[k];return `<tr><td>${k==='term off'?'terms off':'boundary lines'}</td><td>${esc(r.laws)}</td><td>${esc(r.read)}</td><td colspan=2 class=muted>see below</td><td>${esc(num(r.laws-r.read))}</td>${liveCells(k)}<td></td></tr>`}).join('');
    const seeds=c.seeds, sens=c.sensitivity;
    const at=Object.values(seeds&&seeds.compared_at||{}),atText=at.length?` at N=${esc(num(Math.max(...at)))}`:'';
    const seedLine=seeds?`its own campaign's seeds: ${Object.entries(seeds.own||{}).map(([k,v])=>`${esc(k)} ${esc(v)}`).join(', ')} · on more seeds: ${Object.entries(seeds.more||{}).map(([k,v])=>`${esc(k)} ${esc(v)}`).join(', ')} · ${seeds.reproduced?`its own seeds reproduced${atText}`:at.length?`<b class=warn>its own seeds did not reproduce${atText}</b>`:'its own seeds not yet read at a size both campaigns reached'}`:'its seeds: read once the seeds campaign is decided and its own kind is read';
    const lines=Object.entries(c.boundaries||{}).map(([p,b])=>`<li>toward ${esc(short(p))}: between ${esc(b.between[0])} and ${esc(b.between[1])} of the line, ${esc(b.kinds[0])} to ${esc(b.kinds[1])}${b.why?` (${esc(b.why)})`:''}</li>`).join('');
    const depth=c.depth||{};
    const early=c.early_call;
    const searching=!!c.search&&!Object.keys(c.radii||{}).length;
    const zoneCode=c.zone&&c.zone.code;
    const head=`<div class=toolbar><b>${lawLink(c.law,c.of,c.label,c.origin)}</b><span class=muted>${placeText(c)||(zoneCode?`the centre of zone <b>${esc(zoneCode)}</b> · `:'')}score ${scoreText(c)} · its kind: ${esc(c.kind??'not read here yet')}${c.kind_from&&c.kind!=null?` (in ${esc(c.kind_from)})`:''}${c.identified_from?`, read so from N=${esc(num(c.identified_from))}`:''} · ${esc(searching?(c.search_words||''):stageText(c.stage))}${c.why?` (${esc(c.why)})`:''}</span><button type=button class=gsd-control data-admin-write data-map-do=skip data-map-law="${esc(c.law)}">skip this law</button></div>`;
    if(searching)return `${head}
      ${c.zone&&c.zone.why?`<details class=map-zone-why><summary>why zone ${esc(zoneCode||'')}</summary><div class=muted>${esc(c.zone.why)}</div></details>`:''}
      ${zoneStrip(d)}
      ${needsLine(c,z)}${waitsLine(d)}${asideBlock(d)}
      ${termsLine(c)}${searchBlock(c.search,c.search_words)}`;
    return `${head}
      ${early?`<div class=muted title="each neighbour's kind at the size this law is identified from, against its kind at 16,384: how far a smaller read would have called it">the call at N=${esc(num(early.at_n))} agrees with 16,384 on ${esc(num(early.agreed))} of ${esc(num(early.of))} neighbours read</div>`:''}
      ${zoneStrip(d)}
      ${needsLine(c,z)}
      <table class=map-rings><thead><tr><th>ring</th><th>laws</th><th title="neighbours with a reading at 16,384">read</th><th>alike</th><th>other</th><th title="not read yet, or read while the law's own kind is not">waiting</th><th title="of those waiting: a seed of it running now">running</th><th title="of those waiting: its next seeds queued for a worker">queued</th><th title="of those waiting: a size done, its probes being read or the decider about to send it on">between sizes</th><th title="held by the decider or failed: these do not move by themselves">held</th><th title="no run made yet">not started</th><th title="those waiting that read a size with all their seeds: how many read the law's own kind at that size">alike so far</th><th></th></tr></thead><tbody>${rows||'<tr><td colspan=13 class=muted>no ring yet</td></tr>'}</tbody></table>
      ${z&&z.judged?`<div class="muted map-judged" title="how a neighbour is judged: one category, its kind, read at one size">${esc(z.judged)}</div>`:''}
      ${zoneLaws(z)}
      <div class=muted>${seedLine}</div>
      <div>${sens?`sensitive to <b>${esc(sens.on)}</b>: ${esc(sens.words)}`:'<span class=muted>sensitive to: not read yet (its seeds and the rings of 1e-3 or less)</span>'}</div>
      <div class=muted>its zone ${c.confirmed_at!=null&&(c.alike_to==null||+c.confirmed_at>+c.alike_to)?`stands at ring ${esc(radiusText(c.confirmed_at))}`:`reaches ${c.alike_to!=null?esc(c.alike_to):'no ring yet'}`} · its depth: deepest ${esc(size(depth.deepest))}, holds to ${esc(size(depth.holds_to))}${depth.invalidated_at!=null?`, <b class=warn>invalidated at ${esc(num(depth.invalidated_at))}</b>`:''}</div>
      ${lines?`<ul class=map-lines>${lines}</ul>`:''}${termsLine(c)}${searchBlock(c.search,c.search_words)}`}
  function howSearch(s){
    const j=esc(num(s.judge_n||4096)), c=esc(num(s.confirm_n||16384));
    return `<details class=map-search-how><summary>how the search works</summary><ol class=muted>
      <li><b>its centre</b>: one law, chosen on paper (the lattice control first, then the dex's laws whose degree terms leave their structure open).</li>
      <li><b>its reading</b>: the centre's kind and the curves that lock in from 256 to N=${j} (a constant, a power of N or a line in log N), read where its steps are read, on the same seeds and sizes.</li>
      <li><b>its laws</b>: verified laws within ${esc(s.radius??0.1)} of it must read alike, two thirds of them; with none, it passes.</li>
      <li><b>zero first</b>: each term switched off, and at zero temperature the move mix and locality: a term whose absence changes nothing is no part of the core and its line is never stepped.</li>
      <li><b>its lines</b>: every coupling of the law and beta, up and down (at rest beta is every coupling scaled together, the direction a temperature moves). A step of 10% first; alike, it doubles (20, 40, 80, 160%); another, the gap is halved three times. Each step is a law of its own, run to N=${j} and judged: its kind, and each curve locked in by both, the same within the rule's band or within twice what the seeds tell apart; a curve that parts counts only where it still parts at the largest size read.</li>
      <li><b>how the chain moves</b>: at rest the move mix and locality change how fast the chain moves, not where it goes; each is checked once, 50% each way. A change there says the law is not at rest at the sizes read.</li>
      <li><b>its edges again</b>: the two points either side of each edge run to N=${c}: the edge holds when the inside still reads alike and the outside another.</li>
      <li><b>its central law</b>: the middle of every number's alike range, pushed to N=65,536 (the plan's confirm size, one past the 16,384 its edges were read at) and no further by itself: the law page prices each deeper size and pushes it there on a press; the zone is named.</li>
      <li><b>side by side</b>: once every run of its edges at the larger size is bought, the search steps aside and the next zone begins beside it; the focus steps every five seconds while any zone is searched, and workers left free buy a line's next steps ahead.</li></ol></details>`}
  function searchBlock(s,words){
    if(!s)return '';
    const m=Object.values(s.members||{}), alike=m.filter(x=>x.verdict==='alike').length, near=m.filter(x=>x.near);
    const fmtAt=v=>v==null?'-':`${(100*Number(v)).toFixed(2).replace(/(\.\d*?)0+$/,'$1').replace(/\.$/,'')}%`;
    const stepTitle=x=>x.why?`${x.why}${x.spread!=null?`; its seeds ${Number(x.spread).toFixed(1)} times as spread as the centre's`:''}`:(x.ahead?'run ahead on a free slot, not read yet: one of the two points the line may need next':'not read yet');
    const stepClass=x=>x.verdict==='alike'?'good':x.verdict==='other'?'warn':'muted';
    const rows=Object.entries(s.lines||{}).map(([k,l])=>{const steps=Object.values(l.steps||{}).sort((a,b)=>a.at-b.at).map(x=>`<span class="${stepClass(x)}" title="${esc(stepTitle(x))}">${esc(fmtAt(x.at))}${x.ahead?'<sup>+</sup>':''}</span>`).join(' ');const e=(s.edges||{})[k];
      return `<tr${l.kinetic?' class=map-line-kinetic':''}><td>${esc(l.param)}${l.kinetic?' <span class=muted>(how the chain moves)</span>':''}</td><td>${l.sign>0?'up':'down'}</td><td>${steps||'<span class=muted>-</span>'}</td><td>${l.kinetic?(l.done?(l.hi!=null?`<b class=warn>${esc(l.why||'')}</b>`:`<span class=good>${esc(l.why||'')}</span>`):'<span class=muted>checking</span>'):l.hi!=null?`between ${esc(fmtAt(l.lo))} and ${esc(fmtAt(l.hi))}`:l.done?`<span class=muted>${esc(l.why||'none')}</span>`:'<span class=muted>stepping out</span>'}</td><td${e&&e.why?` title="${esc(e.why)}"`:''}>${e?(e.held==null?'<span class=muted>reading</span>':e.held?'<span class=good>held</span>':`<b class=warn>moved</b>`):''}${e&&e.follow&&!e.at_confirm?' <span class=muted>followed: reading</span>':''}${e&&e.at_confirm?` <span class=muted title="an edge that is not where it was at the larger size is followed along the steps its line ran, not dropped">${esc(e.at_confirm.why)}</span>`:''}${e&&e.told?` <small class=muted title="what the smaller size foretold of the two laws' starts, written before the run: right, late (the state changed and its numbers with it), or in word only">told ${esc(num(e.told.right))} of ${esc(num(e.told.starts))}${(e.told.late||[]).length?`, ${esc(num(e.told.late.length))} late`:''}</small>`:''}</td></tr>`}).join('');
    const b=s.benchmark, off=Object.entries(s.off||{}).map(([t,e])=>`${esc(t)}: ${esc(e.verdict||'waiting')}`).join(' · ');
    const centre=s.centre?`its centre: ${esc(s.centre.kind)} at N=${esc(num(s.judge_n))}, ${s.centre.read_in?`read where its steps are (C${esc(s.centre.read_in)})`:'read in its own campaign so far'}; curves locked in: ${esc((s.centre.curves||[]).join(', ')||'none')}`:'its centre: not read yet';
    const again=s.imported?` · <b>searched again</b> from study ${esc(s.imported.study||'?')}'s ${esc(s.imported.region||s.imported.label||'zone')}: its ${esc(num(s.imported.edges||0))} recorded edges read first`:'';
    return `<div class=map-search><b>the zone's search</b>${words?` <span>now: ${esc(words)}</span>`:''}
      <div class=muted>${centre} · its laws: ${esc(num(alike))} of ${esc(num(m.length))} alike, ${esc(num(near.filter(x=>x.verdict==='alike').length))} of the ${esc(num(near.length))} within ${esc(s.radius)}${off?` · each term off: ${off}`:''}${s.ahead?` · ${esc(num(s.ahead))} points run ahead on free slots`:''}${again}</div>
      <div class="muted map-search-key">steps: <span class=good>alike</span> · <span class=warn>another kind or curve</span> · <sup>+</sup> run ahead on a free worker · hover a step for why</div>
      <table class=map-search-lines><thead><tr><th>parameter</th><th>way</th><th title="each step from its value, read to N=${esc(num(s.judge_n))}; hover for why">steps</th><th>its edge</th><th title="the two points either side, read again at the larger size">at ${esc(num(s.confirm_n))}</th></tr></thead><tbody>${rows}</tbody></table>
      ${howSearch(s)}
      ${s.central?`<div>its central law: ${lawLink(s.central.law,s.central.of,s.central.label)}, ${s.central.pushed_to?`pushed to N=${esc(num(s.central.pushed_to))}`:'pushed to the N limit'}</div>`:''}
      ${b?`<div class=muted>the search cost ${esc(num(b.total.runs))} runs, ${esc(b.total.core_hours)} core-hours${b.total.hours!=null?` over ${esc(b.total.hours)} h`:''}; ${esc(b.ring_method.words)}; ${esc(num(b.calls.held))} of ${esc(num(b.calls.edges))} edges held at the larger size${b.forecast&&b.forecast.starts?`; the smaller size told ${esc(num(b.forecast.right))} of ${esc(num(b.forecast.starts))} starts of its edges' laws, ${esc(num(b.forecast.late))} late`:''}</div>`:''}</div>`}
  function placeText(c){const p=c&&c.place;if(!p||!p.words)return '';
    return `${p.zone!=null?`the centre of <b>candidate zone ${esc(p.zone)}</b>`:'a centre'}${p.class_name?` · class ${p.class!=null?`<b>${esc(p.class)}</b> `:''}<span title="what the laws of its class do, from the condition of each of their eight starts">${esc(p.class_name)}</span>`:''}${p.region?` · study ${esc(p.region_study||'?')}'s <b>${esc(p.region)}</b>, searched again`:''} · `}
  function waitsLine(d){const w=d&&d.focus&&d.focus.waits;if(!w||!w.words)return '';
    return `<div class=map-waits id=mapWaits title="what the fleet's zone work waits on now, read at the focus's last step${w.at?` (${esc(clockText(w.at))})`:''}: a search buys every run it can at once, and what is left is the wait for those runs and their probes"><b>waits on</b> ${esc(w.words)}</div>`}
  function asideBlock(d){const rows=(d&&d.focus&&d.focus.aside)||[];if(!rows.length)return '';
    return `<div class=map-aside id=mapAside><b>beside it</b> ${rows.map(a=>`<span class=map-aside-zone>${lawLink(a.law,a.of,a.label,a.origin)} <span class=muted>${placeText(a)}${esc(a.search_words||'')}</span></span>`).join(' ')}</div>`}
  function needsLine(c,z){
    const n=c.needs||[], at=(z&&z.needs_at)||{};
    if(!n.length)return '';
    const open=n.filter(x=>!x.done).length;
    return `<div class="map-needs${open?'':' good'}" title="what the zone worker waits for before it maps this law: every line must hold">${open?`to map it, ${esc(num(open))} of ${esc(num(n.length))} still to come:`:'every condition holds: it is being mapped'} ${n.map(x=>`<span class="${x.done?'good':'muted'}">${x.done?'\u2713':'\u2717'} ${esc(x.what)}: ${esc(x.said)}${x.done&&at[x.what]?` (since ${esc(clockText(at[x.what]))})`:''}</span>`).join(' \u00b7 ')}</div>`}
  function termsLine(e){
    const t=Object.entries(e.terms||{});
    if(!t.length)return '';
    const each=t.map(([name,row])=>`${esc(name)}: ${row.load_bearing==null?'waiting':row.load_bearing?`<b>load-bearing</b> (off, it reads ${esc(row.kind)})`:'not load-bearing'}`).join(' · ');
    return `<div class=muted>each term switched off: ${each}${e.core?` · <b>its core: ${esc(e.core.join(', ')||'none of its terms alone')}</b>`:''}</div>`}
  function lawBar(r,title){const done=r.planned?Math.min(1,(+r.done||0)/+r.planned):0,all=r.progress!=null?Math.min(1,+r.progress):done;return `<span class=map-law-bar title="${esc(title||`${num(r.done||0)} of its ${num(r.planned||0)} runs done (${num(r.seeds||0)} seeds at ${(r.sizes||[]).map(num).join(', ')}); the lighter part: the runs under way, by their typical time`)}"><span class=done style="width:${(100*done).toFixed(1)}%"></span><span class=now style="width:${(100*Math.max(0,all-done)).toFixed(1)}%"></span></span>`}
  function working(d){
    const z=d&&d.zone_now;
    if(!z)return '<div class=empty>the fleet’s work arrives with the focus</div>';
    if(z.error)return `<div class=warn>the live reading failed: ${esc(z.error)}</div>`;
    const rows=z.running||[], laws=z.laws||[];
    if(!rows.length)return '<div class=empty>nothing is running now</div>';
    const zc=(d.focus&&d.focus.dex_check&&d.focus.dex_check.zone)||{},brought=!!((zc.chosen||{}).imported)||zc.code==='P1';
    const sideOf=r=>r.role==='Dex laws'?'confirming':r.role==='class'?'classing':r.role==='zone'||r.role==='zone seeds'?(brought?'confirming':'scouting'):r.role==='blind'?'scouting':'other';
    const SIDE_WORDS={confirming:'confirming what the dex brought',classing:'classing: each law read again at N=16,384 on one seed',scouting:'scouting: new laws and new zones',other:'pushing and leftovers'};
    const SIDES=['confirming','classing','scouting','other'], byName=(a,b)=>String(a.label||a.law).localeCompare(String(b.label||b.law));
    const sides=SIDES.map(k=>[k,laws.filter(r=>sideOf(r)===k).sort(byName)]).filter(([,list])=>list.length);
    const sideLine=`<div class=dex-working-sides>${SIDES.filter(k=>k!=='classing'||laws.some(r=>sideOf(r)===k)).map(k=>{const list=laws.filter(r=>sideOf(r)===k),runs=list.reduce((a,r)=>a+(+r.running||0),0);return `<span class="dex-side dex-side-${k}${runs?'':' idle'}"><b>${esc(num(runs))}</b> ${esc(SIDE_WORDS[k])}</span>`}).join('')}</div>`;
    const byLaw=laws.length?sideLine+`<table class=map-working-laws><colgroup><col class=mw-who><col class=mw-law><col class=mw-what><col class=mw-runs><col class=mw-now><col class=mw-for><col class=mw-progress></colgroup><thead><tr><th>who</th><th>law</th><th>what it is</th><th title="the runs of this law done, of every seed at every size it is planned to read here">its runs</th><th>running now</th><th>running for</th><th>progress</th></tr></thead><tbody>${sides.map(([k,list])=>`<tr class="dex-side-row dex-side-${k}"><td colspan=7>${esc(SIDE_WORDS[k])}</td></tr>`+list.map(r=>`<tr class="map-role dex-side-${k} map-role-${esc(String(r.role).replace(/\s+/g,'-').toLowerCase())}"><td>${esc(r.role)}</td><td>${lawLink(r.law,r.home||r.campaign,r.label)}</td><td class=mw-cut title="${esc(r.part||'')}">${partHtml(r.part,r.terms)}</td><td>${esc(num(r.done||0))} of ${esc(num(r.planned||0))}${r.queued?` <span class=muted>(${esc(num(r.queued))} queued)</span>`:''}</td><td class=mw-cut title="${esc((r.now||[]).map(x=>`N=${num(x.n)}, seed${x.seeds.length===1?'':'s'} ${x.seeds.join(', ')}`).join('; '))}">${(r.now||[]).map(x=>`N=${esc(num(x.n))}, seed${x.seeds.length===1?'':'s'} ${esc(x.seeds.join(', '))}`).join('; ')}</td><td>${since(r.started_utc,r.seconds)}</td><td>${lawBar(r)} <span class=muted>${esc(Math.round(100*(+r.progress||0)))}%</span></td></tr>`).join('')).join('')}</tbody></table>`:'';
    const each=`<table class=map-working><thead><tr><th>who</th><th>law</th><th>what it is</th><th>N</th><th>seed</th><th>running for</th><th title="the median time of one seed at this size over the last ${esc(num((z.typical||{}).hours||6))} hours: the zone's own runs where it has them, else the fleet's">typical</th><th></th></tr></thead><tbody>${rows.map(r=>`<tr class="map-role map-role-${esc(String(r.role).replace(/\s+/g,'-').toLowerCase())}"><td>${esc(r.role)}</td><td>${lawLink(r.law,r.home||r.campaign,r.label)}</td><td>${partHtml(r.part,r.terms)}</td><td>${esc(num(r.n))}</td><td>${esc(r.seed)}</td><td>${since(r.started_utc,r.seconds)}</td><td>${r.typical!=null?esc(forText(r.typical)):'<span class=muted>not timed yet</span>'}</td><td>${runBar(r)}</td></tr>`).join('')}</tbody></table>`;
    return byLaw?`${byLaw}<details class=map-working-each><summary>each run under way (${esc(num(rows.length))})</summary>${each}</details>`:each}
  const VERDICT_CLASS={confirmed:'good',denied:'bad',unmatched:'muted',carried:'muted'};
  const VERDICT_WORD={carried:'trusted as recorded, not run here',confirmed:'run here, confirmed to the bit'};
  function termChip(term){const g=window.GSD_TERMS;if(!g||!term||!term.op)return '';const ps=Object.entries(term.params||{}).map(([k,v])=>`${k}=${v}`).join(', ');return g.chip(term,{compact:true})+(ps?`<span class="muted dex-term-param">${esc(ps)}</span>`:'')}
  function termOfName(name){const m=/^([a-z_]+)((?: [a-z]+=[^ ,]+)*)$/.exec(String(name||'').trim());if(!m)return null;const params={};m[2].trim().split(' ').filter(Boolean).forEach(kv=>{const [k,v]=kv.split('=');params[k]=isFinite(+v)?+v:v});return {op:m[1],params}}
  function partHtml(part,terms){let out=esc(part||'');
    if(Array.isArray(terms)&&terms.length)out=out.replace(/term (\d+)/g,(m,i)=>terms[+i-1]?`${m} ${termChip(terms[+i-1])}`:m);
    return out.replace(/^([a-z_]+(?: [a-z]+=[^ ,]+)*) off,/,(m,name)=>{const t=termOfName(name);return t?`${termChip(t)} off,`:m})}
  function termSetHtml(set){const terms=String(set||'').split(', ').map(termOfName).filter(Boolean);return terms.length?`<span class=dex-term-set>${terms.map(termChip).join('')}</span>`:esc(set)}
  function termSetsCell(c){const sets=c.term_sets||[],shown=sets.slice(0,2),more=sets.slice(2);return `<td class=dex-term-sets><b>${esc(num(c.families))}</b>${shown.map(s=>`<div>${termSetHtml(s)}</div>`).join('')}${more.length?`<details class=dex-class-folded id="dexTerms${esc(c.number)}"><summary>and ${esc(num(more.length))} more</summary>${more.map(s=>`<div>${termSetHtml(s)}</div>`).join('')}</details>`:''}</td>`}
  function hoursText(s){s=+s||0;if(s<=0)return '0';const h=s/3600;return h<0.1?`${Math.max(1,Math.round(s/60))} min`:h<10?`${h.toFixed(1)} h`:`${Math.round(h)} h`}
  function chips(counts,order){return order.filter(k=>+counts[k]).map(k=>`<span class="dex-chip ${VERDICT_CLASS[k]||''}">${esc(num(counts[k]))} ${esc(VERDICT_WORD[k]||k)}</span>`).join('')}
  function phaseLeft(ph){return (ph.by_n||[]).reduce((a,r)=>a+(+r.left_seconds||0),0)}
  function phaseShare(ph){return ph.of?Math.min(1,(+ph.done||0)/+ph.of):(ph.finished?1:0)}
  const PHASE_TITLE={read:'every law and zone of the dex taken into this folder, and how: as recorded (trusted, not run here), one reading a zone, or every law run again',verify:'the laws run here again and compared with the dex chain by chain: confirmed to the bit, denied, or unmatched; a law trusted as recorded is not run',class:'each law classed by the condition of its eight starts at N=4,096, then read again at N=16,384 on one seed: a class is the words that hold at both sizes; a class that keeps a lattice is parked',zone:'each candidate zone searched: the zones the dex recorded first, from their recorded edges, then the rest in the order of their classes',push:'the central law of each mapped zone pushed to its size: one law at a time, beside the zone search'};
  function pct(share){return Math.floor(100*Math.max(0,Math.min(1,+share||0)))}
  function phaseEnds(p){return p.state!=='under way'||p.left_seconds==null?'':clockText(new Date(Date.now()-offsetMs+1000*(+p.left_seconds)))}
  function phaseNote(p){
    if(p.key==='read')return p.state==='not begun'?'':`${p.mode?`${esc(p.mode)}: `:''}${esc(num(p.carried||0))} trusted as recorded, ${esc(num(p.run_here||0))} to run here${+p.cannot?`, <b class=warn>${esc(num(p.cannot))} cannot run here</b>`:''}`;
    if(p.key==='verify')return `${esc(num(p.confirmed||0))} confirmed to the bit${+p.denied?`, <b class=bad>${esc(num(p.denied))} denied</b>`:''}${+p.unmatched?`, ${esc(num(p.unmatched))} unmatched`:''} · ${esc(num(p.trusted||0))} trusted, not run here${+p.running?` · <b class=live>${esc(num(p.running))}</b> running`:''}${+p.by_record?` · ${esc(num(p.by_record))} seeds priced from the dex's own timings`:''}${+p.again?` · ${esc(num(p.again))} zones being read again`:''}`;
    if(p.key==='class')return (p.steps||[]).map((x,i)=>`N=${esc(num(x.n))}${x.seeds?` on ${esc(num(x.seeds))} seed${+x.seeds===1?'':'s'}`:''}: ${i&&!x.chosen&&!+x.of?(p.state==='not begun'?'its laws chosen once the verify ends':'its laws being chosen'):`${esc(num(x.done||0))} of ${esc(num(x.of||0))}${!i&&p.state==='not begun'&&+x.of?' already classed from the readings in':''}`}`).join(' · ');
    if(p.key==='zone')return `dealt with: ${esc(num(p.searched||0))} searched (${esc(num(p.mapped||0))} mapped), ${esc(num(p.passed_over||0))} passed over \u00b7 ${esc(num(p.zones_left||0))} left${p.zones_an_hour?` · ${esc(p.zones_an_hour)} an hour`:''}${(p.searching||[]).length?` · searching now: ${p.searching.map(z=>`zone ${esc(z.zone)} (${esc(num(z.place))}${['th','st','nd','rd'][(+z.place%100>10&&+z.place%100<14)?0:Math.min(+z.place%10,4)%4]||'th'} of ${esc(num(z.of))} in the order)`).join(', ')}`:''}`;
    if(p.key==='push')return `${esc(num(p.done||0))} of ${esc(num(p.of||0))} central laws pushed${(p.to||[]).length?` to N=${p.to.map(n=>esc(num(n))).join(', ')}`:''}${+p.on_the_list?` · ${esc(num(p.on_the_list))} on the push list`:''}${p.state!=='done'?' · more as zones are mapped':''}`;
    return ''}
  function phasesTable(t,current,host){
    const rows=t.map((p,i)=>`<tr class="dex-phase dex-phase-${esc(p.key)} ${p.state==='done'?'done':p.state==='under way'?'now':'ahead'}${current&&current.key===p.key?' current':''}" title="${esc(PHASE_TITLE[p.key]||'')}"><td class=dex-phase-name><b>${esc(i+1)} · ${esc(p.name)}</b>${p.what?`<div class=dex-phase-what>${esc(p.what)}</div>`:''}</td><td class=dex-phase-bar-cell><span class="dex-phase-bar${p.state==='under way'?' live':''}"><span style="width:${pct(p.share)}%"></span></span>${p.state==='not begun'?'<b class=muted>-</b>':`<b>${esc(pct(p.share))}%</b>`}</td><td>${p.state==='not begun'?'<span class=muted>not begun</span>':`${esc(num(p.done||0))} of ${esc(num(p.of||0))}${p.unit?` <span class=muted>${esc(p.unit)}</span>`:''}`}</td><td>${p.elapsed_seconds==null?'<span class=muted>not begun</span>':`${esc(longText(p.elapsed_seconds))}${p.state==='done'?'':' so far'}`}</td><td>${p.state==='done'?'<span class=good>done</span>':p.state==='not begun'?'':p.left_seconds==null?'<span class=muted>no pace yet</span>':`${p.rough?'~':''}about ${esc(longText(p.left_seconds))}`}</td><td>${esc(phaseEnds(p))}</td><td class="muted dex-phase-note">${phaseNote(p)}</td></tr>`).join('');
    return `<table class=dex-phases id=dexPhases><colgroup><col class=dex-col-name><col class=dex-col-bar><col class=dex-col-count><col class=dex-col-time><col class=dex-col-left><col class=dex-col-ends><col></colgroup><thead><tr><th>phase</th><th>its own share</th><th>done</th><th title="from its start to its end, or to now${host?`; timed on ${esc(host)}, a benchmark of the machine, never science`:''}">time</th><th title="what is left at its pace so far; the verifying runs priced from the dex's own timings over the runs on them now">left</th><th title="now plus what is left, in your time zone">ends about</th><th></th></tr></thead><tbody>${rows}</tbody></table>`}
  function shownPhases(timeline){return (timeline||[]).filter(p=>!(p.key==='read'&&p.state==='done'&&!(+p.elapsed_seconds>=1)))}
  function registerLine(r){
    if(!r||!r.mode)return '';
    const v=r.verified||{},bit=+v['to the bit']||0,within=+v["within the probes' tolerances"]||0,other=+v.otherwise||0,read=bit+within+other;
    const found=read?` · ${esc(num(read))} zone${read===1?'':'s'} read again here: <span class=good>${esc(num(bit))} to the bit</span>, ${esc(num(within))} within the probes’ tolerances${other?`, <b class=warn title="a reading that does not match is one more reading of the zone's range, never an error; nothing recorded is rewritten">${esc(num(other))} read otherwise</b>`:''}`:'';
    return `<div class="toolbar dex-register" id=dexRegister><span><b>how the dex was read in: ${esc(r.mode)}</b> <span class=muted title="${esc(r.words||'')}">${esc(r.why||'')}</span>${found}${+r.verifying?` · <b class=live>${esc(num(r.verifying))}</b> being read again now`:''}</span><button type=button class=gsd-control data-admin-write data-map-do=verify_again title="run one reading of every zone again here, to the size the dex is read to, and compare it with the dex: its chains to the bit, its dimension within the probes' tolerances; a zone with a law already run here is left alone">verify again: one reading a zone</button></div>`}
  function sizeRows(ph){
    const rows=(ph&&ph.by_n)||[], most=Math.max(1,...rows.map(r=>+r.left_seconds||0));
    if(!rows.length||phaseShare(ph)>=1||!+ph.run_here)return '';
    return `<table class=dex-sync-sizes><caption class=muted>the ${esc(num(ph.run_here))} law${+ph.run_here===1?'':'s'} run here to be compared with the dex, by size; the ${esc(num(ph.carried||0))} trusted as recorded are not run</caption><thead><tr><th>N</th><th title="seeds done of the seeds the laws run here need at this size">seeds</th><th>running</th><th>queued</th><th title="the seeds left at this size times the median time of one seed here; a size not yet timed is priced from the size below, marked ~">time left</th><th></th></tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(num(r.n))}</td><td>${esc(num(r.done))} of ${esc(num(r.seeds))}</td><td>${r.running?`<b class=live>${esc(num(r.running))}</b>`:'<span class=muted>0</span>'}</td><td>${esc(num(r.queued||0))}</td><td>${r.rough?'~':''}${esc(hoursText(r.left_seconds))}</td><td><span class=dex-size-bar><span style="width:${(100*(+r.left_seconds||0)/most).toFixed(1)}%"></span></span></td></tr>`).join('')}</tbody></table>`}
  function checkChips(check){
    const c=check.counts||{},cannot=+check.cannot||0,shown=Object.assign({},c,{unmatched:Math.max(0,(+c.unmatched||0)-cannot)});
    const named=(check.cannot_laws||[]).map(x=>`${x.code||String(x.law||'').slice(0,12)}: ${x.why||''}`).join('; ');
    return `${chips(shown,['confirmed','denied','unmatched','carried'])}${cannot?`<span class="dex-chip warn" title="${esc(named)}">${esc(num(cannot))} cannot run here</span>`:''}`}
  function syncCards(check,grouped,recorded,left,card,ledger){
    const parked=ledger&&ledger.by?+ledger.by.parked||0:(grouped&&grouped.parked?+grouped.parked.laws||0:0);
    const offered=ledger&&ledger.zones?+ledger.zones.offered||0:(grouped?+grouped.offered||0:0);
    return `<div class="dex-sync-cards two">${check?card(check,`<div>${checkChips(check)}</div><div class=muted>${esc(hoursText(check.spent_seconds))} of workers' time spent${left>0?`, ${esc(hoursText(left))} left`:''} · ${esc(num(check.run_here||0))} of ${esc(num(check.of))} laws run here, ${esc(num(check.carried||0))} trusted as recorded</div>`):''}${grouped?card(grouped,`<div><span class="dex-chip good">${esc(num(grouped.zones||0))} candidate zones</span><span class=dex-chip>${esc(num(grouped.classes||0))} classes</span><span class="dex-chip muted">${esc(num(grouped.alone||0))} laws alone</span>${grouped.parked&&grouped.parked.laws?`<span class="dex-chip warn" title="a class that keeps a lattice, or of which no start reads: no zone drawn, no search, no central law, no push; counted as the zoning counts them, a central law or one that cannot run here under its own word">${esc(num(parked))} laws parked in ${esc(num(grouped.parked.classes||0))} classes</span><span class="dex-chip good">${esc(num(offered))} zones offered to the search</span>`:''}${grouped.unread?`<span class="dex-chip warn" title="stopped by a rule below N=4,096: no reading there to group it by">${esc(num(grouped.unread))} stopped below 4,096</span>`:''}${grouped.awaiting_probes?`<span class="dex-chip muted" title="a law is read only once the probes of every seed have ended: a reading taken from the seeds read so far is not its reading">${esc(num(grouped.awaiting_probes))} wait for their probes</span>`:''}${grouped.as_recorded?`<span class="dex-chip muted" title="taken as the dex recorded them: not run here">${esc(num(grouped.as_recorded))} as the dex recorded them</span>`:''}${grouped.differs?`<span class="dex-chip bad" title="every number of every start compared; beyond the probes' tolerance is what the instrument can tell apart">${esc(num(grouped.differs))} read otherwise than the dex recorded${grouped.differs_beyond!=null?`, ${esc(num(grouped.differs_beyond))} beyond the probes’ tolerance`:''}</span>`:''}</div><div class=muted>no run needed: read from ${recorded&&!grouped.compared?'what the dex recorded':'what the check measured'}${grouped.compared?`; ${esc(num(grouped.compared))} compared with the readings the dex recorded`:''}</div>`):''}</div>`}
  function syncPanel(d){
    const y=d&&d.sync;
    if(!y)return '<div class=empty>no dex read in: nothing to sync; put a dex in the import folder below</div>';
    if(y.error)return `<div class="empty warn">the sync could not be read: ${esc(y.error)}</div>`;
    const ph=y.phases||[],[check,grouped]=ph,mode=y.register&&y.register.mode,recorded=mode==='as recorded'||mode==='one reading a zone';
    const left=phaseLeft(check||{}), ledger=d.focus&&d.focus.zoning;
    const card=(p,body)=>`<div class="dex-sync-card dex-card-${esc(p.key)}${phaseShare(p)>=1?' full':''}"><div class=dex-sync-card-head><b>${esc(p.title)}</b></div><div class=dex-sync-count><b>${esc(num(p.done||0))}</b> of ${esc(num(p.of||0))}</div>${body}</div>`;
    const tl=shownPhases(y.timeline), current=tl.find(p=>p.state!=='done')||null;
    const head=tl.length?phasesTable(tl,current,y.host):'<div class=dex-sync-head><span class=dex-sync-words>the dex is being read in: its phases arrive with the next pass</span></div>';
    return head+syncCards(check,grouped,recorded,left,card,ledger)+registerLine(y.register)+sizeRows(check)}
  const STATE_LETTER={empty:'e',cap:'c',unmoved:'u',moved:'',unread:'?'};
  const TREND_MARK={steady:'',rising:'↑',falling:'↓',turning:'~',appears:'+',lost:'×',none:''};
  const PROBE_NAMES=['d_s','d_V','d_B','d_w'];
  const START_COLOR={empty:'#CBD2D9',given:'#DC5D5F',square:'#F2D935',triangular:'#51C947',cubic:'#3979B2',bcc:'#7746E0',fcc:'#D36BF1',tesseract:'#41B2B2'};
  const START_NAME={given:'random'};
  function barcode(bar,ladder){
    const rows=bar||[],sizes=(ladder&&ladder.length?ladder:(rows[0]?rows[0][2].map(()=>null):[]));
    if(!rows.length||!rows[0][2].length)return '<span class=muted>-</span>';
    const blocks=sizes.map((n,i)=>`<span class=dex-bar-block title="N=${n==null?'?':esc(num(n))}">${rows.map(([name,state,lit])=>{const k=+lit[i]||0,last=i===sizes.length-1;return k?`<i style="background:${START_COLOR[name]||'#8b949e'};opacity:${(0.45+0.1375*k).toFixed(2)}" title="${esc(START_NAME[name]||name)} at N=${n==null?'?':esc(num(n))}: ${k} of 4 probes read"></i>`:`<i class=dex-spec-none>${last?esc(STATE_LETTER[state]||''):''}</i>`}).join('')}</span>`).join('');
    const reads=rows.filter(r=>r[3]!=null).map(([name,_state,_lit,d,step,apart])=>`<b style="color:${START_COLOR[name]||'#8b949e'}" title="${esc(START_NAME[name]||name)}: the middle of d_s, d_V and d_B at the largest size${apart?`; they read ${esc(apart[0])} to ${esc(apart[1])}, more than a quarter apart`:''}">${apart?`${esc((+apart[0]).toFixed(1))}\u2260${esc((+apart[1]).toFixed(1))}`:esc((+d).toFixed(1))}</b>${step&&!apart?` <small class=muted>${String(step).includes('-')?esc(String(step).replace('-','\u2013')):'\u2248'+esc(step)}</small>`:''}`).join(' \u00b7 ');
    return `<span class=dex-bar>${blocks}</span><div class=dex-bar-reads>${reads||'<small class=muted>no start reads</small>'}</div>`}
  function barLegend(ladder){return `<div class="muted dex-spec-legend">the same light by size: ${(ladder||[]).length} blocks, N=${(ladder||[]).map(num).join(', ')}, eight switches each, a start in its own colour ${Object.keys(START_COLOR).map(n=>`<i class=dex-spec-key style="background:${START_COLOR[n]}"></i>${esc(START_NAME[n]||n)}`).join(' ')}; on where a probe reads there, brighter with more of the four; then each lit start\u2019s one number at the largest size, the middle of d_s, d_V and d_B (d_w is the walk\u2019s own exponent, 2 on any ordinary space), with its quarter step (\u22483, or 3\u20134 between) or min\u2260max where the three are more than a quarter apart</div>`}
  function dimHue(v){const x=Math.max(0.5,Math.min(4.5,+v));return (215-52*(x-1)).toFixed(0)}
  function spectrum(strip){
    return `<span class=dex-spectrum>${(strip||[]).map(([name,state,...cells])=>`<span class="dex-spec-start dex-state-${esc(state)}" title="${esc(name)} start: ${esc(state)}${cells.map(([trend,at],i)=>trend==='none'?'':`, ${PROBE_NAMES[i]} ${esc(trend)}${at==null?'':` at ${esc(at)}`}`).join('')}${cells.every(c=>c[0]==='none')?', no probe reads':''}">${cells.map(([trend,at])=>at==null?`<i class=dex-spec-none>${esc(trend==='lost'?TREND_MARK.lost:(STATE_LETTER[state]||''))}</i>`:`<i class="dex-trend-${esc(trend)}" style="background:hsl(${dimHue(at)},75%,52%)">${esc(TREND_MARK[trend]||'')}</i>`).join('')}</span>`).join('')}</span>`}
  function spectrumLegend(sizes){const over=(sizes||[]).length?` over N=${sizes.map(num).join(', ')}`:'';return `<div class="muted dex-spec-legend">a law's light: eight starts (empty, random, square, triangular, cubic, bcc, fcc, tesseract), four cells each (d_s, d_V, d_B, d_w): each probe's trend${esc(over)}; a cell is coloured by the dimension read at the largest size ${[1,2,3,4].map(v=>`<i class=dex-spec-key style="background:hsl(${dimHue(v)},75%,52%)"></i>${v}`).join(' ')}, plain where it held <b>steady</b> over all three, <b>↑</b> rising, <b>↓</b> falling, <b>~</b> turning, <b>+</b> read there on fewer than three sizes, no trend yet; dark where it read nothing there: <b>×</b> read below and lost, <b>e</b> the chain ended empty, <b>c</b> at the cap, <b>u</b> a lattice it never moved, blank a graph the probe refused; a start outlined is a lattice the law never moved, its light the lattice's own</div>`}
  const STATUS_WORD={searched:'searched',searching:'being searched',waiting:'waiting',parked:'parked'};
  const COND_LETTER={full:'F',empty:'e',kept:'K','a line':'L',another:'A',dark:'\u00b7'};
  const COND_LIT={kept:1,'a line':1,another:1};
  function conditionStrip(starts){
    if(!(starts||[]).length)return '';
    return `<span class=dex-conds>${starts.map(([name,state,did,reads,dAt,flags])=>`<i class="dex-cond dex-cond-${esc(String(state).replace(/\s+/g,'-'))}"${COND_LIT[state]?` style="background:${START_COLOR[name]||'#8b949e'}"`:''} title="${esc(START_NAME[name]||name)} start: ${esc(state)} (${esc(did)}, reads ${esc(reads)}${dAt==null?'':` at ${esc(dAt)}`})${(flags||[]).length?`; ${esc(flags.join(', '))}`:''}">${esc(COND_LETTER[state]||'?')}</i>`).join('')}</span>`}
  function conditionLegend(){return `<div class="muted dex-spec-legend">a start's condition at the largest size, what a search step is judged by: <b>K</b> a lattice kept (untouched, or still read as itself), <b>A</b> reads another dimension, <b>L</b> reads a line, <b>\u00b7</b> dark, <b>e</b> empty, <b>F</b> at the cap; a class is what a law keeps, changes or turns into a line; a class that keeps a lattice is parked: no zone drawn, no search, no central law, no push</div>`}
  function shownFirst(z){return (z.show&&z.show.order&&z.show.order.length===z.laws.length)?z.show.order:z.laws}
  function classTable(g){
    const fnd=g.found||{},list=fnd.classes||[];
    if(!list.length)return classRows(g);
    const byNumber=new Map((g.zones||[]).map(z=>[+z.number,z]));
    const row=k=>{const mine=(k.zones||[]).map(n=>byNumber.get(+n)).filter(Boolean),words=[...new Set(mine.map(z=>z.name).filter(Boolean))];
      const parked=mine.length>0&&mine.every(z=>z.parked),open=mine.filter(z=>!z.parked),done=open.filter(z=>z.status==='searched').length;
      const codes=Object.assign({},...mine.map(z=>z.codes||{})),laws=mine.flatMap(z=>z.laws||[]);
      return `<tr class="dex-class${parked?' dex-class-parked':''}" data-key="${esc(k.name)}"><td><b>${esc(k.name)}</b></td><td>${esc(k.said||'')}${words.length?`<div class=muted title="the class by the words of the scheme in force: what parks it">${esc(words.join('; '))}</div>`:''}</td><td>${mine[0]&&mine[0].starts?conditionStrip(mine[0].starts):''}</td><td>${esc(num(k.laws||0))}</td><td>${esc(num(k.term_sets||0))}</td><td>${parked?`<span class="dex-chip warn" title="${esc(mine[0].parked||'')}">parked</span>`:`<span class="dex-chip ${done>=open.length&&open.length?'good':'muted'}">${esc(num(done))} of ${esc(num(open.length))} zone${open.length===1?'':'s'} searched</span>`}</td><td class=dex-zone-members><details class=dex-class-folded id="dexClass-${esc(k.name)}"${classOpen[k.name]?' open':''}><summary>${esc(num(mine.length))} zone${mine.length===1?'':'s'}: ${esc(mine.map(z=>z.number).join(', '))}</summary>${laws.map(l=>lawLink(l,g.campaign,codes[l])).join(' ')}</details></td></tr>`};
    const loose=((fnd.unsettled||{}).zones||[]).length;
    return `<table class="dex-groups dex-classes" id=dexClasses><thead><tr><th>class</th><th title="the outcomes its zones' starts reach, whichever start; under it the scheme's words for its zones">what its starts reach</th><th title="one law's eight starts, each start's condition at the largest size">its starts</th><th>laws</th><th title="the term sets its laws come from">term sets</th><th>here</th><th>its zones and laws</th></tr></thead><tbody>${list.map(row).join('')}</tbody></table>${loose?`<div class=muted>${esc(num(loose))} zone${loose===1?'':'s'} whose starts have not settled: in no class yet</div>`:''}`}
  function classRows(g){
    const classes=(g.classes||[]).filter(c=>c.name);
    if(!classes.length)return '';
    const zonesOf=c=>(g.zones||[]).filter(z=>z.class===c.number);
    const row=c=>{const mine=zonesOf(c),codes=Object.assign({},...mine.map(z=>z.codes||{})),show=c.show||(c.of?{law:c.of,code:c.code,why:''}:null),laws=(show&&show.order?show.order:mine.flatMap(z=>z.laws)).map(l=>[l,codes[l]]),done=mine.filter(z=>z.status==='searched').length,open=(c.offered||[]).length;
      return `<tr class="dex-class${c.parked?' dex-class-parked':''}"><td>${esc(c.number)}</td><td><b>${esc(c.name)}</b><div class=muted>${esc(c.role_words||'')}</div></td><td>${conditionStrip(c.starts)}</td><td>${esc(num(c.laws))}</td>${termSetsCell(c)}<td>${c.parked?`<span class="dex-chip warn" title="${esc(c.parked)}">parked</span>`:`<span class="dex-chip ${done>=open&&open?'good':'muted'}">${esc(num(done))} of ${esc(num(open))} zone${open===1?'':'s'} searched</span>`}${c.moves?` <span class=muted title="laws of this class that move a lattice they keep: thinned or rewired, still read as itself">${esc(num(c.moves))} move it</span>`:''}</td><td class=dex-zone-members>${show?`<b>${lawLink(show.law,g.campaign,show.code)}</b> <span class=muted title="the law this row opens on: the centre a search stood on, then the law read to the largest size, then the best score">to show${show.why?`: ${esc(show.why)}`:''}</span> \u00b7 `:''}<details class=dex-class-folded id="dexClass${esc(c.number)}"${classOpen[c.number]?' open':''}><summary>its ${esc(num(laws.length))} law${laws.length===1?'':'s'}</summary>${laws.map(([l,code])=>lawLink(l,g.campaign,code)).join(' ')}</details></td></tr>`};
    return `<table class="dex-groups dex-classes"><thead><tr><th>class</th><th>what its laws do</th><th title="one law's eight starts, each start's condition at the largest size">its starts</th><th>laws</th><th title="the term sets its laws come from">term sets</th><th>here</th><th>its laws</th></tr></thead><tbody>${classes.map(row).join('')}</tbody></table>`}
  function groupsPanel(d){
    const g=d&&d.groups;
    if(!g)return '<div class=empty>the dex’s laws are grouped as they are run again: nothing grouped yet</div>';
    if(g.error)return `<div class="empty warn">the grouping could not be read: ${esc(g.error)}</div>`;
    const all=g.zones||[],resting=all.filter(z=>z.status==='parked'),zones=all.filter(z=>z.status!=='parked'),n=zones.length,searched=+g.searched||0,many=zones.filter(z=>z.laws.length>1);
    const parkedLaws=resting.reduce((a,z)=>a+z.laws.length,0),parkedClasses=(g.classes||[]).filter(c=>c.parked).length;
    const zoningNow=d.focus&&d.focus.zoning, ledger=(zoningNow&&zoningNow.zones)||null, over=ledger?+ledger.passed_over||0:0, toSearch=n-over;
    const offeredN=ledger?+ledger.offered||0:n, searchedN=ledger?+ledger.searched||0:searched, leftN=ledger?+ledger.left||0:Math.max(0,toSearch-searched), parkedN=zoningNow&&zoningNow.by?+zoningNow.by.parked||0:parkedLaws;
    const nowZones=(zoningNow&&zoningNow.now)||[];
    const head=`<div class=dex-groups-head><b>${esc(num(searchedN+over))} of ${esc(num(offeredN))}</b> zones dealt with: ${esc(num(searchedN))} searched${ledger&&ledger.mapped!=null?` (${esc(num(ledger.mapped))} mapped)`:''}, ${esc(num(over))} passed over, ${esc(num(leftN))} left${nowZones.length?` \u00b7 searching now: ${nowZones.map(z=>`zone ${esc(z.zone)} (${esc(num(z.place))} of ${esc(num(z.of))})`).join(', ')}`:(g.searching?` \u00b7 searching zone ${esc(g.searching)} now`:'')} \u00b7 ${esc(num(g.laws||0))} laws in ${esc(num(g.families||0))} term sets, ${esc(num(many.length))} zones of more than one law holding ${esc(num(many.reduce((a,z)=>a+z.laws.length,0)))}, ${esc(num(g.alone||0))} laws alone, ${esc(num((g.classes||[]).length))} classes over all term sets${resting.length?` \u00b7 <b>${esc(num(parkedN))}</b> laws parked in ${esc(num(parkedClasses))} classes: no zone, no search, no push`:''}</div>`;
    const zoning=zoningNow, paper=d.focus&&d.focus.paper;
    const LAW_WORD={parked:'parked',mapped:'in mapped zones',alone:'alone','on paper':'on paper','passed over':'passed over','cannot run here':'cannot run here',left:'in zones left','not read':'not read yet',central:'central laws the dex recorded'};
    const lawsLine=zoning&&zoning.by?Object.keys(LAW_WORD).filter(k=>+zoning.by[k]).map(k=>`${esc(num(zoning.by[k]))} ${esc(LAW_WORD[k])}`).join(', '):'';
    const zoningLine=zoning?`<div class="dex-zoning${zoning.done?' good':''}" id=dexZoning title="done is when every law of the dex is parked, in a zone searched and mapped, alone (its zone searched, no zone stood), or written on paper; ${esc(Object.entries(zoning.words||{}).map(([k,v])=>`${k}: ${v}`).join('; '))}"><b>${zoning.done?'the zoning is done':'the zoning'}</b> · laws, ${esc(num(zoning.laws||0))} in all: ${lawsLine}${zoning.zones?` · zones, ${esc(num((+zoning.zones.searched||0)+(+zoning.zones.passed_over||0)))} of ${esc(num(zoning.zones.offered||0))} dealt with: ${esc(num(zoning.zones.searched))} searched (${esc(num(zoning.zones.mapped))} mapped), ${esc(num(zoning.zones.passed_over||0))} passed over, ${esc(num(zoning.zones.left||0))} left${zoning.zones_an_hour?`, ${esc(zoning.zones_an_hour)} an hour`:''}${zoning.hours_left!=null&&!zoning.done?`, about ${esc(longText(3600*(+zoning.hours_left)))} left`:''}`:''}</div>`:'';
    const paperLine=paper&&paper.said?`<div class="muted dex-paper" id=dexPaper title="at zero temperature a lattice start is untouched exactly where every single move raises the energy; read from the law alone, with no run, and kept beside what the run did">${esc(paper.said)}${paper.differ?` \u00b7 <b class=warn>${esc(num(paper.differ))} differ</b>: ${esc((paper.paper_only||[]).concat(paper.run_only||[]).slice(0,6).map(x=>x.join(' ')).join(', '))}`:''}${paper.owed?` \u00b7 ${esc(num(paper.owed))} laws still to read on paper`:''}</div>`:'';
    const scheme=g.scheme?`<details class=dex-scheme id=dexScheme${schemeOpen?' open':''}><summary>read by scheme <b>${esc(g.scheme.name)}</b>${g.steadied?` \u00b7 ${esc(num(g.steadied))} laws on a threshold classed as recorded`:''}</summary><div class=muted>${esc(g.scheme.said||'')}</div><ul>${Object.entries(g.scheme.parts||{}).map(([kind,part])=>`<li><b>${esc(kind)}</b> ${esc(part.name)}: ${esc(part.said)}</li>`).join('')}</ul></details>`:'';
    const differs=(g.differs||[]).length?`<details class=map-dex-laws open><summary class=warn>${esc(num(g.differs.length))} laws read otherwise here than the dex recorded</summary><table class=map-dex-check><thead><tr><th>law</th><th>where the readings differ</th></tr></thead><tbody>${g.differs.map(x=>`<tr><td>${lawLink(x.law,g.campaign,x.code)}</td><td>${x.where.map(w=>`${esc(w.start)} ${esc(w.what)}: recorded ${esc(w.recorded==null?'nothing':w.recorded)}, read ${esc(w.read==null?'nothing':w.read)}`).join('; ')}</td></tr>`).join('')}</tbody></table></details>`:'';
    const row=z=>`<tr class="dex-zone-${esc(z.status)}"><td>${esc(z.number)}</td><td class=dex-light-cell>${spectrum(z.strip)}<div class=dex-bar-line>${barcode(z.bar,g.ladder)}</div>${z.starts?`<div class=dex-bar-line>${conditionStrip(z.starts)}</div>`:''}</td><td>${esc(num(z.laws.length))}</td><td title="alike laws over all term sets share a class">${esc(z.class)}${z.name?` <small class=muted>${esc(z.name)}</small>`:''}</td><td class=muted>${esc((z.terms||[]).join(', '))}, ${esc(z.dynamics||'')}</td><td>${z.best?esc(z.best):'<span class=muted>-</span>'}${z.made?` <small class=muted title="the second score, what a law makes or changes: the most among this zone's laws, of 26">\u00b7 makes ${esc(z.made)}</small>`:''}</td><td><span class="dex-chip ${z.status==='searched'?'good':z.status==='searching'?'live':'muted'}">${esc(STATUS_WORD[z.status]||z.status)}${z.region?` as ${esc(z.region)}`:''}</span></td><td class=dex-zone-members>${z.status==='searched'?`${z.central&&z.central.law?`<b>${lawLink(z.central.law,z.central.of,z.central.label)}</b> <span class=muted>its central law</span> \u00b7 `:''}<details class=dex-zone-folded id="dexFolded${esc(z.number)}"${foldedOpen[z.number]?' open':''}><summary>${esc(num(z.laws.length))} law${z.laws.length===1?'':'s'} folded into ${esc(z.region||'the zone')}${z.alike!=null?`, ${esc(num(z.alike))} read alike to its centre`:''}</summary>${z.laws.map(l=>lawLink(l,g.campaign,(z.codes||{})[l])).join(' ')}</details>`:`${shownFirst(z).slice(0,6).map((l,i)=>i===0&&z.show&&z.laws.length>1?`<b title="${esc(z.show.why||'')}">${lawLink(l,g.campaign,(z.codes||{})[l])}</b>`:lawLink(l,g.campaign,(z.codes||{})[l])).join(' ')}${z.laws.length>6?` <span class=muted>and ${esc(num(z.laws.length-6))} more</span>`:''}`}</td></tr>`;
    const table=rows=>`<table class=dex-groups><thead><tr><th>zone</th><th title="each start's four probes: their trend over the three highest sizes and the level at the largest">its light, by probe and by size</th><th>laws</th><th>class</th><th>its terms</th><th title="the best score the dex gives one of its laws">best</th><th>here</th><th>its laws</th></tr></thead><tbody>${rows.map(row).join('')}</tbody></table>`;
    const alone=zones.filter(z=>z.laws.length===1);
    const classes=classTable(g);
    const second=g.second, scouts=d.focus&&d.focus.scouts, hits=(d.focus&&d.focus.hits)||[], uni=d.focus&&d.focus.universality;
    const unsettled=Object.keys(g.unsettled||{}).length;
    const secondLine=second&&second.said?`<div class="muted dex-second" id=dexSecond title="a class is only the words that hold at both sizes: a start whose word at the second size is not its word at N=4,096 is unsettled and names nothing; a law not read in time keeps its words of the size below">${esc(second.said)}${unsettled?` \u00b7 ${esc(num(unsettled))} laws with a start unsettled`:''}${second.starts_read?` \u00b7 ${esc(num(second.starts_unsettled||0))} of ${esc(num(second.starts_read))} starts change their word`:''}</div>`:'';
    const hitsLine=hits.length?`<div class="dex-hits" id=dexHits title="a law whose empty or random start reads above a line at the largest size it was run to: listed, and pushed one size deeper"><b>${esc(num(hits.length))} lucky hit${hits.length===1?'':'s'}</b>: ${hits.slice(0,8).map(h=>`${esc(h.label||'')} (${esc((h.starts||[]).map(s=>`${s.start==='given'?'random':s.start} ${s.d===null||s.d===undefined?'above a line':(+s.d).toFixed(2)}`).join(', '))} at N=${esc(num(h.n))}${h.pushed_to?`, pushed to ${esc(num(h.pushed_to))}`:''})`).join('; ')}${hits.length>8?` and ${esc(num(hits.length-8))} more`:''}</div>`:'';
    const scoutsLine=scouts&&scouts.said?`<div class="muted dex-scouts" id=dexScouts title="a blind law that makes or changes something at N=4,096 is read at N=16,384 on one seed and, if its words hold, pushed to 65,536">${esc(scouts.said)}</div>`:'';
    const uniTable=uni&&(uni.classes||[]).length?`<details class=dex-universality id=dexUniversality${universalityOpen?' open':''}><summary>${esc(uni.said||'')}</summary><table class="dex-groups"><thead><tr><th>class</th><th title="each start that reads a dimension: its state and (d_s, d_V, d_w)">what reads a dimension</th><th>central laws</th><th>term sets</th></tr></thead><tbody>${uni.classes.map(c=>`<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.said||'')}</td><td>${(c.laws||[]).map(esc).join(', ')}</td><td>${esc(num((c.term_sets||[]).length))}</td></tr>`).join('')}</tbody></table></details>`:'';
    const fnd=g.found,foundTable=fnd&&(fnd.outcomes||[]).length?`<details class=dex-universality id=dexFound${foundOpen?' open':''}><summary title="${esc(Object.values(fnd.rule||{}).join('; '))}">the outcomes the classes are made of, found and not named beforehand: ${esc(fnd.said||'')}</summary><table class="dex-groups"><thead><tr><th>outcome</th><th title="what a start ends as, and (d_s, d_V, d_w) where it reads a dimension">what a start ends as</th><th>readings</th><th>laws</th><th title="how many readings of each start reach it">by start</th></tr></thead><tbody>${fnd.outcomes.slice().sort((a,b)=>b.readings-a.readings).map(o=>`<tr><td><b>${esc(o.name)}</b></td><td>${esc(o.said||'')}</td><td>${esc(num(o.readings))}</td><td>${esc(num(o.laws))}</td><td class=muted>${Object.entries(o.starts||{}).map(([k,v])=>`${esc(START_NAME[k]||k)} ${esc(num(v))}`).join(', ')}</td></tr>`).join('')}</tbody></table><table class="dex-groups"><thead><tr><th>class</th><th title="the outcomes its zones' settled starts reach, whichever start reaches them">what its zones reach</th><th>zones</th><th>laws</th><th>term sets</th></tr></thead><tbody>${(fnd.classes||[]).map(c=>`<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.said||'')}</td><td>${esc(num((c.zones||[]).length))}</td><td>${esc(num(c.laws))}</td><td>${esc(num(c.term_sets))}</td></tr>`).join('')}</tbody></table></details>`:'';
    return head+zoningLine+secondLine+hitsLine+scoutsLine+paperLine+uniTable+foundTable+scheme+(classes?conditionLegend()+classes:'')+spectrumLegend(g.sizes)+barLegend(g.ladder)+differs+(many.length?table(many):'<div class=empty>no two laws of one term set read alike yet</div>')+(alone.length?`<details class=dex-groups-alone id=dexGroupsAlone${aloneOpen?' open':''}><summary>the ${esc(num(alone.length))} laws alone: each a light with no neighbour read alike</summary>${table(alone)}</details>`:'')}
  function rangeText(lo,hi){return lo===hi?esc(Number(lo).toPrecision(4)):`${esc(Number(lo).toPrecision(4))} to ${esc(Number(hi).toPrecision(4))}`}
  function zoneLines(r){return (r.zones||[]).map(z=>{const e=Object.values(z.edges||{}),held=e.filter(x=>x.held).length;
    return `<div class="muted map-zone-edges">its search from ${esc(z.label||'')}: ${esc(num(held))} of ${esc(num(e.length))} edges held at ${esc(num(z.held_to||16384))}${z.imported?` · searched again from study ${esc(z.imported.study||'?')}'s ${esc(z.imported.region||z.imported.label||'zone')}`:''}${z.kinetic?` · how the chain moves: ${z.at_rest?'<span class=good>no change, at rest</span>':'<b class=warn>it changes what it reaches</b>'}`:''}${z.central?` · its central law ${lawLink(z.central.law,z.central.of,z.central.label)}`:''}</div>`}).join('')}
  function regions(d){
    const list=(d&&d.focus&&d.focus.regions)||[];
    if(!list.length)return '<div class=empty>no zone mapped yet: a zone is named once its law is mapped</div>';
    const touch=((d.focus.touching)||[]).map(t=>`<li>${esc(t.regions[0])} (${esc(t.kinds[0])}) and ${esc(t.regions[1])} (${esc(t.kinds[1])}) overlap in every coupling: a boundary lies between them</li>`).join('');
    return list.map(r=>`<div class=map-region><div><b>${esc(r.name)}</b> <span class=muted>${esc(r.kind)} · ${esc(r.members)} laws read its kind · from ${esc((r.labels||[]).join(', '))}${r.alike_to!=null?` · every ring to ${esc(r.alike_to)} alike`:''} · ${esc((r.boundaries||[]).length)} boundaries${Object.keys(r.cores||{}).length?` · core terms: ${Object.entries(r.cores).map(([l,c])=>`${esc(c.join(', ')||'none alone')} (${esc(l)})`).join('; ')}`:''}${r.seeded_from?` · seeded from ${esc(r.seeded_from.bundle)}`:''}</span></div>${zoneLines(r)}
      <table class=map-ranges><tbody>${Object.entries(r.ranges||{}).map(([axis,[lo,hi]])=>`<tr><td>${esc(axis)}</td><td>${rangeText(lo,hi)}</td></tr>`).join('')}</tbody></table></div>`).join('')+(touch?`<ul class=map-touching>${touch}</ul>`:'')}
  function depthTable(d){
    const all=Object.entries((d&&d.focus&&d.focus.contenders)||{});
    if(!all.length)return '<div class=empty>no law is being taken deeper yet</div>';
    const now=(d.focus.depth_now||{}).law,ended=d.focus.depth_done||{};
    const where=law=>law===now?'<b>now</b>':ended[law]?`<span class=muted>ended${ended[law].rule?` (${esc(ended[law].rule)}${ended[law].at_n?` at N=${esc(num(ended[law].at_n))}`:''})`:''}</span>`:'<span class=muted>waiting</span>';
    return `<table class=map-depth><thead><tr><th>law</th><th title="the depth worker takes one law at a time: the law in focus first, then the depth list in its order">depth worker</th><th>deepest</th><th>holds its kind to</th><th>invalidated at</th><th title="the next size priced from the law's own peak memory at the sizes below; past half the host's memory, the law is settled at its memory ceiling">memory ceiling</th><th>its kinds in the depth campaign</th></tr></thead><tbody>${all.map(([law,e])=>`<tr><td>${lawLink(law,e.of,e.label,e.origin)}</td><td>${where(law)}</td><td>${esc(size(e.deepest))}</td><td>${esc(size(e.holds_to))}</td><td>${e.invalidated_at!=null?`<b class=warn>${esc(num(e.invalidated_at))}</b>`:'no'}</td><td>${ceilingText(e.ceiling)}</td><td class=muted>${Object.entries(e.kinds||{}).map(([n,k])=>`${esc(num(n))} ${esc(k)}`).join(' · ')}</td></tr>`).join('')}</tbody></table>`}
  function ceilingText(c){if(!c)return '<span class=muted>not reached</span>';const g=b=>`${(+b/2**30).toFixed(1)} GiB`;return `<b class=warn title="priced from its own peaks at ${esc(c.from||'the sizes below')}, growth ${esc(c.growth)}; ${c.share!=null?`${esc(Math.round(100*c.share))}% of the host's ${esc(g(c.total_bytes||0))}`:`the host's reach ${esc(g(c.reach_bytes||0))} with ${esc(g(c.free_bytes||0))} kept free`}">settled at N=${esc(num(c.reached))}</b>: N=${esc(num(c.next_n))} needs ${esc(g(c.needs_bytes))}, ${esc(g(c.reach_bytes||0))} reachable`}
  function queue(d){
    const q=(d&&d.focus&&d.focus.queue)||[];
    if(!q.length)return '<div class=empty>the queue arrives with the focus’s first step</div>';
    return `<table class=map-queue><thead><tr><th></th><th>law</th><th>score</th><th>where it stands</th><th></th></tr></thead><tbody>${q.map((e,i)=>{
      const free=e.status==='waiting', back=e.status==='skipped'||!['waiting','in focus'].includes(e.status);
      return `<tr><td class=muted>${i+1}</td><td>${lawLink(e.law,e.campaign,e.label,e.origin)}</td><td>${scoreText(e)}</td><td>${esc(e.status==='unconfirmed'?'a lucky hit':e.status)}${e.region?` · ${esc(e.region)}`:''}${e.type?` <span class=muted>· ${esc(e.type)}</span>`:''}</td><td>${free?`<button type=button class=chip data-admin-write data-map-do=skip data-map-law="${esc(e.law)}">skip</button>`:''}${back?`<button type=button class=chip data-admin-write data-map-do=back data-map-law="${esc(e.law)}">put back</button>`:''}</td></tr>`}).join('')}</tbody></table>`}
  function done(d){
    const list=((d&&d.focus&&d.focus.done)||[]).slice().reverse();
    if(!list.length)return '<div class=empty>no law’s focus has ended yet</div>';
    return `<ul class=map-done>${list.map(e=>`<li><b>${lawLink(e.law,e.of,e.label,e.origin)}</b> ${esc(stageText(e.stage))}${e.region?` as ${esc(e.region)}`:''}${e.type?` (${esc(e.type)})`:''}${e.why?`: ${esc(e.why)}`:''}${e.sensitivity?` · sensitive to ${esc(e.sensitivity.on)}`:''}${e.core?` · core: ${esc(e.core.join(', ')||'none alone')}`:''}</li>`).join('')}</ul>`}
  function bytesText(n){n=+n||0;const u=['B','KiB','MiB','GiB','TiB'];let i=0;while(n>=1024&&i<u.length-1){n/=1024;i++}return `${n<10&&i?n.toFixed(1):Math.round(n)} ${u[i]}`}
  function seedState(b){
    const m=b.seeded;
    if(m&&m.selected)return `<span class=good>in the map since ${esc(String(m.at||'').replace('T',' ').slice(0,16))}</span>${m.laws_recorded===false?' <span class=muted title="read before its laws were recorded one by one: synchronize reads it again for each law\u2019s score and code">(synchronize to read its scores)</span>':` <span class=muted>${esc(num(m.laws_standing||0))} laws, zones ${esc((m.regions||[]).join(', ')||'none')}</span>`}`;
    if(m)return `<span class=muted>let go ${esc(String(m.let_go_utc||'').replace('T',' ').slice(0,16))}; its readings kept</span>`;
    if(b.identical_to)return `<b class=warn>identical to ${esc(b.identical_to)}: refused</b>`;
    return '<span class=muted>not in the map</span>'}
  function importRow(b){
    if(!b.readable)return `<tr class=map-import-unread><td></td><td><code>${esc(b.name)}</code></td><td colspan=6 class=muted>not readable yet${b.why?`: ${esc(b.why)}`:''} (still being copied?)</td></tr>`;
    const same=b.science_same?'<span class=good>same</span>':`<b class=warn title="${esc((b.science_differ||[]).join(', '))}: its laws come in alone, each run here from nothing, no score or zone carried">another science: laws only</b>`;
    const on=!!(b.seeded&&b.seeded.selected), can=!b.identical_to&&(b.in_folder!==false||b.seeded);
    const where=b.in_folder===false?' <span class=muted title="read from its path or no longer in the import folder">(not in the folder)</span>':'';
    return `<tr><td><input type=checkbox class=map-import-tick data-admin-write data-import-name="${esc(b.bundle||b.name)}" ${on?'checked ':''}${can?'':'disabled'}></td><td><code>${esc(b.name)}</code>${where}</td><td>study ${esc(b.study)}</td><td>${b.build!=null?`build ${esc(b.build)}`:'<span class=muted>-</span>'}</td><td>${esc(SYS.clockLocal(b.built_utc,{date:true,seconds:true}))}</td><td>${b.bytes!=null?esc(bytesText(b.bytes)):'<span class=muted>-</span>'}</td><td>${b.part==='dex'?'<b>dex</b>: ':''}${esc(num(b.scoring||0))} scoring laws${b.laws!=null?` of ${esc(num(b.laws))}`:''}${b.regions!=null?`, ${esc(num(b.regions))} zone${+b.regions===1?'':'s'}`:''}</td><td>${same} ${seedState(b)}</td></tr>`}
  function dexLine(d){
    const w=(d&&d.dex)||{},c=w.counts||{},k=w.kept||{};
    const zoned=c.zones!=null&&c.readings!=null;
    const holds=zoned?`${esc(num(c.zones||0))} zones (${esc(num(c.mapped||0))} mapped, ${esc(num(c.not_mapped||0))} not mapped, ${esc(num(c.parked||0))} parked, ${esc(num(c.one_reading||0))} of one reading) holding ${esc(num(c.laws||0))} laws; ${esc(num(c.readings||0))} readings, <span class=good>${esc(num(c.here||0))} run here</span>, ${esc(num(c.imported||0))} imported; ${esc(num(c.verified_zones||0))} zones verified here${c.outcomes?`; ${esc(num(c.outcomes))} outcomes, ${esc(num(c.classes||0))} classes found`:''}`:`${esc(num(c.laws||0))} laws`;
    const last=w.path?`the last dex, a register of zones: <code>${esc(String(w.path).split('/').pop())}</code>, ${esc(SYS.clockLocal(w.utc,{date:true,seconds:true}))}: ${holds}${c.differs?`, <b class=warn>${esc(num(c.differs))} differ</b>`:''}${w.why?` (${esc(w.why)})`:''}; a new one when it changes (a zone mapped, a push ended, a class added, a law or zone verified), at most every 10 minutes, else once a day${k.hourly?`; kept: ${esc(k.hourly)} of the last day, ${esc(k.daily)} daily, ${esc(k.monthly)} monthly${w.pruned?`, ${esc(num(w.pruned))} older removed`:''}`:''}`:'no dex written yet: the first within a minute';
    const changes=(w.changes||[]).length?`<details class=map-dex-changes id=mapDexChanges${dexChangesOpen?' open':''}><summary>what this dex adds to the one read in</summary><ul>${w.changes.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></details>`:'';
    return `${changes}<div class="toolbar map-dex"><span class=muted>${last}${w.folder?` · in <code>${esc(w.folder)}</code>`:''}</span><button type=button class=gsd-control data-admin-write data-map-do=dex title="write this folder's register now: every zone, each with its laws and every reading by its size, run here or imported, and every run again checked against the chains recorded for it">write the dex now</button></div>`}
  function verdictText(v){return v==='confirmed'?'<span class=good>confirmed</span>':v==='denied'?'<b class=warn>denied</b>':v==='carried'?'<span class=muted title="taken as the dex recorded it: imported, not run here">as recorded</span>':'<span class=muted>unmatched</span>'}
  function dexCheck(d){
    const c=d&&d.focus&&d.focus.dex_check;if(!c)return '';
    const n=c.counts||{}, z=c.zone, rows=c.laws||[];
    const past=c.zones||[], line=z?(z.chosen?`<b>${past.length?'the next zone':'the first zone'}: ${lawLink(z.centre,z.campaign,z.code)}</b>${z.taken_utc?' <span class=muted>taken into focus '+esc(String(z.taken_utc).replace('T',' ').slice(0,16))+'</span>':' <span class=muted>taken at the focus’s next step</span>'}<div class=muted>${esc(z.why||'')}</div>`:`<b>${past.length?'no zone left to choose':'no zone chosen'}</b><div class=muted>${esc(z.why||'')}</div>`)
      :`<b>verifying the dex first</b>: ${esc(num(rows.length))} of ${esc(num(n.held||0))} laws read again${c.verify_to?`, each to N=${esc(num(c.verify_to))}`:''} ${lawBar({done:rows.length,planned:n.held||0,progress:n.held?rows.length/n.held:0},'laws of the dex read again and judged')}; no law is taken into focus before every law has read`;
    const tally=`${esc(num(n.confirmed||0))} confirmed, ${n.denied?`<b class=warn>${esc(num(n.denied))} denied</b>`:'0 denied'}, ${esc(num(n.unmatched||0))} unmatched${n.controls?`, ${esc(num(n.controls))} standing control${+n.controls===1?'':'s'} never chosen`:''}`;
    const groups=z&&z.groups&&z.groups.length?`<table class=map-zone-groups><thead><tr><th title="the law of its term set with the most others within the radius, then the smallest mean distance">centre</th><th title="verified laws within the radius of the centre, the centre counted">near it</th><th>of its term set</th><th>its terms</th><th title="mean distance from the centre to every verified law of its term set">mean</th></tr></thead><tbody>${z.groups.map(g=>`<tr><td>${lawLink(g.centre,z.campaign,g.code)}</td><td>${esc(num(g.near))} within ${esc(z.radius)}</td><td>${esc(num(g.laws))}</td><td class=muted>${esc((g.terms||[]).join(', '))}, ${esc(g.dynamics||'')}</td><td>${esc(Number(g.mean).toFixed(3))}</td></tr>`).join('')}</tbody></table>`:'';
    const table=rows.length?`<details class=map-dex-laws><summary>the dex’s laws as they read again (${esc(num(rows.length))})</summary><table class=map-dex-check><thead><tr><th>law</th><th title="its score in the dex">score there</th><th title="every chain run here against the chain of the same law, size, seed, start and length in the dex">read again</th><th title="chains that agree to the bit, that differ, and run to another length">chains</th><th>sizes compared</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${lawLink(r.law,c.campaign,r.code)}</td><td>${r.score!=null?esc(r.score):'<span class=muted>-</span>'}</td><td>${verdictText(r.verdict)}</td><td>${esc(num(r.agree||0))} agree${r.differ?`, <b class=warn>${esc(num(r.differ))} differ</b>`:''}${r.other_length?`, <span class=muted>${esc(num(r.other_length))} of another length</span>`:''}</td><td class=muted>${esc((r.sizes||[]).map(num).join(', ')||'-')}</td></tr>`).join('')}</tbody></table></details>`:'';
    const done=past.length?`<table class=map-zones-done><thead><tr><th>zone</th><th>its centre</th><th>how it ended</th><th title="its laws read alike to the centre">alike</th><th title="the edges found by stepping and halving; held: read again at the larger size">edges</th><th>its central law</th></tr></thead><tbody>${past.map(x=>`<tr><td>${esc(x.region||'-')}</td><td>${lawLink(x.centre,x.of,x.label)}</td><td>${x.stage==='mapped'?'mapped':`<span class=warn>${esc(stageText(x.stage))}</span>`}${x.kind?` <span class=muted>(${esc(x.kind)})</span>`:''}</td><td>${esc(num(x.members))}</td><td>${esc(num(x.edges))}${x.held_to?` <span class=good>held to N=${esc(num(x.held_to))}</span>`:''}</td><td>${x.central?lawLink(x.central.law,x.central.of,x.central.label):'<span class=muted>-</span>'}</td></tr>`).join('')}</tbody></table>`:'';
    return `<div class=map-dex-check-line>${line}<div class=muted>${tally}${c.campaign?` · the dex campaign C${esc(c.campaign)}`:''}${z&&z.passed_over?` · ${esc(num(z.passed_over))} laws passed over, inside or at the centre of a zone already searched`:''}</div></div>${done}${groups}${table}`}
  function seeds(d){
    const f=d&&d.focus, im=(d&&d.imports)||{};
    const where=im.folder?`<div class="toolbar map-import-where"><span>the import folder:</span> <code id=mapImportFolder>${esc(im.folder)}</code><button type=button class=gsd-control data-admin-write data-map-do=open_import title="open this folder in the file manager of the machine GSD runs on">open the folder</button><button type=button class=chip data-map-copy="${esc(im.folder)}" title="copy the folder's path">copy the path</button></div>
      <div class=muted>Put a dex or a study bundle into it, its <code>.tar.zst</code> as downloaded or its unpacked folder; it is listed below within a few seconds. A dex is read in by itself within a minute; a study bundle once ticked and synchronized. Nothing in the folder is changed.</div>${dexLine(d)}`
      :`<div class=empty>${esc(im.why||'no import folder')}</div>`;
    const list=(im.bundles||[]);
    const table=list.length?`<table class=map-imports><thead><tr><th title="ticked: its laws and zones are in this study's map">in the map</th><th>bundle</th><th>study</th><th>build</th><th>built</th><th>size</th><th>its laws</th><th>science and state</th></tr></thead><tbody>${list.map(importRow).join('')}</tbody></table>
      <div class=toolbar><button type=button class=gsd-control data-admin-write data-map-do=synchronize ${f?'':'disabled'} title="read in what is newly ticked and let go of what is unticked: its laws no longer focused on or taken deeper, its zones off the map; the readings already taken are kept">synchronize</button>${f?'':'<span class=muted>a seed joins a focus: start one first</span>'}</div>
      <div class="muted map-merge-line">Every dex and bundle ticked here is merged with this folder's own laws into the dex it writes every hour.</div>`
      :(im.folder?'<div class=empty>no dex or study bundle in the import folder yet</div>':'');
    return `${where}${table}${!list.length&&f?'<div class=empty>no seed yet: the study maps from its own laws alone</div>':''}`}
  function runOn(d){
    const lists=(d&&d.run_on_lists)||[], now=d&&d.run_on;
    if(now){
      const st=now.stages||{}, rows=(now.laws||[]).map(e=>`<tr><td>C${esc(e.campaign)}</td><td><code>${esc(short(e.law))}</code></td><td>${esc(e.class||'')}</td><td>${esc(e.stage)}</td><td class=muted>${esc(e.rule||'')}${e.at_n!=null?` at N=${esc(num(e.at_n))}`:''}</td></tr>`).join('');
      return `<div class=toolbar><span>${esc(num((now.laws||[]).length))} laws named by <code>${esc(now.list)}</code>: ${esc(num(st.waiting||0))} waiting to be decided again, ${esc(num(st['running on']||0))} running on, ${esc(num(st.settled||0))} settled again</span><button type=button class=gsd-control data-admin-write data-map-do=run_on_clear title="name no more laws; a law already run on goes on">name no more</button></div>
        <table class=map-run-on><thead><tr><th>campaign</th><th>law</th><th>class at the gate</th><th>where it stands</th><th>its latest decision</th></tr></thead><tbody>${rows}</tbody></table>`}
    if(!lists.length)return '<div class=empty>no run-on list for this folder\u2019s study</div>';
    return lists.map(l=>`<div class=toolbar><span>study ${esc(l.study)}: ${esc(num(l.held))} laws ${esc(l.gate)} holds at N=${esc(num(l.at_n))} in ${esc(l.bundle||'its bundle')}, ${esc(num(l.run_on))} of them read something (${Object.entries(l.classes||{}).map(([k,v])=>`${esc(k)} ${esc(num(v))}`).join(', ')})</span><button type=button class=gsd-control data-admin-write data-map-do=run_on data-map-study="${esc(l.study)}" title="each named law is decided again at the size its gate held it and goes to the next size; the gate's own counts do not move">run them on</button></div>`).join('')}
  function render(d){
    data=d||data;
    const put=(id,html)=>{const el=document.getElementById(id);if(el)SYS.patchHtml(el,html)};
    const scope=document.getElementById('mapScope');if(scope)scope.textContent=data&&data.focus?`study ${data.focus.study}`:'';
    const typing=['mapRings','mapConfirm','mapContenders','mapOutward','mapInside','mapPerType','mapStudy'].some(id=>{const el=document.getElementById(id);return el&&document.activeElement===el});
    const box=document.getElementById('mapSettings');if(box)settingsOpen=!!box.open;
    const fold=document.getElementById('mapZoneLaws');if(fold)lawsOpen=!!fold.open;
    const alone=document.getElementById('dexGroupsAlone');if(alone)aloneOpen=!!alone.open;
    ((data&&data.groups&&data.groups.zones)||[]).forEach(z=>{if(z.status!=='searched')return;const el=document.getElementById('dexFolded'+z.number);if(el)foldedOpen[z.number]=!!el.open});
    ((data&&data.groups&&data.groups.classes)||[]).forEach(c=>{const el=document.getElementById('dexClass'+c.number);if(el)classOpen[c.number]=!!el.open});((data&&data.groups&&data.groups.found&&data.groups.found.classes)||[]).forEach(k=>{const el=document.getElementById('dexClass-'+k.name);if(el)classOpen[k.name]=!!el.open});
    {const el=document.getElementById('mapDexChanges');if(el)dexChangesOpen=!!el.open}
    {const el=document.getElementById('dexScheme');if(el)schemeOpen=!!el.open}
    {const el=document.getElementById('dexUniversality');if(el)universalityOpen=!!el.open}
    {const el=document.getElementById('dexFound');if(el)foundOpen=!!el.open}
    const at=Date.parse(String((data&&data.zone_now&&data.zone_now.at)||''));if(isFinite(at))offsetMs=Date.now()-at;
    if(!typing)put('mapControls',controls(data));
    put('mapSync',syncPanel(data));put('mapGroups',groupsPanel(data));put('mapCurrent',current(data));put('mapWorking',working(data));put('mapRegions',regions(data));put('mapDepth',depthTable(data));put('mapQueue',queue(data));put('mapFocusList',listTable(data,'focus'));put('mapDepthList',listTable(data,'depth'));put('mapDone',done(data));put('mapRunOn',runOn(data));put('mapSeed',dexCheck(data)+seeds(data));
    document.querySelectorAll('.map-import-tick').forEach(t=>{const k=t.getAttribute('data-import-name');if(k in pendingTicks)t.checked=!!pendingTicks[k]});
    wire();
    if(!ticking&&typeof setInterval==='function'){ticking=true;setInterval(tick,1000)}}
  function value(id){const el=document.getElementById(id);return el?el.value:''}
  function bodyFor(button){
    const what=button.getAttribute('data-map-do'), law=button.getAttribute('data-map-law');
    if(what==='start')return {do:'start',study:value('mapStudy')||undefined};
    if(what==='stop')return {do:'stop'};
    if(what==='split')return {do:'split',split:value('mapSplit')};
    if(what==='law')return {do:'law',law:law||value('mapLaw')};
    if(what==='skip'||what==='back')return {do:what,law};
    if(what==='run_on')return {do:'run_on',study:button.getAttribute('data-map-study')||undefined};
    if(what==='synchronize')return {do:'synchronize',ticked:[...document.querySelectorAll('.map-import-tick')].filter(t=>t.checked).map(t=>t.getAttribute('data-import-name'))};
    if(what==='open_import')return {do:'open_import'};
    if(what==='dex')return {do:'dex'};
    if(what==='verify_again')return {do:'verify_again'};
    if(what==='order')return {do:'order',list:button.getAttribute('data-map-list'),law:law||'',move:button.getAttribute('data-map-move')};
    if(what==='run_on_clear')return {do:'run_on',clear:true};
    return {do:'settings',settings:{radii:parseRings(value('mapRings')),confirm_share:+value('mapConfirm'),contenders:+value('mapContenders'),outward_most:+value('mapOutward'),inside_share:+value('mapInside'),mapped_per_type:+value('mapPerType')||3}}}
  function doneNote(body,d){
    if(body.do==='verify_again'&&d&&d.verify_again)return `${num(d.verify_again.released||0)} zone${+d.verify_again.released===1?'':'s'} of ${num(d.verify_again.zones||0)} set to run one reading again here`;
    if(body.do!=='synchronize'||!d)return `done: ${body.do}`;
    const parts=[];
    (d.read_in||[]).forEach(r=>parts.push(`read in ${r.bundle}${r.read_again?' again':''}: ${num(r.laws_added||0)} laws new, ${num(r.laws_standing||0)} standing on its scores`));
    (d.let_go||[]).forEach(r=>parts.push(`let go of ${r.bundle}`));
    (d.refused||[]).forEach(r=>parts.push(`refused ${r.name}: ${r.why}`));
    return parts.length?parts.join(' · '):'synchronized: nothing changed'}
  async function act(body){
    note='';
    try{data=await SYS.postJson('/api/focus',body);note=doneNote(body,data);if(body.do==='synchronize')pendingTicks={}}
    catch(e){note=String((e&&e.message)||e)}
    render(data)}
  function wire(){
    if(wired)return;const root=document.getElementById('gsdMap');if(!root)return;wired=true;
    root.addEventListener('click',e=>{
      const copy=e.target.closest&&e.target.closest('[data-map-copy]');if(copy){const text=copy.getAttribute('data-map-copy');Promise.resolve(navigator.clipboard&&navigator.clipboard.writeText(text)).then(()=>{copy.textContent='copied'}).catch(()=>{});return}
      const button=e.target.closest&&e.target.closest('[data-map-do]');if(!button)return;
      let body;try{body=bodyFor(button)}catch(err){note=String(err.message||err);render(data);return}
      act(body)});
    root.addEventListener('change',e=>{if(e.target&&e.target.classList&&e.target.classList.contains('map-import-tick'))pendingTicks[e.target.getAttribute('data-import-name')]=!!e.target.checked;})}
  async function refresh(force){
    if(busy&&!force)return;busy=true;let changed=true;
    try{const got=await SYS.getFresh('/api/focus');changed=got.changed||data==null;data=got.data}
    catch(e){note=String((e&&e.message)||e)}
    finally{busy=false;if(changed||force||note)render(data)}}
  window.GSD_MAP={refresh,render,act,bodyFor,parseRings,ringsText,lawHref,doneNote,forText,longText,whereText,tick,partHtml,termChip,get data(){return data},set data(v){data=v},get note(){return note},get pendingTicks(){return pendingTicks}};
})();
(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc, MAP=window.GSD_MAP;
  let data=null, busy=false, note='', wired=false;
  const num=v=>Number(v).toLocaleString('en-US');
  const gib=b=>b==null?'-':`${(Number(b)/1073741824).toFixed(b<1073741824?2:1)} GiB`;
  const link=(law,camp,label)=>`<a class="candidate-link map-law" href="${esc(MAP.lawHref(law,camp))}" title="the law page of ${esc(law||'')}: its curves over N">${esc(label||String(law||'').slice(0,10))}</a>`;
  const reachHref=(law,camp,n)=>{const [path,frag]=MAP.lawHref(law,camp).split('#');return `${path}&dex=${encodeURIComponent(n)}${frag!=null?'#'+frag:''}`};
  const reachLink=(law,camp,n,where,text)=>`<a class="candidate-link top-reach" href="${esc(reachHref(law,camp,n))}" title="the reading at N=${esc(num(n))} in ${esc(where)}: ${esc(String(law||'').slice(0,16))}, opened on its law page under \u2018in the dex\u2019">${esc(text)}</a>`;
  const button=(what,law,camp,text,title,to)=>`<button type=button class=gsd-control data-admin-write data-top-do=${what} data-top-law="${esc(law)}" data-top-campaign="${esc(camp||'')}"${to!=null?` data-top-to="${esc(to)}"`:''} title="${esc(title)}">${esc(text)}</button>`;
  function put(id,html){const el=document.getElementById(id);if(el)SYS.patchHtml(el,html)}
  const MODE_WORDS={push:'the N-push',zone:'the zone search',blind:'the blind ladder'};
  const hm=t=>esc(SYS.clockLocal(t));
  const hours=h=>h==null?'-':h<1/60?'under a minute':MAP.longText(+h*3600);
  const seedTime=s=>{if(s==null||!isFinite(+s))return '?';s=+s;return s<90?`${Math.round(s)} s`:s<5400?`${Math.round(s/60)} min`:`${(s/3600).toFixed(1)} h`};
  function seedSpan(w){if(!w)return null;const a=seedTime(w.low),b=seedTime(w.high);if(a===b)return `about ${b}`;
    const [va,ua]=a.split(' '),[,ub]=b.split(' ');return ua===ub?`${va} to ${b}`:`${a} to ${b}`}
  function seedWords(w){if(!w)return '';const parts=`${seedTime(w.evolve)} of it its chains’ run, ${seedTime(w.probe)} its probes’ read`;
    return w.priced?`priced from every size it ran, N=${num(w.from[0])} to ${num(w.from[1])}, grown between N^${(+w.growth[0]).toFixed(2)} and N^${(+w.growth[1]).toFixed(2)}; a typical seed about ${seedTime(w.typical)}, ${parts}; the law page shows the same window`
      :`from the fastest to the slowest of its ${w.seeds} seed${w.seeds===1?'':'s'} at this size; a typical seed ${seedTime(w.typical)}, ${parts}`}
  function modeLine(m){
    if(!m)return '<div class=muted>the fleet has no mode yet: it takes one at the controller’s next pass</div>';
    return `<div class="toolbar top-mode"><span>the fleet is in <b>${esc(MODE_WORDS[m.mode]||m.mode)}</b>${m.beside&&MODE_WORDS[m.beside]?` with <b>${esc(MODE_WORDS[m.beside])}</b> beside it`:''}${m.why?`: ${esc(m.why)}`:''}${m.since?` <span class=muted>(since ${hm(m.since)})</span>`:''}</span><span class=muted>the N-push takes what it needs first while the push list holds a law, and the zone search or the blind ladder runs beside it on the rest (903); else the zone search while a zone has work, else the blind ladder</span></div>`}
  function runsTable(running,camp){
    if(!running.length)return '';
    return `<table class=top-runs><thead><tr><th>N</th><th>seed</th><th>law</th><th>running for</th><th title="the resident memory of its run now, and the most it has held">memory now</th><th>at most</th></tr></thead><tbody>${running.map(r=>`<tr><td>${esc(num(r.n))}</td><td>${esc(r.seed)}</td><td>${link(r.law,r.of||camp,r.label)}</td><td>${r.elapsed!=null?esc(MAP.forText(r.elapsed)):`since ${hm(r.since)}`}</td><td>${r.memory_now!=null?esc(gib(r.memory_now)):'<span class=muted>no reading yet</span>'}</td><td>${r.memory_peak!=null?esc(gib(r.memory_peak)):'-'}</td></tr>`).join('')}</tbody></table>`}
  const pastButton=e=>button('push_past',e.law,e.of,`past N=${num(e.ceiling||1048576)}`,`let it go one size past N=${num(e.ceiling||1048576)}, where the N-push stops a law unless it is pushed past`);
  function pushed(d){
    const rows=d.pushed||[], now=d.now, slot=d.slot||{}, running=slot.running||[], waiting=slot.waiting||[], done=d.done||[];
    const held=running.reduce((a,r)=>a+(+r.memory_now||0),0);
    const line=running.length?`<div class=toolbar><span>the N-push runs ${esc(num(running.length))} seed${running.length===1?'':'s'} of ${link(running[0].law,running[0].of||slot.campaign,running[0].label)} now${held?`, holding ${esc(gib(held))} between them`:''}</span></div>${runsTable(running,slot.campaign)}`
      :now?`<div class=toolbar><span>the N-push holds ${link(now.law,now.campaign,now.label)}${now.since?` since ${hm(now.since)}`:''}: between rungs, its last being probed or its next being bought</span></div>`
      :'<div class=toolbar><span class=muted>no law is being pushed: push one and the whole fleet takes it at once</span></div>';
    const order=(e,i)=>`${i?button('push_move',e.law,e.of,'first','put it first: its runs under way stop, saved, and the N-push takes this law at once',0):''}${i>1?button('push_move',e.law,e.of,'up','one place up',i-1):''}`;
    const list=rows.length?`<table class=top-pushed><thead><tr><th></th><th>law</th><th title="who put it on the list">by</th><th title="the deepest size any of its runs has finished">deepest N</th><th>pushed since</th><th>order</th><th></th></tr></thead><tbody>${rows.map((e,i)=>`<tr><td class=muted>${i+1}</td><td>${link(e.law,e.of,e.label)}${now&&now.law===e.law?' <b>being pushed now</b>':''}</td><td class="${e.by==='the operator'||!e.by?'top-by-you':'muted'}" title="${e.by==='the operator'||!e.by?'pushed by hand: it goes to the front of the list, and the push that was running is set aside with its seeds saved':'put on the list by the zoning'}">${esc(e.by==='the operator'||!e.by?'you':e.by)}</td><td title="it stops at N=${esc(num(e.ceiling||1048576))} unless pushed past it">${e.deepest!=null?esc(num(e.deepest)):'<span class=muted>none yet</span>'}</td><td class=muted>${esc(String(e.since||'').replace('T',' ').slice(0,16))}</td><td>${order(e,i)}</td><td>${pastButton(e)}${button('unpush',e.law,e.of,'stop pushing','take it off the push list: if it is first, its runs under way stop at once and the next law starts')}</td></tr>`).join('')}</tbody></table>`:'<div class=empty>no law is pushed: mark one on its law page, or below</div>';
    const wait=waiting.length?`<div class=muted>waiting, their runs kept, to go on once the list ahead of them is done: ${waiting.map(w=>link(w.law,w.of||slot.campaign,w.label)).join(', ')}</div>`:'';
    const ended=done.length?`<div class=muted>pushed to their limit: ${done.slice().reverse().map(e=>`${link(e.law,e.of,e.label)}${e.at_n?` to N=${esc(num(e.at_n))}`:''}${e.rule?` (${esc(e.rule)})`:''}${e.rule==='ceiling'&&!rows.some(r=>r.law===e.law)?' '+pastButton(Object.assign({},e,{ceiling:e.at_n})):''}`).join(', ')}</div>`:'';
    return `${note?`<div class=warn>${esc(note)}</div>`:''}${modeLine(d.mode)}${line}${list}${wait}${ended}<div class=muted>While this list holds a law the fleet is in the N-push: the first law runs its whole ladder again from N=64, in a campaign of its own, 3 seeds a rung as every law's ladder runs, the next size bought once a run below it finishes; the zone search and the blind ladder wait, their runs stopped with their seeds saved. When memory binds, a rung's 3 seeds run fewer at once, in passes; at N=1,048,576, or when not one seed of the next size fits, the law is done and leaves the list; "past" lets one law go a size higher. Take the first law off, or move another above it, and its runs stop at once, saved: a law moved down goes on where it was when it is first again. A law you push, and a zone’s central law once its zone is mapped, joins the end of this list.</div>`}
  function phase(r,workers){const most=Math.min(workers,r.seeds||workers);return r.at_once<=1&&most>1?'one':r.at_once<most?'fewer':'all'}
  function timeline(f){
    const rows=(f.rungs||[]).filter(r=>r.state!=='done'&&r.ends_utc);
    if(!rows.length)return '';
    const t=u=>Date.parse(String(u||'')), t0=t(f.now_utc), t1=Math.max(...rows.map(r=>t(r.ends_utc)));
    if(!isFinite(t0)||!isFinite(t1)||t1<=t0)return '';
    const W=640,L=74,R=14,top=34,row=20,H=top+rows.length*row+26,X=v=>L+(v-t0)/(t1-t0)*(W-L-R);
    const label={all:'its seeds evolving, all at once',fewer:'evolving, fewer at once than its seeds',one:'evolving, one seed at a time',read:'its last seeds read by the probes'};
    const bars=rows.map((r,i)=>{const p=phase(r,f.workers),x0=X(Math.max(t0,t(r.starts_utc))),x1=Math.max(x0+3,X(t(r.ends_utc))),y=top+i*row;
      const xe=Math.min(x1,Math.max(x0,isFinite(t(r.evolved_utc))?X(t(r.evolved_utc)):x1)),span=seedSpan(r.seed);
      const said=`N=${num(r.n)}: ${r.seeds} seeds, ${r.at_once} at once, ${r.passes} pass${r.passes===1?'':'es'}${span?`, a seed ${span}`:''}; ${r.state==='running'?'under way':'ahead'}, ${clock(r.starts_utc)} to ${clock(r.ends_utc)}`;
      return `<text x="${L-6}" y="${y+13}" text-anchor=end class=top-axis>${esc(num(r.n))}</text><rect class="top-rung top-rung-${p}${r.state==='running'?' top-rung-now':''}" x="${x0.toFixed(1)}" y="${y+3}" width="${Math.max(1,xe-x0).toFixed(1)}" height="${row-6}" rx=3><title>${esc(said)}: its seeds evolve until ${esc(clock(r.evolved_utc||r.ends_utc))}</title></rect>${x1-xe>=1?`<rect class="top-rung top-rung-read" x="${xe.toFixed(1)}" y="${y+3}" width="${(x1-xe).toFixed(1)}" height="${row-6}" rx=3><title>${esc(said)}: the probes read its last seeds until ${esc(clock(r.ends_utc))}</title></rect>`:''}`}).join('');
    const marks=[['fewer','fewer than its seeds'],['two_passes','two passes'],['one_worker','one at a time']].map(([k,w])=>[(f.marks||{})[k],w]).filter(([m])=>m&&isFinite(t(m.at_utc)));
    const byN=new Map();for(const [m,w] of marks){const at=byN.get(m.n)||{m,words:[]};at.words.push(w);byN.set(m.n,at)}
    const lines=[...byN.values()].map(({m,words},i)=>{const x=X(Math.max(t0,t(m.at_utc))),anchor=x<L+90?'start':x>W-R-90?'end':'middle';
      return `<line class=top-mark x1="${x.toFixed(1)}" x2="${x.toFixed(1)}" y1="${top-4}" y2="${H-22}"></line><text x="${x.toFixed(1)}" y="${top-8-(i%2)*12}" text-anchor=${anchor} class=top-axis><title>from N=${num(m.n)}, about ${clock(m.at_utc)}</title>${esc(words.join(', '))} \u00b7 N=${esc(num(m.n))}</text>`}).join('');
    const end=f.end?`<line class=top-mark-end x1="${X(t1).toFixed(1)}" x2="${X(t1).toFixed(1)}" y1="${top-4}" y2="${H-22}"></line>`:'';
    const ticks=[0,.25,.5,.75,1].map(q=>{const v=t0+q*(t1-t0);return `<text x="${X(v).toFixed(1)}" y="${H-8}" text-anchor=${q===0?'start':q===1?'end':'middle'} class=top-axis>${q===0?'now':SYS.clockLocal(v)}</text>`}).join('');
    const legend=['all','fewer','one'].filter(p=>rows.some(r=>phase(r,f.workers)===p)).concat(rows.some(r=>r.evolved_utc&&r.evolved_utc!==r.ends_utc)?['read']:[]).map(p=>`<span class=top-key><span class="top-swatch top-rung-${p}"></span>${esc(label[p])}</span>`).join('');
    return `<svg class="top-chart top-timeline" viewBox="0 0 ${W} ${H}" role=img aria-label="the rungs ahead over time, with the points where memory binds">${lines}${end}${bars}${ticks}</svg><div class=top-legend>${legend}</div>`}
  const clock=u=>u?SYS.clockLocal(u):'-';
  function breaks(f){
    const m=f.marks||{}, t=u=>Date.parse(String(u||''));
    const said=[];
    if(m.fewer)said.push(`fewer than its ${esc(m.fewer.seeds)} seeds at once from N=${esc(num(m.fewer.n))} (${esc(m.fewer.at_once)} at once), from about ${esc(clock(m.fewer.at_utc))}`);
    if(m.two_passes)said.push(`two passes from N=${esc(num(m.two_passes.n))} (${esc(m.two_passes.seeds)} seeds, ${esc(m.two_passes.at_once)} at once), from about ${esc(clock(m.two_passes.at_utc))}`);
    if(m.one_worker)said.push(`one seed at a time from N=${esc(num(m.one_worker.n))}, from about ${esc(clock(m.one_worker.at_utc))}${m.two_passes&&m.two_passes.n!==m.one_worker.n?`, ${esc(hours((t(m.one_worker.at_utc)-t(m.two_passes.at_utc))/3600000))} after the first two-pass rung`:''}`);
    return said.length?`<div>memory binds: ${said.join('; ')}.</div>`:'<div class=muted>memory does not bind on the rungs ahead: every one runs on every worker at once</div>'}
  function endLine(f){
    const lim=f.limit, e=f.end;
    const stop=lim?`N=${esc(num(lim.n))} would need ${esc(gib(lim.needs_bytes))} for one seed, more than the ${esc(gib(lim.reach_bytes))} the host admits: the push ends below it`:'every size of its ladder fits';
    const when=e?`; its last rung N=${esc(num(e.n))} ends near ${esc(clock(e.ends_utc))}, about ${esc(hours(e.hours))} from now`:'; the time ahead is read once a rung has finished a run';
    return `<div class=${lim?'warn':'muted'}>${stop}${when}</div>`}
  function chart(f){
    const rungs=f.rungs||[], pts=rungs.filter(r=>r.peak_bytes).map(r=>[r.n,r.peak_bytes]), ahead=rungs.filter(r=>!r.peak_bytes&&r.needs_bytes).map(r=>[r.n,r.needs_bytes]).concat(f.limit&&f.limit.needs_bytes?[[f.limit.n,f.limit.needs_bytes]]:[]);
    if(!pts.length)return '';
    const all=pts.concat(ahead).concat(f.reach_bytes?[[pts[0][0],f.reach_bytes]]:[]), W=560,H=200,P=46;
    const xs=all.map(p=>Math.log2(p[0])), ys=all.map(p=>Math.log2(p[1]));
    const x0=Math.min(...xs),x1=Math.max(...xs)+0.5,y0=Math.min(...ys)-0.5,y1=Math.max(...ys)+0.5;
    const X=v=>P+(Math.log2(v)-x0)/((x1-x0)||1)*(W-P-10), Y=v=>H-24-(Math.log2(v)-y0)/((y1-y0)||1)*(H-34);
    const path=p=>p.map((q,i)=>`${i?'L':'M'}${X(q[0]).toFixed(1)},${Y(q[1]).toFixed(1)}`).join('');
    const reach=f.reach_bytes?`<line class=top-reach x1="${P}" x2="${W-10}" y1="${Y(f.reach_bytes).toFixed(1)}" y2="${Y(f.reach_bytes).toFixed(1)}"></line><text x="${W-12}" y="${(Y(f.reach_bytes)-4).toFixed(1)}" text-anchor=end class=top-axis>the host's reach, ${esc(gib(f.reach_bytes))}</text>`:'';
    const dots=pts.map(q=>`<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r=4 class=top-peak><title>N=${num(q[0])}: ${gib(q[1])} at most, measured</title></circle>`).join('')+ahead.map(q=>`<circle cx="${X(q[0]).toFixed(1)}" cy="${Y(q[1]).toFixed(1)}" r=4 class=top-ahead><title>N=${num(q[0])}: ${gib(q[1])} a seed, priced</title></circle>`).join('');
    const ticks=[...new Set(all.map(p=>p[0]))].map(n=>`<text x="${X(n).toFixed(1)}" y="${H-8}" text-anchor=middle class=top-axis>${n>=1048576?`${n/1048576}M`:n>=1024?`${n/1024}k`:n}</text>`).join('');
    return `<svg class=top-chart viewBox="0 0 ${W} ${H}" role=img aria-label="peak memory of one seed over N"><text x=4 y=12 class=top-axis>peak memory of one seed, log scale</text>${reach}<path class=top-line d="${path(pts)}"></path>${ahead.length?`<path class=top-line-ahead d="${path([pts[pts.length-1]].concat(ahead))}"></path>`:''}${dots}${ticks}</svg>`}
  function memoryWhy(r){
    const said=[];
    if(r.state==='done'){if(r.typical_bytes&&r.peak_bytes&&r.typical_bytes!==r.peak_bytes)said.push(`a typical run ${gib(r.typical_bytes)}, the largest ${gib(r.peak_bytes)}`)}
    else{
      if(r.asked_bytes)said.push(`the admission asks ${gib(r.asked_bytes)} to start a seed`);
      if(r.grown_bytes)said.push(`grown from the whole runs below, ${gib(r.grown_bytes)}`);
      if(r.hold_bytes)said.push(`a running seed held at about ${gib(r.hold_bytes)}`);
      if(r.live_bytes)said.push(`its runs under way at ${gib(r.live_bytes)} so far`);
      else if(r.cut_bytes)said.push(`its runs cut short reached ${gib(r.cut_bytes)}`)}
    return said.length?` title="${esc(said.join('; '))}"`:''}
  function ceilingLine(f){
    const c=f.ceiling;if(!c||!c.next)return '';
    const span=seedSpan(c.next_seed);
    const cost=c.next_bytes?`; pushed past it, N=${esc(num(c.next))} would ask ${esc(gib(c.next_bytes))} a seed${c.next_fits===false?', more than the host admits':c.next_at_once?`, ${esc(c.next_at_once)} at once`:''}${span?`, <span title="${esc(seedWords(c.next_seed))}">a seed ${esc(span)}</span>`:c.next_seconds?`, a run about ${esc(MAP.forText(c.next_seconds))}`:''}`:'';
    return `<div class=muted>the N-push stops this law at N=${esc(num(c.n))}, its ceiling${cost}</div>`}
  function underWay(f){
    const u=f.under_way, said=[];
    if(u){
      const next=u.more>0?`${esc(u.more)} more fit${u.more===1?'s':''} now`:`the next asks ${esc(gib(u.asked_bytes))} and ${esc(gib(u.headroom_bytes))} is free above the host's floor, so it waits for one to finish`;
      said.push(`<div>N=${esc(num(u.n))} under way: ${esc(u.running)} seed${u.running===1?' runs':'s run'} at once, the admission holding ${esc(gib(u.held_bytes))} for ${u.running===1?'it':'them'}${u.live_bytes?` (the largest at ${esc(gib(u.live_bytes))} so far)`:''}; ${next}</div>`)}
    for(const r of (f.rungs||[]).filter(r=>r.waits))said.push(`<div class=warn>N=${esc(num(r.n))}: the admission asks ${esc(gib(r.needs_bytes))} to start one seed, more than the ${esc(gib(f.reach_bytes))} the host admits; its seeds wait until the ask falls</div>`);
    return said.join('')}
  function rungTable(f){
    const state={done:'done',running:'<b>under way</b>',ahead:'<span class=muted>ahead</span>'};
    const rows=(f.rungs||[]).map(r=>`<tr${r.state==='running'?' class=top-running':''}><td>${esc(num(r.n))}</td><td>${state[r.state]||esc(r.state)}</td><td>${r.state==='done'?`${esc(r.done)} of ${esc(r.seeds)}${r.failed?` <span class=warn>${esc(r.failed)} failed</span>`:''}`:`${esc(r.seeds)}${r.state==='running'?`, ${esc(r.left)} left`:''}`}</td><td>${r.at_once!=null?esc(r.at_once):'-'}</td><td>${r.passes!=null?esc(r.passes):'-'}</td><td${memoryWhy(r)}>${r.peak_bytes?esc(gib(r.peak_bytes)):r.needs_bytes?`<span class=muted>${esc(gib(r.needs_bytes))} priced</span>`:'-'}</td><td title="${esc(seedWords(r.seed))}">${r.seed?esc(seedSpan(r.seed)):r.seconds!=null?esc(MAP.forText(r.seconds)):'-'}</td><td>${r.hours!=null?esc(hours(r.hours)):'-'}</td><td class=muted>${r.starts_utc&&r.ends_utc?`${esc(clock(r.starts_utc))} to ${esc(clock(r.ends_utc))}`:''}</td></tr>`).join('');
    return `<table class=top-sizes><thead><tr><th>N</th><th>rung</th><th>seeds</th><th title="how many of its seeds run, or ran, at the same time, one a worker, as memory admits">at once</th><th>passes</th><th title="the largest peak of its whole runs, or what the admission asks to start one seed">memory a seed</th><th title="one seed from its start until its probes have read it, the same window as the law page's: from its fastest seed to its slowest where it ran, priced from every size it ran where it did not">time a seed</th><th title="from its first start to its last finish; under way and ahead, from its start until the probes have read its last seeds, its passes at a seed's typical run">the rung takes</th><th>from, to</th></tr></thead><tbody>${rows||'<tr><td colspan=9 class=muted>no rung yet</td></tr>'}</tbody></table>`}
  function law(d){
    const l=d.law;if(!l)return '<div class=empty>no law is being pushed: push one and the fleet takes it next</div>';
    const f=l.ladder;
    const head=`<div class=toolbar><b>${link(l.law,l.campaign,l.label)}</b><span class=muted>${l.running?'being pushed now':'waiting for the N-push'}${l.deepest!=null?` · deepest N=${esc(num(l.deepest))} in any campaign`:''} · open its law page for every curve over N</span></div>`;
    if(!f)return `${head}<div class=muted>its ladder begins at the next pass of the controller</div>`;
    return `${head}<div class=muted>its ladder again from N=${esc(num(((f.rungs||[])[0]||{}).n||64))}, ${esc(f.workers)} worker${f.workers===1?'':'s'}, the host admitting ${esc(gib(f.reach_bytes))}; read again with every finished run</div>${endLine(f)}${ceilingLine(f)}${underWay(f)}${breaks(f)}${timeline(f)}${rungTable(f)}${chart(f)}`}
  const sig=v=>v==null?'?':String(Number(Number(v).toPrecision(6)));
  const pct=v=>v==null?'?':`${(100*Number(v)).toFixed(1)}%`;
  const short=h=>esc(String(h||'').slice(0,12)||'unknown');
  function registerZones(d){
    const r=d.register;
    const classes=(r&&r.classes)||[],unclassed=r&&r.classes?(r.unclassed||[]):((r&&r.zones)||[]);
    if(!r||!(classes.length||unclassed.length||(r.zones||[]).length))return '<div class=empty>no register yet: it is read from the dex this folder writes, the first within a minute of a dex being read in</div>';
    const c=r.counts||{},sc=r.science||{},pushedLaws=new Set((d.pushed||[]).map(x=>x.law));
    const head=`<div class=muted id=topRegisterHead>${r.classes?`<b>${esc(num(classes.length))} classes</b> of zones, each the outcomes its starts reach, holding ${esc(num(classes.reduce((a,k)=>a+k.zones.length,0)))} zones${unclassed.length?`, and ${esc(num(unclassed.length))} zones no class holds yet`:''}; `:''}${esc(num(c.zones||0))} zones (${esc(num(c.mapped||0))} mapped, ${esc(num(c.not_mapped||0))} not mapped, ${esc(num(c.parked||0))} parked, ${esc(num(c.one_reading||0))} of one reading) holding ${esc(num(c.laws||0))} laws; ${esc(num(c.readings||0))} readings, ${esc(num(c.here||0))} run here, ${esc(num(c.imported||0))} imported; ${esc(num(c.verified_zones||0))} zones verified here. Every reading was made under science <code title="${esc(sc.sha256||'')}">${short(sc.sha256)}</code>, ${esc(sc.analysis||'')}, calibration table <code title="${esc(sc.calibration_table||'')}">${short(sc.calibration_table)}</code>: a law's terms and couplings, its seeds and that hash replay it to the bit. As of the dex written ${esc(SYS.clockLocal(r.made_utc,{date:true,seconds:true}))}.</div>`;
    const rows=boardRows(r);
    const shown=boardShown(rows);
    const cols=BOARD.map(c=>`<th class="top-col top-col-${c.key}${c.key===board.sort?' top-sorted':''}" title="${esc(c.title||'')}">${c.sort===false?esc(c.label):`<button type=button class=top-sort data-top-sort="${c.key}" title="sort by ${esc(c.label||c.key)}: ${c.num?'largest first':'A to Z'}, again for the other way">${esc(c.label)}<span class=top-sort-arrow>${c.key===board.sort?(board.dir<0?'▼':'▲'):''}</span></button>`}</th>`).join('');
    const filters=BOARD.map(c=>`<th class="top-filter-cell top-col-${c.key}">${c.filter===false?'':`<input type=search class=top-filter data-top-filter="${c.key}" placeholder="filter" value="${esc(board.filter[c.key]||'')}" aria-label="filter ${esc(c.label||c.key)}" title="type to keep only the rows whose ${esc(c.label||c.key)} holds it">`}</th>`).join('');
    const said=`<div class="muted top-board-said" id=topBoardSaid>${boardSaid(rows,shown)}</div>`;
    return head+said+`<table class="top-register top-board" id=topRegisterTable><thead><tr>${cols}</tr><tr class=top-filters>${filters}</tr></thead><tbody id=topBoardBody>${boardBody(shown,r,pushedLaws)}</tbody></table>`}
  const BOARD=[
    {key:'rank',label:'#',num:true,filter:false,sort:false,title:'its place on the board as it is sorted and filtered now'},
    {key:'zone',label:'zone',num:true,title:'the zone’s number, kept from dex to dex'},
    {key:'law',label:'the law shown',title:'the zone’s central law where it has one, else its centre: its name, then how the zone stands'},
    {key:'class',label:'class',title:'the class found for the zone, the outcomes its eight starts reach, in words'},
    {key:'what',label:'what it is',title:'its class by the scheme in force, the law’s terms with their couplings, and its dynamics: its coordinates'},
    {key:'dex',label:'dex',num:true,title:'the global record: the largest size any law of the zone was read at in the dex read in, wherever it ran; not run here'},
    {key:'here',label:'verified up to',num:true,title:'the largest size this folder has run a law of the zone at itself, evolving and reading it again to check what the dex said; the next column says whether it read as the dex does'},
    {key:'verified',label:'verified',title:'a run here that reads the zone as the dex does, to the bit or within the probes’ tolerances; or one that reads otherwise'},
    {key:'box',label:'its box',title:'each coupling at the zone’s centre and how far the zone holds below and above it'},
    {key:'push',label:'',sort:false,filter:false}];
  const board={sort:'dex',dir:-1,filter:{}};
  function boardRows(r){
    const out=[],seen=new Set();
    const add=(z,k)=>{const key=`${z.zone}|${z.law}`;if(seen.has(key))return;seen.add(key);out.push(Object.assign({},z,{classSaid:k?k.said:'',classParked:!!(k&&k.parked)}))};
    (r.classes||[]).forEach(k=>(k.zones||[]).forEach(z=>add(z,k)));
    (r.classes?(r.unclassed||[]):(r.zones||[])).forEach(z=>add(z,null));
    return out}
  const termsText=z=>(z.terms||[]).map(t=>`${window.GSD_TERMS?window.GSD_TERMS.label(t.op):t.op} ${t.coeff?t.coeff.c0:''}`).join(' ');
  const boxText=z=>Object.entries(z.box||{}).map(([p,b])=>`${p} ${b.from}`).join(' ')+(z.edges&&z.edges.read!=null?` ${z.edges.held} of ${z.edges.read} edges held at N=${num(z.edges.n)}`:z.box&&Object.keys(z.box).length?'':' not searched');
  const VALUE={zone:z=>+z.zone||0,dex:z=>z.recorded_to==null?null:+z.recorded_to,here:z=>z.here_to==null?null:+z.here_to};
  const TEXT={zone:z=>String(z.zone??''),law:z=>`${z.label||''} ${z.law||''} ${z.status||''}${z.central?' its central law':''} ${z.laws||0} laws`,
    class:z=>`${z.found||''} ${z.classSaid||''}${z.classParked?' parked':''}${z.found?'':' not classed'}`,what:z=>`${z.class||'not classed'} ${termsText(z)} ${z.dynamics||''}`,
    dex:z=>z.recorded_to==null?'none':`${num(z.recorded_to)} ${z.recorded_to}`,here:z=>z.here_to==null?'not run here':`${num(z.here_to)} ${z.here_to}`,
    verified:z=>`${z.verified&&z.verified.here?`verified here ${z.verified.how||''}`:'as recorded'}${(z.otherwise||[]).length?' read otherwise':''}`,box:boxText};
  function boardShown(rows){
    const wanted=Object.entries(board.filter).map(([k,v])=>[k,String(v||'').trim().toLowerCase()]).filter(([k,v])=>v&&TEXT[k]);
    const kept=rows.filter(z=>wanted.every(([k,v])=>TEXT[k](z).toLowerCase().includes(v)));
    const col=BOARD.find(c=>c.key===board.sort)||BOARD[5];
    const byNum=(f,z)=>{const v=f(z);return v==null?null:v};
    const cmp=(a,b)=>{
      if(col.num&&VALUE[col.key]){const x=byNum(VALUE[col.key],a),y=byNum(VALUE[col.key],b);if(x!==y){if(x==null)return 1;if(y==null)return -1;return board.dir<0?y-x:x-y}}
      else if(TEXT[col.key]){const x=TEXT[col.key](a),y=TEXT[col.key](b);if(x!==y)return board.dir<0?y.localeCompare(x):x.localeCompare(y)}
      const d=(VALUE.dex(b)||0)-(VALUE.dex(a)||0);if(d)return d;
      const h=(VALUE.here(b)||0)-(VALUE.here(a)||0);if(h)return h;
      return (+a.zone||0)-(+b.zone||0)};
    return kept.slice().sort(cmp)}
  function boardSaid(rows,shown){
    const col=BOARD.find(c=>c.key===board.sort)||BOARD[5],wanted=Object.entries(board.filter).filter(([,v])=>String(v||'').trim());
    return `<b>${esc(num(shown.length))}</b> of ${esc(num(rows.length))} zones, one row a zone, sorted by ${esc(col.label)} ${board.dir<0?'largest first':'smallest first'}${board.sort==='dex'?', then by verified up to':''}${wanted.length?`; kept where ${wanted.map(([k,v])=>`${esc((BOARD.find(c=>c.key===k)||{}).label||k)} holds “${esc(v)}”`).join(' and ')}`:''}: press a heading to sort, type under it to filter`}
  function boardBody(shown,r,pushedLaws){
    const grammar=window.GSD_TERMS;
    const verified=z=>{const o=z.otherwise||[];
      const other=o.length?`<div class=warn title="a reading that does not match is one more reading of the zone's range, never an error; nothing recorded is rewritten">read otherwise: ${o.map(x=>`${esc(x.code||String(x.law||'').slice(0,10))}${(x.where||[]).length?` (${x.where.map(w=>`${esc(w.start)} ${esc(w.what)}: recorded ${esc(w.recorded==null?'nothing':w.recorded)}, read ${esc(w.read==null?'nothing':w.read)}`).join('; ')})`:''}`).join('; ')}</div>`:'';
      return (z.verified&&z.verified.here?`<span class="dex-chip good">verified here ${esc(z.verified.how||'')}</span>`:(o.length?'':'<span class=muted>as recorded</span>'))+other};
    const box=z=>{const sides=Object.entries(z.box||{});return sides.length?sides.map(([param,side])=>`<div>${MAP.partHtml(param,z.terms)} ${esc(sig(side.from))} <span class=muted>−${esc(pct(side.down))} +${esc(pct(side.up))}</span></div>`).join('')+(z.edges&&z.edges.read!=null?`<div class=muted>${esc(num(z.edges.held||0))} of ${esc(num(z.edges.read))} edges held at N=${esc(num(z.edges.n))}</div>`:''):'<span class=muted>not searched</span>'};
    if(!shown.length)return `<tr><td colspan=${BOARD.length} class=muted>no zone holds what the filters ask</td></tr>`;
    return shown.map((z,i)=>`<tr class="top-zone top-zone-${esc(String(z.status||'').replace(/\s+/g,'-'))}${z.classParked?' top-zone-parked':''}" data-key="zone-${esc(z.zone)}-${esc(String(z.law||'').slice(0,12))}"><td class="muted top-rank">${esc(i+1)}</td><td class=muted>${esc(z.zone)}</td><td>${link(z.law,r.home,z.label)}<div class=muted>${esc(z.status||'')}${z.central?', its central law':''} · ${esc(num(z.laws||0))} law${+z.laws===1?'':'s'}</div></td><td class=top-zone-class>${z.found?`<b>${esc(z.found)}</b>`:'<span class=muted>not classed</span>'}${z.classSaid?`<div class=muted>${esc(z.classSaid)}</div>`:''}${z.classParked?'<span class="dex-chip warn">parked</span>':''}</td><td><b>${esc(z.class||'not classed')}</b><div class=top-zone-terms>${grammar?grammar.html(z.terms||[]):''}</div><div class=muted>${esc(z.dynamics||'')}</div></td><td class=top-n>${z.recorded_to?reachLink(z.recorded_by||z.law,r.home,z.recorded_to,'the dex',num(z.recorded_to)):'<span class=muted>none</span>'}</td><td class=top-n>${z.here_to?`<b>${reachLink(z.here_by||z.law,r.home,z.here_to,'this folder',num(z.here_to))}</b>`:'<span class=muted>not run here</span>'}</td><td>${verified(z)}</td><td class=top-zone-box>${box(z)}</td><td>${!r.home||!z.law?'':pushedLaws.has(z.law)?'<span class=muted>on the push list</span>':button('push',z.law,r.home,'push to the N limit','put this law at the end of the push list: the N-push runs its ladder again here from N=64')}</td></tr>`).join('')}
  function boardAgain(){
    const r=(data||{}).register;if(!r)return;
    const rows=boardRows(r),shown=boardShown(rows),pushedLaws=new Set(((data||{}).pushed||[]).map(x=>x.law));
    const body=document.getElementById('topBoardBody'),said=document.getElementById('topBoardSaid');
    if(body)SYS.patchHtml(body,boardBody(shown,r,pushedLaws));if(said)SYS.patchHtml(said,boardSaid(rows,shown))}
  function render(d){
    data=d||data;const x=data||{};
    if(x.error||x.focus===false){put('topPushed',`<div class=empty>${esc(x.error||'no focus in this folder: start the study first')}</div>`);put('topLaw','');put('topRegister','');return}
    put('topPushed',pushed(x));put('topLaw',law(x));put('topRegister',registerZones(x));put('topClasses',classesHtml(x.classes));wire()}
  function classesHtml(c){
    if(!c||!(c.classes||[]).length)return '<div class=empty>the classes arrive with the first dex this folder writes</div>';
    const projected=p=>Object.entries(p||{}).map(([name,k])=>`${esc(name)}${k>1?` <span class=muted>(${esc(num(k))})</span>`:''}`).join('; ');
    const outs=o=>Object.entries(o||{}).slice(0,4).map(([name,k])=>`${esc(name)} <span class=muted>${esc(num(k))}</span>`).join(', ');
    const rows=c.classes.map(k=>`<tr class=top-class><td>${esc(k.name)}</td><td class=num>${esc(num(k.laws))}</td><td class=muted>${esc((k.zones||[]).length)}</td><td>${projected(k.projection_916)}</td><td>${outs(k.outcomes)}</td></tr>`).join('');
    const outcomes=(c.outcomes||[]).slice(0,12).map(o=>`<span class=dex-chip title="${esc(o.laws)} laws, ${esc(o.readings)} readings">${esc(o.name)}</span>`).join(' ');
    return `<div class=muted title="${esc(c.rule||'')}">${esc(num(c.laws))} laws in ${esc(num(c.classes.length))} classes${c.written_utc?`, read when the dex was written at ${esc(c.written_utc)}`:''}</div>`
      +`<table class="top-classes"><thead><tr><th>class: the eight settled words</th><th>laws</th><th>zones</th><th>scheme 916</th><th>outcomes</th></tr></thead><tbody>${rows}</tbody></table>`
      +(outcomes?`<div class=top-outcomes><b>outcomes</b> ${outcomes}</div>`:'')}
  async function act(body){
    note='';
    try{await SYS.postJson('/api/focus',body);data=await SYS.getJson('/api/focus/top')}
    catch(e){note=String((e&&e.message)||e)}
    render(data)}
  function sortBy(key){
    const col=BOARD.find(c=>c.key===key);if(!col||col.sort===false)return;
    if(board.sort===key)board.dir=-board.dir;else{board.sort=key;board.dir=col.num?-1:1}
    if(data)put('topRegister',registerZones(data))}
  function filterBy(key,value){board.filter[key]=String(value||'');boardAgain()}
  function wire(){
    if(wired)return;const root=document.getElementById('gsdTop');if(!root)return;wired=true;
    root.addEventListener('input',e=>{const f=e.target&&e.target.getAttribute&&e.target.getAttribute('data-top-filter');if(f)filterBy(f,e.target.value)});
    root.addEventListener('click',e=>{const s=e.target.closest&&e.target.closest('[data-top-sort]');if(s){sortBy(s.getAttribute('data-top-sort'));return}
      const b=e.target.closest&&e.target.closest('[data-top-do]');if(!b)return;
      const to=b.getAttribute('data-top-to');
      act({do:b.getAttribute('data-top-do'),law:b.getAttribute('data-top-law'),campaign:b.getAttribute('data-top-campaign')||undefined,...(to!=null?{to:Number(to)}:{})})})}
  async function refresh(force){
    if(busy&&!force)return;busy=true;let changed=true;
    try{const got=await SYS.getFresh('/api/focus/top');changed=got.changed||data==null;data=got.data}
    catch(e){note=String((e&&e.message)||e)}
    finally{busy=false;if(changed||force||note)render(data)}}
  window.GSD_TOP={refresh,render,act,sortBy,filterBy,board,boardRows,boardShown,get data(){return data},set data(v){data=v}};
})();
