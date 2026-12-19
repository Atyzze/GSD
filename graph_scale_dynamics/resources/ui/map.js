(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc;
  let data=null, note='', uploadNote='', wired=false, phasesOpen=false, settingsOpen=false, lawsOpen=false, aloneOpen=false, foldedOpen={}, classOpen={}, dexChangesOpen=false, schemeOpen=false, universalityOpen=false, foundOpen=false, compressionOpen=false, earlyGateOpen=false, dexHowOpen=false, zoneGroupsOpen=false, groupingClassesOpen=false, differsOpen=false, foldRows={}, foldFor={}, foldAsking={}, offsetMs=0, ticking=false;
  const num=v=>Number(v).toLocaleString('en-US');
  const size=v=>v==null?'not yet':num(v);
  const radiusText=r=>{const x=Number(r);return x<1e-3?x.toExponential(0):String(x)};
  const short=id=>String(id||'').slice(0,10);
  function lawHref(law,camp){return SYS.lawHref(law,camp)}
  function say(text){return esc(SYS.renameText(text))}
  function originText(o){return o?`<span class="muted map-origin" title="seeded from ${esc(o.bundle||'its bundle')}: its score in study ${esc(o.study||'?')}, where its code was ${esc(o.code||'?')}">from study ${esc(o.study||'?')}, ${esc(o.score)} there</span>`:''}
  function lawLink(law,camp,label,origin){const S=window.GSD_SYSTEM;return `<a class="candidate-link map-law" href="${esc(lawHref(law,camp))}" title="the law page of ${esc(S.lawNameTitle(law,label&&label!==short(law)?label:null))}">${esc(S.lawName(law))}</a>${origin?' '+originText(origin):''}`}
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
  function forText(s){return SYS.duration(s,'clock')}
  function longText(s){return SYS.duration(s,'long')}
  function clockText(utc){return SYS.clockLocal(utc)}
  function dateText(utc){return utc?SYS.clockLocal(utc,{date:true}):''}
  function since(utc,seconds){return `<span class=map-since data-map-since="${esc(utc||'')}">${esc(forText(seconds))}</span>`}
  function secondsOf(utc){const at=Date.parse(String(utc||''));return isFinite(at)?Math.max(0,(Date.now()-offsetMs-at)/1000):null}
  function runBar(r){if(!r.typical)return '';const state=SYS.progressState(+r.seconds||0,+r.typical);
    return SYS.progressBar({classes:`map-run-bar${state.cls==='overdue'?' over':''}`,fraction:state.fraction,decimals:1,attributes:` title="running for its typical time at this size: past the end it runs longer than the median" data-map-since="${esc(r.started_utc||'')}" data-map-typical="${esc(r.typical)}"`})}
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
    const who=['the N-push','class','zone','zone seeds','depth','Dex laws','blind','hand fed','other'].filter(k=>w[k]).map(k=>`${esc(k)} <b>${esc(num(w[k]))}</b>`).join(' · ')||'<b class=warn>nothing running</b>';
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
  function stageText(s){return {neighbourhood:'reading its neighbourhood',boundaries:'halving its boundaries',mapped:'mapped',unconfirmed:'a lucky hit: no zone found around it, kept to revisit',invalidated:'invalidated',parked:'parked: nothing to map ring by ring'}[s]||String(s||'')}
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
    return `<div class="map-doing${f.failing?' warn':''}" id=mapDoing title="what the focus does now and why, read every 4 s"><b>${say(f.doing||'the focus waits for its first step')}</b></div>
      <div class=muted>study <b>${esc(f.study)}</b> · ${f.stopped?'<b class=warn>the focus is off</b>':'the focus runs'}</div>
      ${orderLine(d)}
      <div class=muted>${workText}</div>
      <details class=map-settings id=mapSettings${settingsOpen?' open':''}><summary>the focus’s settings: how it maps a law (rarely changed; a change applies from the next law)</summary>
      <ul class="muted map-settings-words">
        <li><b>rings</b>: how far from the law its neighbours are drawn, and how many on each ring: <code>0.1:8</code> is 8 laws whose couplings differ by up to 10%.</li>
        <li><b>confirm at 0.1 by</b>: the share of the 0.1 ring that must read the law’s own kind before its kind counts as confirmed.</li>
        <li><b>deep laws</b>: how many of the best laws the focus keeps as contenders for the push; a law is pushed only from the push list.</li>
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
    return `<div class="map-order" title="within the mode it is in, the fleet takes its work in this order, runs and probes alike: each step takes a worker only when the steps before it have nothing queued; a run of the blind draw gives its slot, its seed saved, when a run of the zone in hand waits and no worker is free; work of another mode waits for its mode">the fleet\u2019s order within its mode: ${steps}${o.held?` \u00b7 next in line: <b>${esc(o.name)}</b>, <span class=warn>held: ${esc(o.held)}</span>`:o.name?` \u00b7 now on: <b>${esc(o.name)}</b>`:''}</div>`}
  function listTable(d,which){
    const rows=((d&&d.focus&&d.focus.lists)||{})[which]||[];
    if(!rows.length)return '<div class=empty>no scoring law waits for the focus</div>';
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
    const lines=Object.entries(c.boundaries||{}).map(([p,b])=>`<li>toward ${esc(short(p))}: between ${esc(b.between[0])} and ${esc(b.between[1])} of the line, ${esc(b.kinds[0])} to ${esc(b.kinds[1])}${b.why?` (${say(b.why)})`:''}</li>`).join('');
    const depth=c.depth||{};
    const early=c.early_call;
    const searching=!!c.search&&!Object.keys(c.radii||{}).length;
    const zoneCode=c.zone&&c.zone.code;
    const head=`<div class=toolbar><b>${lawLink(c.law,c.of,c.label,c.origin)}</b><span class=muted>${placeText(c)||(zoneCode?`the centre of zone <b>${esc(zoneCode)}</b> · `:'')}score ${scoreText(c)} · its kind: ${esc(c.kind??'not read here yet')}${c.kind_from&&c.kind!=null?` (in ${esc(c.kind_from)})`:''}${c.identified_from?`, read so from N=${esc(num(c.identified_from))}`:''} · ${esc(searching?(c.search_words||''):stageText(c.stage))}${c.why?` (${say(c.why)})`:''}</span><button type=button class=gsd-control data-admin-write data-map-do=skip data-map-law="${esc(c.law)}">skip this law</button></div>`;
    if(searching)return `${head}
      ${c.zone&&c.zone.why?`<details class=map-zone-why><summary>why zone ${esc(zoneCode||'')}</summary><div class=muted>${say(c.zone.why)}</div></details>`:''}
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
      <div>${sens?`sensitive to <b>${esc(sens.on)}</b>: ${say(sens.words)}`:'<span class=muted>sensitive to: not read yet (its seeds and the rings of 1e-3 or less)</span>'}</div>
      <div class=muted>its zone ${c.confirmed_at!=null&&(c.alike_to==null||+c.confirmed_at>+c.alike_to)?`stands at ring ${esc(radiusText(c.confirmed_at))}`:`reaches ${c.alike_to!=null?esc(c.alike_to):'no ring yet'}`} · its depth: deepest ${esc(size(depth.deepest))}, holds to ${esc(size(depth.holds_to))}${depth.invalidated_at!=null?`, <b class=warn>invalidated at ${esc(num(depth.invalidated_at))}</b>`:''}</div>
      ${lines?`<ul class=map-lines>${lines}</ul>`:''}${termsLine(c)}${searchBlock(c.search,c.search_words)}`}
  function howSearch(s){
    const j=esc(num(s.judge_n||4096)), c=esc(num(s.confirm_n||16384));
    return `<details class=map-search-how><summary>how the search works</summary><ol class=muted>
      <li><b>its centre</b>: one law, chosen on paper (a law of known answer first where the study's design leads with one and it is read in, then the dex's laws whose degree terms leave their structure open).</li>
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
      return `<tr${l.kinetic?' class=map-line-kinetic':''}><td>${esc(l.param)}${l.kinetic?' <span class=muted>(how the chain moves)</span>':''}</td><td>${l.sign>0?'up':'down'}</td><td>${steps||'<span class=muted>-</span>'}</td><td>${l.kinetic?(l.done?(l.hi!=null?`<b class=warn>${esc(l.why||'')}</b>`:`<span class=good>${esc(l.why||'')}</span>`):'<span class=muted>checking</span>'):l.hi!=null?`between ${esc(fmtAt(l.lo))} and ${esc(fmtAt(l.hi))}`:l.done?`<span class=muted>${esc(l.why||'none')}</span>`:'<span class=muted>stepping out</span>'}</td><td${e&&e.why?` title="${say(e.why)}"`:''}>${e?(e.held==null?'<span class=muted>reading</span>':e.held?'<span class=good>held</span>':`<b class=warn>moved</b>`):''}${e&&e.follow&&!e.at_confirm?' <span class=muted>followed: reading</span>':''}${e&&e.at_confirm?` <span class=muted title="an edge that is not where it was at the larger size is followed along the steps its line ran, not dropped">${esc(e.at_confirm.why)}</span>`:''}${e&&e.told?` <small class=muted title="what the smaller size foretold of the two laws' starts, written before the run: right, late (the state changed and its numbers with it), or in word only">told ${esc(num(e.told.right))} of ${esc(num(e.told.starts))}${(e.told.late||[]).length?`, ${esc(num(e.told.late.length))} late`:''}</small>`:''}</td></tr>`}).join('');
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
    return `<div class=map-waits id=mapWaits title="what the fleet's zone work waits on now, read at the focus's last step${w.at?` (${esc(clockText(w.at))})`:''}: a search buys every run it can at once, and what is left is the wait for those runs and their probes"><b>waits on</b> ${say(w.words)}</div>`}
  function asideBlock(d){const rows=(d&&d.focus&&d.focus.aside)||[];if(!rows.length)return '';
    return `<div class=map-aside id=mapAside><b>beside it</b> ${rows.map(a=>`<span class=map-aside-zone>${lawLink(a.law,a.of,a.label,a.origin)} <span class=muted>${placeText(a)}${esc(a.search_words||'')}</span></span>`).join(' ')}</div>`}
  function needsLine(c,z){
    const n=c.needs||[], at=(z&&z.needs_at)||{};
    if(!n.length)return '';
    const open=n.filter(x=>!x.done).length;
    return `<div class="map-needs${open?'':' good'}" title="what the zone worker waits for before it maps this law: every line must hold">${open?`to map it, ${esc(num(open))} of ${esc(num(n.length))} still to come:`:'every condition holds: it is being mapped'} ${n.map(x=>`<span class="${x.done?'good':'muted'}">${x.done?'\u2713':'\u2717'} ${esc(x.what)}: ${say(x.said)}${x.done&&at[x.what]?` (since ${esc(clockText(at[x.what]))})`:''}</span>`).join(' \u00b7 ')}</div>`}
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
    const sideOf=r=>r.role==='Dex laws'?'confirming':r.role==='class'?'classing':r.role==='zone'||r.role==='zone seeds'?(brought?'confirming':'scouting'):r.role==='blind'?'scouting':r.role==='the N-push'||r.role==='depth'?'pushing':r.role==='hand fed'?'controls':'other';
    const SIDE_WORDS={confirming:'confirming what the dex brought',classing:'classing: each law read again at N=16,384 on one seed',scouting:'scouting: new laws and new zones',pushing:'pushing: the push list\u2019s laws to the N limit',controls:'hand fed: laws of known answer read at every size',other:'other campaigns'};
    const SIDES=['confirming','classing','scouting','pushing','controls','other'], byName=(a,b)=>String(a.label||a.law).localeCompare(String(b.label||b.law));
    const sides=SIDES.map(k=>[k,laws.filter(r=>sideOf(r)===k).sort(byName)]).filter(([,list])=>list.length);
    const sideLine=`<div class=dex-working-sides>${SIDES.filter(k=>(k!=='classing'&&k!=='other')||laws.some(r=>sideOf(r)===k)).map(k=>{const list=laws.filter(r=>sideOf(r)===k),runs=list.reduce((a,r)=>a+(+r.running||0),0);return `<span class="dex-side dex-side-${k}${runs?'':' idle'}"><b>${esc(num(runs))}</b> ${esc(SIDE_WORDS[k])}</span>`}).join('')}</div>`;
    const byLaw=laws.length?sideLine+`<table class=map-working-laws><colgroup><col class=mw-who><col class=mw-law><col class=mw-what><col class=mw-runs><col class=mw-now><col class=mw-for><col class=mw-progress></colgroup><thead><tr><th>who</th><th>law</th><th>what it is</th><th title="the runs of this law done, of every seed at every size it is planned to read here">its runs</th><th>running now</th><th>running for</th><th>progress</th></tr></thead><tbody>${sides.map(([k,list])=>`<tr class="dex-side-row dex-side-${k}"><td colspan=7>${esc(SIDE_WORDS[k])}</td></tr>`+list.map(r=>`<tr class="map-role dex-side-${k} map-role-${esc(String(r.role).replace(/\s+/g,'-').toLowerCase())}"><td>${esc(r.role)}</td><td>${lawLink(r.law,r.home||r.campaign,r.label)}</td><td class=mw-cut title="${esc(r.part||'')}">${partHtml(r.part,r.terms)}</td><td>${esc(num(r.done||0))} of ${esc(num(r.planned||0))}${r.queued?` <span class=muted>(${esc(num(r.queued))} queued)</span>`:''}</td><td class=mw-cut title="${esc((r.now||[]).map(x=>`N=${num(x.n)}, seed${x.seeds.length===1?'':'s'} ${x.seeds.join(', ')}`).join('; '))}">${(r.now||[]).map(x=>`N=${esc(num(x.n))}, seed${x.seeds.length===1?'':'s'} ${esc(x.seeds.join(', '))}`).join('; ')}</td><td>${since(r.started_utc,r.seconds)}</td><td>${lawBar(r)} <span class=muted>${esc(Math.round(100*(+r.progress||0)))}%</span></td></tr>`).join('')).join('')}</tbody></table>`:'';
    const each=`<table class=map-working><thead><tr><th>who</th><th>law</th><th>what it is</th><th>N</th><th>seed</th><th>running for</th><th title="the median time of one seed at this size over the last ${esc(num((z.typical||{}).hours||6))} hours: the zone's own runs where it has them, else the fleet's">typical</th><th></th></tr></thead><tbody>${rows.map(r=>`<tr class="map-role map-role-${esc(String(r.role).replace(/\s+/g,'-').toLowerCase())}"><td>${esc(r.role)}</td><td>${lawLink(r.law,r.home||r.campaign,r.label)}</td><td>${partHtml(r.part,r.terms)}</td><td>${esc(num(r.n))}</td><td>${esc(r.seed)}</td><td>${since(r.started_utc,r.seconds)}</td><td>${r.typical!=null?esc(forText(r.typical)):'<span class=muted>not timed yet</span>'}</td><td>${runBar(r)}</td></tr>`).join('')}</tbody></table>`;
    return byLaw?`${byLaw}<details class=map-working-each><summary>each run under way (${esc(num(rows.length))})</summary>${each}</details>`:each}
  const VERDICT_CLASS={confirmed:'good',denied:'bad',unmatched:'muted',carried:'muted',read:'good'};
  const VERDICT_WORD={carried:'trusted as recorded, not run here',confirmed:'run here, confirmed by recorded counters',read:'read here, its record unverified prior and kept beside'};
  function termChip(term){const g=window.GSD_TERMS;if(!g||!term||!term.op)return '';const ps=Object.entries(term.params||{}).map(([k,v])=>`${k}=${v}`).join(', ');return g.chip(term,{compact:true})+(ps?`<span class="muted dex-term-param">${esc(ps)}</span>`:'')}
  function termOfName(name){const m=/^([a-z_]+)((?: [a-z]+=[^ ,]+)*)$/.exec(String(name||'').trim());if(!m)return null;const params={};m[2].trim().split(' ').filter(Boolean).forEach(kv=>{const [k,v]=kv.split('=');params[k]=isFinite(+v)?+v:v});return {op:m[1],params}}
  function partHtml(part,terms){let out=esc(part||'');
    if(Array.isArray(terms)&&terms.length)out=out.replace(/term (\d+)/g,(m,i)=>terms[+i-1]?`${m} ${termChip(terms[+i-1])}`:m);
    return out.replace(/^([a-z_]+(?: [a-z]+=[^ ,]+)*) off,/,(m,name)=>{const t=termOfName(name);return t?`${termChip(t)} off,`:m})}
  function termSetHtml(set){const terms=String(set||'').split(', ').map(termOfName).filter(Boolean);return terms.length?`<span class=dex-term-set>${terms.map(termChip).join('')}</span>`:esc(set)}
  function termSetsCell(c){const sets=c.term_sets||[],shown=sets.slice(0,2),more=sets.slice(2);return `<td class=dex-term-sets><b>${esc(num(c.families))}</b>${shown.map(s=>`<div>${termSetHtml(s)}</div>`).join('')}${more.length?`<details class=dex-class-folded id="dexTerms${esc(c.number)}"><summary>and ${esc(num(more.length))} more</summary>${more.map(s=>`<div>${termSetHtml(s)}</div>`).join('')}</details>`:''}</td>`}
  function hoursText(s){return SYS.duration(s,'dex-hours')}
  function chips(counts,order){return order.filter(k=>+counts[k]).map(k=>`<span class="dex-chip ${VERDICT_CLASS[k]||''}">${esc(num(counts[k]))} ${esc(VERDICT_WORD[k]||k)}</span>`).join('')}
  function phaseLeft(ph){return (ph.by_n||[]).reduce((a,r)=>a+(+r.left_seconds||0),0)}
  function phaseShare(ph){return ph.of?Math.min(1,(+ph.done||0)/+ph.of):(ph.finished?1:0)}
  const PHASE_TITLE={read:'import: every law and zone of the dex taken into this folder, and how: as recorded (trusted, not run here), one reading a zone, or every law run again',verify:'re-run: the laws run here again and compared with the dex chain by chain: confirmed by recorded counters, denied, or unmatched; a law trusted as recorded is not run',class:'classify: each law classed by the condition of its eight starts at N=4,096, then read again at N=16,384 on the seeds the design asks: a class is the words that hold at both sizes; a class that keeps a lattice is parked',zone:'bounds: each candidate zone searched: the zones the dex recorded first, from their recorded edges, then the rest in the order of their classes',push:'the central law of each mapped zone pushed to its size: one law at a time, beside the zone search'};
  function stripNote(s,d){
    if(s.kind==='list'){const to=Object.entries(s.read_to||{}).filter(([,c])=>+c).map(([n,c])=>`${esc(num(c))} at N=${esc(num(n))}`);return `${to.length?`laws read so far: ${to.join(', ')}`:'none read yet'}${+s.ended?`; ${esc(num(s.ended))} ended below N=65,536`:''}; they run on the workers the dex leaves free`}
    if(s.kind==='phase'){const ph=((d&&d.sync&&d.sync.timeline)||[]).find(p=>p.key===s.key);return ph?phaseWords(ph):''}
    if(s.kind==='central')return `${esc(num(s.held!=null?s.held:(s.done||0)))} of ${esc(num(s.of||0))} central laws hold it${(s.sizes||[]).length?` at N=${s.sizes.map(n=>esc(num(n))).join(', ')}`:''}${s.seeds?` on ${esc(num(s.seeds))} seeds`:''} · ${esc(num(s.owed||0))} seed readings owed${+s.under_way?`, <b class=live>${esc(num(s.under_way))}</b> under way`:''}${+s.waits?`, ${esc(num(s.waits))} sizes waiting for the law's own seeds`:''}${+s.pushed?` (${esc(num(s.pushed))} laws put on the push list for them)`:''}${+s.settled?` · <span id=healSettled title="${esc((s.cannot||[]).map(c=>`${String(c.law||'').slice(0,12)} N=${num(c.n)}${c.seed!=null?` seed ${c.seed}`:''}: ${c.why}`).join('\n'))}">${esc(num(s.settled))} settled with a reading that cannot be made</span>`:''}`;
    return ''}
  const DAY=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  function dayClock(utc){const t=new Date(utc);if(Number.isNaN(t.getTime()))return '';const ahead=t-Date.now(),today=t.toDateString()===new Date().toDateString();if(ahead>2*3600000)t.setMinutes(10*Math.round(t.getMinutes()/10),0,0);return `${today?'':`${DAY[t.getDay()]}${ahead>6*86400000?` ${t.getDate()}.${t.getMonth()+1}.`:''} `}${clockText(t)}`}
  const spanText=s=>SYS.duration(s,'long');
  function turnLine(t){
    if(!t||!(t.sizes||[]).length)return '';
    const size=s=>{const n=`N=${esc(num(s.n))}`,about=s.ends_utc&&+s.seeds_left?`${s.guessed?'~':''}${esc(dayClock(s.ends_utc))}`:'';
      const tip=[s.expected_seconds?`expected when it opened: ${spanText(s.expected_seconds)}`:'',s.took_seconds!=null?`it took ${spanText(s.took_seconds)}`:'',+s.seeds_left?`${num(s.seeds_left)} seeds left`:'',s.guessed?'its time is estimated: too few of its seeds have run here to time it':''].filter(Boolean).join('; ');
      const said=s.state==='done'?`<span class=good>\u2713</span>${s.took_seconds!=null?` ${esc(spanText(s.took_seconds))}`:''}`:s.state==='now'?`<b>${esc(num(s.laws))} of ${esc(num(s.of))}</b> laws${about?`, done ${s.guessed?'':'about '}${about}`:''}${t.by==='its comparison with the dex'?`, ${esc(num(t.held))} being compared with the dex`:''}`:`<span class=muted>${about||'\u2014'}</span>`;
      return `<span class="dex-size dex-size-${s.state}" title="${esc(tip)}">${n} ${said}</span>`};
    return `<div class=dex-turn id=dexTurn title="${esc(t.words||'')}">${t.sizes.map(size).join('<span class=muted> \u00b7 </span>')}</div>${warnLine(t)}`}
  function warnLine(t){
    const now=(t.sizes||[]).find(s=>s.state==='now')||{},late=now.late,q=t.quiet,out=[];
    if(late)out.push(`N=${esc(num(now.n))} is taking ${esc(late.times)} times as long as expected: ${esc(spanText(late.takes_seconds))} instead of ${esc(spanText(late.expected_seconds))}`);
    if(q)out.push(`no seed has ended for ${esc(spanText(q.seconds))}${+q.usual_seconds?`, one usually takes ${esc(spanText(q.usual_seconds))}`:''}; ${+q.running?`${esc(num(q.running))} are running`:'none is running'}`);
    return out.length?`<div class="dex-turn-warn warn" id=dexTurnWarn>${out.join('<br>')}</div>`:''}
  function etaLine(e){
    if(!e||!(e.dex_ends_utc||e.list_ends_utc))return '';
    const left=s=>`${esc(hoursText(+s/Math.max(1,+e.workers||1)))} left`,guessed=(e.guessed||[]).map(num).join(', ');
    const parts=[e.dex_ends_utc?`the dex done about <b>${esc(dayClock(e.dex_ends_utc))}</b> (${left(e.dex_seconds)})`:'',e.list_ends_utc?`${e.dex_ends_utc?'the listed laws after it':'the listed laws done'} about <b>${esc(dayClock(e.list_ends_utc))}</b>`:''].filter(Boolean);
    return `<div class=dex-eta id=dexEta title="${esc(e.words||'')}">${parts.join(', ')} <span class=muted>on ${esc(num(e.workers))} workers${guessed?`; N=${esc(guessed)} still estimated, not timed here yet`:''}</span></div>`}
  function soFarLine(s,of){
    if(!s||!+s.laws)return '';
    const sizes=Object.keys(s.to||{}).map(Number).sort((a,b)=>b-a),top=sizes[0],bad=(s.differ||[]).length;
    return `<b>${esc(num(s.matching))}</b> laws match the dex so far${top?`, ${esc(num(s.to[top]))} of ${esc(num(of))} through N=${esc(num(top))}`:''}, ${bad?`<b class=bad>${esc(num(bad))} differ</b>: ${s.differ.slice(0,5).map(l=>lawLink(l)).join(', ')}`:'none differ'}`}
  function stripPanel(d){
    const x=d&&d.strip;
    if(!x)return '';
    if(x.error)return `<div class="empty warn">the steps could not be read: ${esc(x.error)}</div>`;
    const steps=x.steps||[],cur=steps.find(s=>s.step===x.current)||null;
    const eta=(d.sync&&d.sync.eta)||{},ends={verify:[eta.dex_ends_utc,eta.dex_seconds],listed:[eta.list_ends_utc,(+eta.dex_seconds||0)+(+eta.list_seconds||0)]};
    const when=s=>{const [utc,left]=ends[s.key]||[];return utc&&s.state!=='done'?`<span class=dex-step-eta title="${esc(eta.words||'')}">done about <b>${esc(dayClock(utc))}</b>, ${esc(hoursText(+left/Math.max(1,+eta.workers||1)))} left</span>`:''};
    const li=(s,i)=>`<li class="dex-step dex-step-${s.state==='done'?'done':s.state==='under way'?'now':'ahead'}${cur&&cur.step===s.step?' current':''}" title="${esc(s.what||'')}"><b>${esc(i+1)} \u00b7 ${esc(s.step)}</b><span class="dex-phase-bar${s.state==='under way'?' live':''}"><span style="width:${pct(s.share)}%"></span></span><span class=dex-step-count>${s.state==='not begun'?'<span class=muted>not begun</span>':ends[s.key]&&ends[s.key][0]&&s.state!=='done'?`${esc((100*(+s.share||0)).toFixed(s.share<0.1?1:0))}% of its work, ${esc(num(s.done||0))} of ${esc(num(s.of||0))} finished`:`${esc(num(s.done||0))} of ${esc(num(s.of||0))}`}</span>${when(s)}</li>`;
    const now=steps.filter(s=>s.state==='under way').map(s=>`<div class=dex-strip-now><b>${esc(s.step)} now</b>: ${stripNote(s,d)}</div>`).join('');
    return `<ol class=dex-strip id=dexStrip>${steps.map(li).join('')}</ol>${turnLine(d.sync&&d.sync.in_turn)}${now||(cur?'':'<div class="dex-strip-now good">every step done</div>')}`}
  const LIST_WORDS=['empty','kept','a line','another','dark','full'], CLASS_WORD={E:'empty',K:'kept',L:'a line',A:'another',D:'dark',F:'full',U:'unsettled'}, CLASSES_SHOWN=20;
  const LIST_SAID={empty:'nothing left',kept:'the lattice it was given',"a line":'a chain or ring',another:'some other graph a probe reads',dark:'a graph no probe reads',full:'at the mean-degree cap'};
  function classStrip(key){return `<span class=dex-conds>${String(key).split('').map((k,i)=>{const name=Object.keys(START_COLOR)[i]||'',w=CLASS_WORD[k]||'unread';return `<i class="dex-cond dex-cond-${esc(w.replace(/\s+/g,'-'))}"${COND_LIT[w]?` style="background:${START_COLOR[name]||'#8b949e'}"`:''} title="${esc(START_NAME[name]||name)} start: ${esc(w)}">${esc(COND_LETTER[w]||'?')}</i>`}).join('')}</span>`}
  function classWords(key){return String(key||'').split('').map((k,i)=>{const name=Object.keys(START_COLOR)[i]||'';return `${START_NAME[name]||name}: ${CLASS_WORD[k]||'unread'}`}).join(', ')}
  function ruleLine(r,plain,on){
    if(!r||!+r.starts)return '<div class=muted id=listRule>the skip rule: no start read at 1,024, 4,096 and 65,536 yet</div>';
    const share=100*(+r.share_wrong||0),held=share<=1;
    const wrong=(r.exceptions||[]).map(x=>`<li>${lawLink(x.law,x.campaign,x.label)} from ${esc(START_NAME[x.start]||x.start)}: ${esc(x.word)} at 4,096, ${esc(x.end)} at 65,536</li>`).join('');
    return `<div id=listRule title="${esc(r.said||'')}"><b>the skip rule</b>, from N=1,024 and 4,096 to 65,536: wrong on <b class="${held?'good':'warn'}">${esc(num(r.wrong))} of ${esc(num(r.starts))}</b> starts (${esc(share.toFixed(1))}%) so far, in ${esc(num(r.laws_wrong))} of ${esc(num(r.laws))} laws; the bar is 1%${+on?`, on the ${esc(num(on))} laws no study had read at 65,536 before`:''}${plain&&+plain.starts?` <span class=muted>\u00b7 without its two checks ${esc(num(plain.wrong))} of ${esc(num(plain.starts))}</span>`:''}</div>${wrong?`<details class=dex-fold id=listWrong><summary>the ${esc(num(r.wrong))} it got wrong</summary><ul>${wrong}</ul></details>`:''}`}
  function behavioursBlock(d){
    const b=d&&d.behaviours;
    if(!b||!b.words)return '';
    const sizes=Object.keys(b.words).map(Number).sort((x,y)=>x-y);
    if(!sizes.length)return `<div class="map-behaviours empty" id=behaviourList>the list of behaviours: ${esc(num(b.laws||0))} laws, none read yet</div>`;
    const head=`<th>N=</th>${sizes.map(n=>`<th>${esc(num(n))}</th>`).join('')}`;
    const words=LIST_WORDS.map(w=>`<tr title="${esc(LIST_SAID[w])}"><td>${esc(w)}</td>${sizes.map(n=>{const c=+(b.words[n]||{})[w]||0;return `<td>${c?esc(num(c)):'<span class=muted>0</span>'}</td>`}).join('')}</tr>`).join('');
    const others=Object.entries(b.other_words||{}), kept=new Map((b.kept||[]).map(k=>[+k.n,k]));
    const same=(b.kept||[]).length?`<tr class=list-kept title="of the starts read at both sizes, the share whose word is the same at 65,536"><td>same at 65,536</td>${sizes.map(n=>{const k=kept.get(n);return `<td>${k?`<b>${esc((100*k.share).toFixed(0))}%</b> <small class=muted>of ${esc(num(k.starts))}</small>`:''}</td>`}).join('')}</tr>`:'';
    const by=new Map();sizes.forEach(n=>(((b.classes||{})[n]||{}).named||[]).forEach(([key,c])=>{if(!by.has(key))by.set(key,{});by.get(key)[n]=c}));
    const last=n=>(((b.classes||{})[n]||{}).laws)||0, rank=[...by.entries()].sort((x,y)=>sizes.slice().reverse().reduce((a,n)=>a||((y[1][n]||0)-(x[1][n]||0)),0));
    const row=([key,c])=>`<tr><td>${classStrip(key)}</td>${sizes.map(n=>`<td>${c[n]?esc(num(c[n])):'<span class=muted>0</span>'}</td>`).join('')}</tr>`;
    const table=rows=>`<table class="dex-groups list-classes"><thead><tr>${head.replace('N=','eight starts, N=')}</tr></thead><tbody>${rows.map(row).join('')}</tbody></table>`;
    const total=`<tr class=muted><td>classes</td>${sizes.map(n=>`<td>${esc(num((((b.classes||{})[n]||{}).classes)||0))} <small>in ${esc(num(last(n)))} laws</small></td>`).join('')}</tr>`;
    return `<div class=map-behaviours id=behaviourList><div><b>the list of behaviours</b> <span class=muted>${esc(num(b.laws))} laws${(b.parts||[]).length>1?` (${b.parts.map(x=>`${esc(x.part)} ${esc(num(x.laws))}`).join(', ')})`:''}, what each start became by size; ${others.length?`<b class=warn>${others.map(([w,c])=>`${esc(w)} ${esc(num(c))}`).join(', ')}: not on the list</b>`:'no start did anything else'}</span></div>`
      +`<table class="dex-groups list-words"><thead><tr>${head}</tr></thead><tbody>${words}${same}${total}</tbody></table>${ruleLine(b.main,b.plain,(b.parts||[]).length>1?b.judged_on:0)}`
      +`${rank.length?`<details class=dex-fold id=listClasses><summary>the ${esc(num(rank.length))} classes, the most common at the largest size first</summary>${table(rank.slice(0,CLASSES_SHOWN))}${rank.length>CLASSES_SHOWN?`<details class=dex-fold id=listClassesMore><summary>and ${esc(num(rank.length-CLASSES_SHOWN))} rarer</summary>${table(rank.slice(CLASSES_SHOWN))}</details>`:''}</details>`:''}</div>`}
  function pct(share){return Math.floor(100*Math.max(0,Math.min(1,+share||0)))}
  function phaseEnds(p){return p.state!=='under way'||p.left_seconds==null?'':clockText(new Date(Date.now()-offsetMs+1000*(+p.left_seconds)))}
  function eachDex(p){const x=p.dexes||[];return x.length>1?`<div class=dex-phase-each>${x.map(e=>`<span class="dex-each dex-each-${esc(String(e.state).replace(/\s+/g,'-'))}"><code>${esc(e.bundle)}</code> ${esc(e.mode||'')}: ${esc(num(e.judged||0))} of ${esc(num(e.laws||0))} judged${e.ended_utc?`, done ${esc(clockText(e.ended_utc))}`:e.state==='under way'?', under way':''}</span>`).join(' \u00b7 ')}</div>`:''}
  function phaseNote(p){return phaseWords(p)+((p.key==='read'||p.key==='verify')?eachDex(p):'')}
  function phaseWords(p){
    if(p.key==='read')return p.state==='not begun'?'':`${p.mode?`${esc(p.mode)}: `:''}${esc(num(p.carried||0))} trusted as recorded, ${esc(num(p.run_here||0))} to run here${+p.cannot?`, <b class=warn>${esc(num(p.cannot))} cannot run here</b>`:''}`;
    if(p.key==='verify'&&p.so_far)return [soFarLine(p.so_far,p.of),+p.denied?`<b class=bad>${esc(num(p.denied))} denied</b>`:'',+p.running?`<b class=live>${esc(num(p.running))}</b> running`:''].filter(Boolean).join(' \u00b7 ');
    if(p.key==='verify')return `${esc(num(p.confirmed||0))} confirmed by recorded counters${+p.read?`, ${esc(num(p.read))} read here beside an unverified prior record`:''}${+p.denied?`, <b class=bad>${esc(num(p.denied))} denied</b>`:''}${+p.unmatched?`, ${esc(num(p.unmatched))} unmatched`:''} · ${esc(num(p.trusted||0))} trusted, not run here${+p.running?` · <b class=live>${esc(num(p.running))}</b> running`:''}${+p.by_record?` · ${esc(num(p.by_record))} seeds priced from the dex's own timings`:''}${+p.again?` · ${esc(num(p.again))} zones being read again`:''}`;
    if(p.key==='class')return (p.steps||[]).map((x,i)=>`N=${esc(num(x.n))}${x.seeds?` on ${esc(num(x.seeds))} seed${+x.seeds===1?'':'s'}`:''}: ${i&&!x.chosen&&!+x.of?(p.state==='not begun'?'its laws chosen once the verify ends':'its laws being chosen'):`${esc(num(x.done||0))} of ${esc(num(x.of||0))}${!i&&p.state==='not begun'&&+x.of?' already classed from the readings in':''}`}`).join(' · ');
    if(p.key==='zone')return `dealt with: ${esc(num(p.searched||0))} searched (${esc(num(p.mapped||0))} mapped), ${esc(num(p.passed_over||0))} passed over \u00b7 ${esc(num(p.zones_left||0))} left${p.zones_an_hour?` · ${esc(p.zones_an_hour)} an hour`:''}${(p.searching||[]).length?` · searching now: ${p.searching.map(z=>`zone ${esc(z.zone)} (${esc(num(z.place))}${['th','st','nd','rd'][(+z.place%100>10&&+z.place%100<14)?0:Math.min(+z.place%10,4)%4]||'th'} of ${esc(num(z.of))} in the order)`).join(', ')}`:''}${p.in_no_zone&&+p.in_no_zone.laws?` · <span title="${esc(p.in_no_zone.words||'')}">${esc(num(p.in_no_zone.laws))} law${+p.in_no_zone.laws===1?'':'s'} in no zone: ${(p.in_no_zone.listed||[]).map(x=>`<code>${esc(x)}</code>`).join(', ')}</span>`:''}`;
    if(p.key==='push')return `${esc(num(p.done||0))} of ${esc(num(p.of||0))} central laws pushed${(p.to||[]).length?` to N=${p.to.map(n=>esc(num(n))).join(', ')}`:''}${+p.on_the_list?` · ${esc(num(p.on_the_list))} on the push list`:''}${p.state!=='done'?' · more as zones are mapped':''}`;
    return ''}
  function phasesTable(t,current,host){
    const rows=t.map((p,i)=>`<tr class="dex-phase dex-phase-${esc(p.key)} ${p.state==='done'?'done':p.state==='under way'?'now':'ahead'}${current&&current.key===p.key?' current':''}" title="${esc(PHASE_TITLE[p.key]||'')}"><td class=dex-phase-name><b>${esc(i+1)} · ${esc(p.name)}</b>${p.what?`<div class=dex-phase-what>${esc(p.what)}</div>`:''}</td><td class=dex-phase-bar-cell><span class="dex-phase-bar${p.state==='under way'?' live':''}"><span style="width:${pct(p.share)}%"></span></span>${p.state==='not begun'?'<b class=muted>-</b>':`<b>${esc(pct(p.share))}%</b>`}</td><td>${p.state==='not begun'?'<span class=muted>not begun</span>':`${esc(num(p.done||0))} of ${esc(num(p.of||0))}${p.unit?` <span class=muted>${esc(p.unit)}</span>`:''}`}</td><td>${p.elapsed_seconds==null?'<span class=muted>not begun</span>':`${esc(longText(p.elapsed_seconds))}${p.state==='done'?'':' so far'}`}</td><td>${p.state==='done'?'<span class=good>done</span>':p.state==='not begun'?'':p.left_seconds==null?'<span class=muted>no pace yet</span>':`${p.rough?'~':''}about ${esc(longText(p.left_seconds))}`}</td><td>${esc(phaseEnds(p))}</td><td class="muted dex-phase-note">${phaseNote(p)}</td></tr>`).join('');
    return `<table class=dex-phases id=dexPhases><colgroup><col class=dex-col-name><col class=dex-col-bar><col class=dex-col-count><col class=dex-col-time><col class=dex-col-left><col class=dex-col-ends><col></colgroup><thead><tr><th>phase</th><th>its own share</th><th>done</th><th title="from its start to its end, or to now${host?`; timed on ${esc(host)}, a benchmark of the machine, never science`:''}">time</th><th title="what is left at its pace so far; the verifying runs priced from the dex's own timings over the runs on them now">left</th><th title="now plus what is left, in your time zone">ends about</th><th></th></tr></thead><tbody>${rows}</tbody></table>`}
  function shownPhases(timeline){return (timeline||[]).filter(p=>!(p.key==='read'&&p.state==='done'&&!(+p.elapsed_seconds>=1)))}
  function registerLine(r){
    const reads=(r&&r.reads&&r.reads.length)?r.reads:(r&&r.mode?[r]:[]);
    if(!reads.length)return '';
    const v=r.verified||{},bit=+v['to the bit']||0,within=+v["within the probes' tolerances"]||0,other=+v.otherwise||0,insufficient=+v["insufficient evidence"]||0,read=bit+within+other+insufficient;
    const found=read?` · ${esc(num(read))} zone${read===1?'':'s'} read again here: <span class=good>${esc(num(bit))} with matching counters</span>, ${esc(num(within))} within the probes’ tolerances${other?`, <b class=warn title="a reading that does not match is one more reading of the zone's range, never an error; nothing recorded is rewritten">${esc(num(other))} read otherwise</b>`:''}${insufficient?`, ${esc(num(insufficient))} insufficient evidence`:''}`:'';
    return `<div class="toolbar dex-register" id=dexRegister><span>${reads.length===1?`<b>how the dex was read in: ${esc(reads[0].mode)}</b> <span class=muted title="${esc(reads[0].words||'')}">${esc(reads[0].why||'')}</span>`:`<b>how each dex was read in:</b> ${reads.map(x=>`<span class=dex-read title="${esc(x.words||'')}: ${esc(x.why||'')}"><code>${esc(x.bundle||'')}</code> ${esc(x.mode)}${+x.held?`, ${esc(num(x.held))} held as recorded`:''}${x.progress&&+x.progress.laws?`, ${esc(num(x.progress.judged||0))} of ${esc(num(x.progress.laws))} laws judged`:''}</span>`).join(' \u00b7 ')}`}${found}${+r.verifying?` · <b class=live>${esc(num(r.verifying))}</b> being read again now`:''}</span><button type=button class=gsd-control data-admin-write data-map-do=verify_again title="run one reading of every zone again here, to the size the dex is read to, and compare it with the dex: its recorded execution counters, its dimension within the probes' tolerances; a zone with a law already run here is left alone">verify again: one reading a zone</button></div>`}
  function sizeRows(ph){
    const rows=(ph&&ph.by_n)||[], most=Math.max(1,...rows.map(r=>+r.left_seconds||0));
    if(!rows.length||phaseShare(ph)>=1||!+ph.run_here)return '';
    return `<table class=dex-sync-sizes><caption class=muted>the ${esc(num(ph.run_here))} law${+ph.run_here===1?'':'s'} run here to be compared with the dex, by size; the ${esc(num(ph.carried||0))} trusted as recorded are not run</caption><thead><tr><th>N</th><th title="seeds done of the seeds the laws run here need at this size">seeds</th><th>running</th><th>queued</th><th title="the seeds left at this size times the median time of one seed here; a size not yet timed is priced from the size below, marked ~">time left</th><th></th></tr></thead><tbody>${rows.map(r=>`<tr><td>${esc(num(r.n))}</td><td>${esc(num(r.done))} of ${esc(num(r.seeds))}</td><td>${r.running?`<b class=live>${esc(num(r.running))}</b>`:'<span class=muted>0</span>'}</td><td>${esc(num(r.queued||0))}</td><td>${r.rough?'~':''}${esc(hoursText(r.left_seconds))}</td><td><span class=dex-size-bar><span style="width:${(100*(+r.left_seconds||0)/most).toFixed(1)}%"></span></span></td></tr>`).join('')}</tbody></table>`}
  function checkChips(check){
    const c=check.counts||{},cannot=+check.cannot||0,shown=Object.assign({},c,{unmatched:Math.max(0,(+c.unmatched||0)-cannot)});
    const named=(check.cannot_laws||[]).map(x=>`${SYS.lawName(x.law)}: ${x.why||''}`).join('; ');
    return `${chips(shown,['confirmed','read','denied','unmatched','carried'])}${cannot?`<span class="dex-chip warn" title="${esc(named)}">${esc(num(cannot))} cannot run here</span>`:''}`}
  function matchedTo(check){
    const m=check.matched_to||{},sizes=Object.keys(m).map(Number).sort((a,b)=>a-b);
    return sizes.length?`<div class=muted id=dexMatchedTo title="the largest N at which a law's chains here matched the record's chain for chain, on the same seeds and the same run length; a size the record ran too short is run longer here and has nothing to match">matched up to ${sizes.map(n=>`N=${esc(num(n))}: <b>${esc(num(m[n]))}</b>`).join(', ')} laws</div>`:''}
  function syncCards(check,grouped,recorded,left,card,ledger){
    const parked=ledger&&ledger.by?+ledger.by.parked||0:(grouped&&grouped.parked?+grouped.parked.laws||0:0);
    const offered=ledger&&ledger.zones?+ledger.zones.offered||0:(grouped?+grouped.offered||0:0);
    return `<div class="dex-sync-cards two">${check?card(check,`<div>${checkChips(check)}</div><div class=muted>${esc(hoursText(check.spent_seconds))} of workers' time spent${left>0?`, ${esc(hoursText(left))} left`:''} · ${esc(num(check.run_here||0))} of ${esc(num(check.of))} laws run here, ${esc(num(check.carried||0))} trusted as recorded</div>${matchedTo(check)}`):''}${grouped?card(grouped,`<div><span class="dex-chip good">${esc(num(grouped.zones||0))} candidate zones</span><span class=dex-chip>${esc(num(grouped.classes||0))} classes</span><span class="dex-chip muted">${esc(num(grouped.alone||0))} laws alone</span>${grouped.parked&&grouped.parked.laws?`<span class="dex-chip warn" title="a class that keeps a lattice, or of which no start reads: no zone drawn, no search, no central law, no push; counted as the zoning counts them, a central law or one that cannot run here under its own word">${esc(num(parked))} laws parked in ${esc(num(grouped.parked.classes||0))} classes</span><span class="dex-chip good">${esc(num(offered))} zones offered to the search</span>`:''}${grouped.unread?`<span class="dex-chip warn" title="stopped by a rule below N=4,096: no reading there to group it by">${esc(num(grouped.unread))} stopped below 4,096</span>`:''}${grouped.awaiting_probes?`<span class="dex-chip muted" title="a law is read only once the probes of every seed have ended: a reading taken from the seeds read so far is not its reading">${esc(num(grouped.awaiting_probes))} wait for their probes</span>`:''}${grouped.as_recorded?`<span class="dex-chip muted" title="taken as the dex recorded them: not run here">${esc(num(grouped.as_recorded))} as the dex recorded them</span>`:''}${grouped.differs?`<span class="dex-chip bad" title="every number of every start compared; beyond the probes' tolerance is what the instrument can tell apart">${esc(num(grouped.differs))} read otherwise than the dex recorded${grouped.differs_beyond!=null?`, ${esc(num(grouped.differs_beyond))} beyond the probes’ tolerance`:''}</span>`:''}</div><div class=muted>no run needed: read from ${recorded&&!grouped.compared?'what the dex recorded':'what the check measured'}${grouped.compared?`; ${esc(num(grouped.compared))} compared with the readings the dex recorded`:''}</div>`):''}</div>`}
  function syncPanel(d){
    const y=d&&d.sync;
    if(!y)return d&&d.behaviours?'<div class=empty>no dex read in yet: put the dex into the import folder below, and every law of it runs again here beside the list</div>':'<div class=empty>no dex read in: nothing to sync; put a dex in the import folder below</div>';
    if(y.error)return `<div class="empty warn">the sync could not be read: ${esc(y.error)}</div>`;
    const ph=y.phases||[],[check,grouped]=ph,recorded=((y.register&&y.register.reads)||(y.register&&y.register.mode?[y.register]:[])).some(x=>x.mode==='as recorded'||x.mode==='one reading a zone');
    const left=phaseLeft(check||{}), ledger=d.focus&&d.focus.zoning;
    const card=(p,body)=>`<div class="dex-sync-card dex-card-${esc(p.key)}${phaseShare(p)>=1?' full':''}"><div class=dex-sync-card-head><b>${esc(p.title)}</b></div><div class=dex-sync-count><b>${esc(num(p.done||0))}</b> of ${esc(num(p.of||0))}</div>${body}</div>`;
    const tl=shownPhases(y.timeline), current=tl.find(p=>p.state!=='done')||null;
    const head=tl.length?`<details class=dex-fold id=dexPhasesFold${phasesOpen?' open':''}><summary title="each step from the import to the push, with its own share, time, what is left and what it is doing">each step in detail</summary>${phasesTable(tl,current,y.host)}</details>`:'<div class=dex-sync-head><span class=dex-sync-words>the dex is being read in: its phases arrive with the next pass</span></div>';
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
  const COND_LETTER={full:'F',empty:'e',kept:'K','a line':'L',another:'A',dark:'\u00b7',refused:'R'};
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
      return `<tr class="dex-class${parked?' dex-class-parked':''}" data-key="${esc(k.name)}"><td><b>${esc(k.name)}</b></td><td>${esc(k.said||'')}${words.length?`<div class=muted title="the class by the words of the scheme in force: what parks it">${esc(words.join('; '))}</div>`:''}</td><td>${(mine.find(z=>z.starts)||{}).starts?conditionStrip(mine.find(z=>z.starts).starts):''}</td><td>${esc(num(k.laws||0))}</td><td>${esc(num(k.term_sets||0))}</td><td>${parked?`<span class="dex-chip warn" title="${esc(mine[0].parked||'')}">parked</span>`:`<span class="dex-chip ${done>=open.length&&open.length?'good':'muted'}">${esc(num(done))} of ${esc(num(open.length))} zone${open.length===1?'':'s'} searched</span>`}</td><td class=dex-zone-members><details class=dex-class-folded id="dexClass-${esc(k.name)}"${classOpen[k.name]?' open':''}><summary>${esc(num(mine.length))} zone${mine.length===1?'':'s'}: ${esc(mine.map(z=>z.number).join(', '))}</summary>${laws.map(l=>lawLink(l,g.campaign,codes[l])).join(' ')}</details></td></tr>`};
    const loose=((fnd.unsettled||{}).zones||[]).length;
    return `<table class="dex-groups dex-classes" id=dexClasses><thead><tr><th>class</th><th title="the outcomes its zones' starts reach, whichever start; under it the scheme's words for its zones">what its starts reach</th><th title="one law's eight starts, each start's condition at the largest size">its starts</th><th>laws</th><th title="the term sets its laws come from">term sets</th><th>here</th><th>its zones and laws</th></tr></thead><tbody>${list.map(row).join('')}</tbody></table>${loose?`<div class=muted>${esc(num(loose))} zone${loose===1?'':'s'} whose starts have not settled: in no class yet</div>`:''}`}
  function classRows(g){
    const classes=(g.classes||[]).filter(c=>c.name);
    if(!classes.length)return '';
    const zonesOf=c=>(g.zones||[]).filter(z=>z.class===c.number);
    const row=c=>{const mine=zonesOf(c),codes=Object.assign({},...mine.map(z=>z.codes||{})),show=c.show||(c.of?{law:c.of,code:c.code,why:''}:null),laws=(show&&show.order?show.order:mine.flatMap(z=>z.laws)).map(l=>[l,codes[l]]),done=mine.filter(z=>z.status==='searched').length,open=(c.offered||[]).length;
      return `<tr class="dex-class${c.parked?' dex-class-parked':''}"><td>${esc(c.number)}</td><td><b>${esc(c.name)}</b><div class=muted>${esc(c.role_words||'')}</div></td><td>${conditionStrip(c.starts)}</td><td>${esc(num(c.laws))}</td>${termSetsCell(c)}<td>${c.parked?`<span class="dex-chip warn" title="${esc(c.parked)}">parked</span>`:`<span class="dex-chip ${done>=open&&open?'good':'muted'}">${esc(num(done))} of ${esc(num(open))} zone${open===1?'':'s'} searched</span>`}${c.moves?` <span class=muted title="laws of this class that move a lattice they keep: thinned or rewired, still read as itself">${esc(num(c.moves))} move it</span>`:''}</td><td class=dex-zone-members>${show?`<b>${lawLink(show.law,g.campaign,show.code)}</b> <span class=muted title="the law this row opens on: the centre a search stood on, then the law read to the largest size, then the best score">to show${show.why?`: ${say(show.why)}`:''}</span> \u00b7 `:''}<details class=dex-class-folded id="dexClass${esc(c.number)}"${classOpen[c.number]?' open':''}><summary>its ${esc(num(laws.length))} law${laws.length===1?'':'s'}</summary>${laws.map(([l,code])=>lawLink(l,g.campaign,code)).join(' ')}</details></td></tr>`};
    return `<table class="dex-groups dex-classes"><thead><tr><th>class</th><th>what its laws do</th><th title="one law's eight starts, each start's condition at the largest size">its starts</th><th>laws</th><th title="the term sets its laws come from">term sets</th><th>here</th><th>its laws</th></tr></thead><tbody>${classes.map(row).join('')}</tbody></table>`}
  function groupsParts(d){
    const g=d&&d.groups, none={head:'',table:'',tell:'',legend:'',differs:''};
    if(!g)return Object.assign(none,{table:'<div class=empty>the dex’s laws are grouped as they are run again: nothing grouped yet</div>'});
    if(g.error)return Object.assign(none,{table:`<div class="empty warn">the grouping could not be read: ${esc(g.error)}</div>`});
    const all=g.zones||[],resting=all.filter(z=>z.status==='parked'),zones=all.filter(z=>z.status!=='parked'),n=zones.length,searched=+g.searched||0,many=zones.filter(z=>z.laws.length>1);
    const parkedLaws=resting.reduce((a,z)=>a+z.laws.length,0),parkedClasses=(g.classes||[]).filter(c=>c.parked).length;
    const zoningNow=d.focus&&d.focus.zoning, ledger=(zoningNow&&zoningNow.zones)||null, over=ledger?+ledger.passed_over||0:0, toSearch=n-over;
    const offeredN=ledger?+ledger.offered||0:n, searchedN=ledger?+ledger.searched||0:searched, leftN=ledger?+ledger.left||0:Math.max(0,toSearch-searched), parkedN=zoningNow&&zoningNow.by?+zoningNow.by.parked||0:parkedLaws;
    const nowZones=(zoningNow&&zoningNow.now)||[];
    const head=`<div class=dex-groups-head><b>${esc(num(searchedN+over))} of ${esc(num(offeredN))}</b> class ranges dealt with: ${esc(num(searchedN))} searched${ledger&&ledger.mapped!=null?` (${esc(num(ledger.mapped))} mapped)`:''}, ${esc(num(over))} passed over, ${esc(num(leftN))} left${nowZones.length?` \u00b7 searching now: ${nowZones.map(z=>`zone ${esc(z.zone)} (${esc(num(z.place))} of ${esc(num(z.of))})`).join(', ')}`:(g.searching?` \u00b7 searching zone ${esc(g.searching)} now`:'')} \u00b7 ${esc(num(g.laws||0))} laws in ${esc(num(g.families||0))} term sets, ${esc(num(many.length))} class ranges of more than one law holding ${esc(num(many.reduce((a,z)=>a+z.laws.length,0)))}, ${esc(num(g.alone||0))} laws alone, ${esc(num((g.classes||[]).length))} classes over all term sets${resting.length?` \u00b7 <b>${esc(num(parkedN))}</b> laws parked in ${esc(num(parkedClasses))} classes: no zone, no search, no push`:''}</div>`;
    const zoning=zoningNow, paper=d.focus&&d.focus.paper;
    const LAW_WORD={parked:'parked',mapped:'in mapped zones',alone:'alone','on paper':'on paper','passed over':'passed over','cannot run here':'cannot run here',left:'in zones left','not read':'not read yet',central:'central laws the dex recorded'};
    const lawsLine=zoning&&zoning.by?Object.keys(LAW_WORD).filter(k=>+zoning.by[k]).map(k=>`${esc(num(zoning.by[k]))} ${esc(LAW_WORD[k])}`).join(', '):'';
    const zoningLine=zoning?`<div class="dex-zoning${zoning.done?' good':''}" id=dexZoning title="done is when every law of the dex is parked, in a zone searched and mapped, alone (its zone searched, no zone stood), or written on paper; ${esc(Object.entries(zoning.words||{}).map(([k,v])=>`${k}: ${v}`).join('; '))}"><b>${zoning.done?'the zoning is done':'the zoning'}</b> · laws, ${esc(num(zoning.laws||0))} in all: ${lawsLine}${zoning.zones?` · zones, ${esc(num((+zoning.zones.searched||0)+(+zoning.zones.passed_over||0)))} of ${esc(num(zoning.zones.offered||0))} dealt with: ${esc(num(zoning.zones.searched))} searched (${esc(num(zoning.zones.mapped))} mapped), ${esc(num(zoning.zones.passed_over||0))} passed over, ${esc(num(zoning.zones.left||0))} left${zoning.zones_an_hour?`, ${esc(zoning.zones_an_hour)} an hour`:''}${zoning.hours_left!=null&&!zoning.done?`, about ${esc(longText(3600*(+zoning.hours_left)))} left`:''}`:''}</div>`:'';
    const paperLine=paper&&paper.said?`<div class="muted dex-paper" id=dexPaper title="at zero temperature a lattice start is untouched exactly where every single move raises the energy; read from the law alone, with no run, and kept beside what the run did">${say(paper.said)}${paper.differ?` \u00b7 <b class=warn>${esc(num(paper.differ))} differ</b>: ${esc((paper.paper_only||[]).concat(paper.run_only||[]).slice(0,6).map(x=>x.join(' ')).join(', '))}`:''}${paper.owed?` \u00b7 ${esc(num(paper.owed))} laws still to read on paper`:''}</div>`:'';
    const scheme=g.scheme?`<details class=dex-scheme id=dexScheme${schemeOpen?' open':''}><summary>read by scheme <b>${esc(g.scheme.name)}</b>${g.steadied?` \u00b7 ${esc(num(g.steadied))} laws on a threshold classed as recorded`:''}</summary><div class=muted>${esc(g.scheme.said||'')}</div><ul>${Object.entries(g.scheme.parts||{}).map(([kind,part])=>`<li><b>${esc(kind)}</b> ${esc(part.name)}: ${say(part.said)}</li>`).join('')}</ul></details>`:'';
    const differsN=foldCount(d,'differs',g.differs);
    const differs=differsN?`<details class=map-dex-laws id=mapDexDiffers${!folded(d,'differs')||differsOpen?' open':''}><summary class=warn>${esc(num(differsN))} laws read otherwise here than the dex recorded</summary>${waiting(d,'differs')?foldNote(d,'differs'):`<table class=map-dex-check><thead><tr><th>law</th><th>where the readings differ</th></tr></thead><tbody>${(g.differs||[]).map(x=>`<tr><td>${lawLink(x.law,g.campaign,x.code)}</td><td>${x.where.map(w=>`${esc(w.start)} ${esc(w.what)}: recorded ${esc(w.recorded==null?'nothing':w.recorded)}, read ${esc(w.read==null?'nothing':w.read)}`).join('; ')}</td></tr>`).join('')}</tbody></table>`}</details>`:'';
    const row=z=>`<tr class="dex-zone-${esc(z.status)}"><td>${esc(z.number)}</td><td class=dex-light-cell>${spectrum(z.strip)}<div class=dex-bar-line>${barcode(z.bar,g.ladder)}</div>${z.starts?`<div class=dex-bar-line>${conditionStrip(z.starts)}</div>`:''}</td><td>${esc(num(z.laws.length))}</td><td title="alike laws over all term sets share a class">${esc(z.class)}${z.name?` <small class=muted>${esc(z.name)}</small>`:''}</td><td class="muted breakable">${esc((z.terms||[]).join(', '))}, ${esc(z.dynamics||'')}</td><td>${z.best?esc(z.best):'<span class=muted>-</span>'}${z.made?` <small class=muted title="the second score, what a law makes or changes: the most among this zone's laws, of 26">\u00b7 makes ${esc(z.made)}</small>`:''}</td><td><span class="dex-chip ${z.status==='searched'?'good':z.status==='searching'?'live':'muted'}">${esc(STATUS_WORD[z.status]||z.status)}${z.region?` as ${esc(z.region)}`:''}</span></td><td class=dex-zone-members>${z.status==='searched'?`${z.central&&z.central.law?`<b>${lawLink(z.central.law,z.central.of,z.central.label)}</b> <span class=muted>its central law</span> \u00b7 `:''}<details class=dex-zone-folded id="dexFolded${esc(z.number)}"${foldedOpen[z.number]?' open':''}><summary>${esc(num(z.laws.length))} law${z.laws.length===1?'':'s'} folded into ${esc(z.region||'the zone')}${z.alike!=null?`, ${esc(num(z.alike))} read alike to its centre`:''}</summary>${z.laws.map(l=>lawLink(l,g.campaign,(z.codes||{})[l])).join(' ')}</details>`:`${shownFirst(z).slice(0,6).map((l,i)=>i===0&&z.show&&z.laws.length>1?`<b title="${esc(z.show.why||'')}">${lawLink(l,g.campaign,(z.codes||{})[l])}</b>`:lawLink(l,g.campaign,(z.codes||{})[l])).join(' ')}${z.laws.length>6?` <span class=muted>and ${esc(num(z.laws.length-6))} more</span>`:''}`}</td></tr>`;
    const table=rows=>`<table class=dex-groups><thead><tr><th>zone</th><th title="each start's four probes: their trend over the three highest sizes and the level at the largest">its light, by probe and by size</th><th>laws</th><th>class</th><th>its terms</th><th title="the best score the dex gives one of its laws">best</th><th>here</th><th>its laws</th></tr></thead><tbody>${rows.map(row).join('')}</tbody></table>`;
    const alone=zones.filter(z=>z.laws.length===1);
    const classes=waiting(d,'classes')&&!((g.found||{}).classes||[]).length?foldNote(d,'classes'):classTable(g);
    const second=g.second, scouts=d.focus&&d.focus.scouts, hits=(d.focus&&d.focus.hits)||[], uni=d.focus&&d.focus.universality;
    const unsettled=foldCount(d,'unsettled',g.unsettled);
    const secondLine=second&&second.said?`<div class="muted dex-second" id=dexSecond title="a class is only the words that hold at both sizes: a start whose word at the second size is not its word at N=4,096 is unsettled and names nothing; a law not read in time keeps its words of the size below">${say(second.said)}${unsettled?` \u00b7 ${esc(num(unsettled))} laws with a start unsettled`:''}${second.starts_read?` \u00b7 ${esc(num(second.starts_unsettled||0))} of ${esc(num(second.starts_read))} starts change their word`:''}</div>`:'';
    const hitsLine=hits.length?`<div class="dex-hits" id=dexHits title="a law whose empty or random start reads above a line at the largest size it was run to: listed, and pushed one size deeper"><b>${esc(num(hits.length))} lucky hit${hits.length===1?'':'s'}</b>: ${hits.slice(0,8).map(h=>`${esc(h.law?SYS.lawName(h.law):(h.label||''))} (${esc((h.starts||[]).map(s=>`${s.start==='given'?'random':s.start} ${s.d===null||s.d===undefined?'above a line':(+s.d).toFixed(2)}`).join(', '))} at N=${esc(num(h.n))}${h.pushed_to?`, pushed to ${esc(num(h.pushed_to))}`:''})`).join('; ')}${hits.length>8?` and ${esc(num(hits.length-8))} more`:''}</div>`:'';
    const scoutsLine=scouts&&scouts.said?`<div class="muted dex-scouts" id=dexScouts title="a blind law that makes or changes something at N=4,096 is read at N=16,384 on one seed and, if its words hold, pushed to 65,536">${say(scouts.said)}</div>`:'';
    const uniTable=uni&&(uni.classes||[]).length?`<details class=dex-universality id=dexUniversality${universalityOpen?' open':''}><summary>${esc(uni.said||'')}</summary><table class="dex-groups"><thead><tr><th>class</th><th title="each start that reads a dimension: its state and (d_s, d_V, d_w)">what reads a dimension</th><th>central laws</th><th>term sets</th></tr></thead><tbody>${uni.classes.map(c=>`<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.said||'')}</td><td>${(c.laws||[]).map(esc).join(', ')}</td><td>${esc(num((c.term_sets||[]).length))}</td></tr>`).join('')}</tbody></table></details>`:'';
    const fnd=g.found,foundTable=fnd&&foldCount(d,'outcomes',fnd.outcomes)?`<details class=dex-universality id=dexFound${foundOpen?' open':''}><summary title="${esc(Object.values(fnd.rule||{}).join('; '))}">the outcomes the classes are made of, found and not named beforehand: ${esc(fnd.said||'')}</summary>${waiting(d,'outcomes')?foldNote(d,'outcomes'):`<table class="dex-groups"><thead><tr><th>outcome</th><th title="what a start ends as, and (d_s, d_V, d_w) where it reads a dimension">what a start ends as</th><th>readings</th><th>laws</th><th title="how many readings of each start reach it">by start</th></tr></thead><tbody>${(fnd.outcomes||[]).slice().sort((a,b)=>b.readings-a.readings).map(o=>`<tr><td><b>${esc(o.name)}</b></td><td>${esc(o.said||'')}</td><td>${esc(num(o.readings))}</td><td>${esc(num(o.laws))}</td><td class=muted>${Object.entries(o.starts||{}).map(([k,v])=>`${esc(START_NAME[k]||k)} ${esc(num(v))}`).join(', ')}</td></tr>`).join('')}</tbody></table>`}<table class="dex-groups"><thead><tr><th>class</th><th title="the outcomes its zones' settled starts reach, whichever start reaches them">what its zones reach</th><th>zones</th><th>laws</th><th>term sets</th></tr></thead><tbody>${(fnd.classes||[]).map(c=>`<tr><td><b>${esc(c.name)}</b></td><td>${esc(c.said||'')}</td><td>${esc(num((c.zones||[]).length))}</td><td>${esc(num(c.laws))}</td><td>${esc(num(c.term_sets))}</td></tr>`).join('')}</tbody></table></details>`:'';
    const classCount=((g.found&&g.found.classes)||[]).length||(g.classes||[]).filter(c=>c.name).length;
    return {head:head+zoningLine+secondLine+paperLine,
      table:(many.length?table(many):'<div class=empty>no two laws of one term set read alike yet</div>')+(alone.length?`<details class=dex-groups-alone id=dexGroupsAlone${aloneOpen?' open':''}><summary>the ${esc(num(alone.length))} laws alone: each a light with no neighbour read alike</summary>${waiting(d,'alone')?foldNote(d,'alone'):table(alone)}</details>`:''),
      tell:hitsLine+scoutsLine+uniTable+foundTable+scheme+(classes?`<details class="dex-fold dex-grouping-classes" id=dexGroupingClasses${groupingClassesOpen?' open':''}><summary>the grouping’s own classes, by what their starts reach (${esc(num(classCount))})</summary>${classes}</details>`:''),
      legend:spectrumLegend(g.sizes)+barLegend(g.ladder)+conditionLegend(),differs}}
  function rangeText(lo,hi){return lo===hi?esc(Number(lo).toPrecision(4)):`${esc(Number(lo).toPrecision(4))} to ${esc(Number(hi).toPrecision(4))}`}
  function zoneLines(r){return (r.zones||[]).map(z=>{const e=Object.values(z.edges||{}),held=e.filter(x=>x.held).length;
    return `<div class="muted map-zone-edges">its search from ${esc(z.centre?SYS.lawName(z.centre):(z.label||''))}: ${esc(num(held))} of ${esc(num(e.length))} edges held at ${esc(num(z.held_to||16384))}${z.imported?` · searched again from study ${esc(z.imported.study||'?')}'s ${esc(z.imported.region||z.imported.label||'zone')}`:''}${z.kinetic?` · how the chain moves: ${z.at_rest?'<span class=good>no change, at rest</span>':'<b class=warn>it changes what it reaches</b>'}`:''}${z.central?` · its central law ${lawLink(z.central.law,z.central.of,z.central.label)}`:''}</div>`}).join('')}
  function regions(d){
    if(waiting(d,'regions'))return foldNote(d,'regions');
    const list=(d&&d.focus&&d.focus.regions)||[];
    if(!list.length)return '<div class=empty>no class range mapped yet: a class\u2019s range in a term set is named once its law is mapped</div>';
    const touch=((d.focus.touching)||[]).map(t=>`<li>${esc(t.regions[0])} (${esc(t.kinds[0])}) and ${esc(t.regions[1])} (${esc(t.kinds[1])}) overlap in every coupling: a boundary lies between them</li>`).join('');
    return list.map(r=>`<div class=map-region><div><b>${esc(r.name)}</b> <span class=muted>${esc(r.kind)} · ${esc(r.members)} laws read its kind · from ${esc((r.labels||[]).join(', '))}${r.alike_to!=null?` · every ring to ${esc(r.alike_to)} alike`:''} · ${esc((r.boundaries||[]).length)} boundaries${Object.keys(r.cores||{}).length?` · core terms: ${Object.entries(r.cores).map(([l,c])=>`${esc(c.join(', ')||'none alone')} (${esc(l)})`).join('; ')}`:''}${r.seeded_from?` · seeded from ${esc(r.seeded_from.bundle)}`:''}</span></div>${zoneLines(r)}
      <table class=map-ranges><tbody>${Object.entries(r.ranges||{}).map(([axis,[lo,hi]])=>`<tr><td>${esc(axis)}</td><td>${rangeText(lo,hi)}</td></tr>`).join('')}</tbody></table></div>`).join('')+(touch?`<ul class=map-touching>${touch}</ul>`:'')}
  function pushList(d){
    const p=(d&&d.push)||{},rows=p.pushed||[],now=(p.now||{}).law;
    if(!rows.length)return '<div class=empty>no law is on the push list</div>';
    const to=e=>e.to?`N=${esc(num(e.to))}`:`the N limit${e.ceiling?` (N=${esc(num(e.ceiling))})`:''}`;
    return `<table class=map-queue id=dexPushList><thead><tr><th></th><th>law</th><th title="who put the law on the list: the operator, a class’s central law, a lucky hit of the scouts">put there by</th><th>pushed to</th><th title="the push runs the first law of the list; the rest wait in this order, their runs kept">where it stands</th><th>since</th></tr></thead><tbody>${rows.map((e,i)=>`<tr><td class=muted>${i+1}</td><td>${lawLink(e.law,e.of,e.label,e.origin)}</td><td>${esc(e.by||'')}</td><td>${to(e)}</td><td>${e.law===now&&!e.waits?'<b>pushing now</b>':e.waits?`${e.law===now?'<b>pushing now</b> · ':''}<span class=warn title="${esc(e.waits)}">waits${waitedText(e)}: ${esc(e.waits_said||e.waits)}</span>`:'<span class=muted>waiting</span>'}</td><td class=muted>${esc(dateText(e.since))}</td></tr>`).join('')}</tbody></table>`}
  function waitedText(e){return e.waits_since?` for ${since(e.waits_since,secondsOf(e.waits_since))}`:''}
  function pushHead(d){
    const p=(d&&d.push)||{},rows=p.pushed||[],now=(p.now||{}).law,ended=foldCount(d,'pushes_ended',p.done);
    if(!rows.length&&!ended)return '';
    const lead=rows.find(e=>e.law===now)||rows[0],waiting=rows.filter(e=>e.waits).length;
    return `<div class="dex-push-head" id=mapPushHeadLine>${lead?`${lead.law===now?'pushing now':'first on the list'}: <b>${lawLink(lead.law,lead.of,lead.label,lead.origin)}</b>${lead.waits?` · <span class=warn title="${esc(lead.waits)}">waits${waitedText(lead)}: ${esc(lead.waits_said||lead.waits)}</span>`:''} · `:''}${esc(num(rows.length))} on the list${waiting?`, ${esc(num(waiting))} waiting on something`:''} · ${esc(num(ended))} ended</div>`}
  function pushEnded(d){
    if(waiting(d,'pushes_ended'))return foldNote(d,'pushes_ended');
    const rows=((d&&d.push)||{}).done||[];
    if(!rows.length)return '<div class=empty>no push has ended yet</div>';
    return `<table class=map-queue id=dexPushEnded><thead><tr><th>law</th><th>put there by</th><th>ended at</th><th>why</th><th>when</th></tr></thead><tbody>${rows.slice().reverse().map(e=>`<tr><td>${lawLink(e.law,e.of,e.label,e.origin)}</td><td>${esc(e.by||'')}</td><td>${e.at_n?`N=${esc(num(e.at_n))}`:'<span class=muted>no size</span>'}</td><td>${esc(e.rule||e.action||'')}</td><td class=muted>${esc(dateText(e.ended_utc))}</td></tr>`).join('')}</tbody></table>`}
  function queue(d){
    if(waiting(d,'queue'))return foldNote(d,'queue');
    const q=(d&&d.focus&&d.focus.queue)||[];
    if(!q.length)return '<div class=empty>the queue arrives with the focus’s first step</div>';
    return `<table class=map-queue><thead><tr><th></th><th>law</th><th>score</th><th>where it stands</th><th></th></tr></thead><tbody>${q.map((e,i)=>{
      const free=e.status==='waiting', back=e.status==='skipped'||!['waiting','in focus'].includes(e.status);
      return `<tr><td class=muted>${i+1}</td><td>${lawLink(e.law,e.campaign,e.label,e.origin)}</td><td>${scoreText(e)}</td><td>${esc(e.status==='unconfirmed'?'a lucky hit':e.status)}${e.region?` · ${esc(e.region)}`:''}${e.type?` <span class=muted>· ${esc(e.type)}</span>`:''}</td><td>${free?`<button type=button class=chip data-admin-write data-map-do=skip data-map-law="${esc(e.law)}">skip</button>`:''}${back?`<button type=button class=chip data-admin-write data-map-do=back data-map-law="${esc(e.law)}">put back</button>`:''}</td></tr>`}).join('')}</tbody></table>`}
  function done(d){
    if(waiting(d,'done'))return foldNote(d,'done');
    const list=((d&&d.focus&&d.focus.done)||[]).slice().reverse();
    if(!list.length)return '<div class=empty>no law’s focus has ended yet</div>';
    return `<ul class=map-done>${list.map(e=>`<li><b>${lawLink(e.law,e.of,e.label,e.origin)}</b> ${esc(stageText(e.stage))}${e.region?` as ${esc(e.region)}`:''}${e.type?` (${esc(e.type)})`:''}${e.why?`: ${say(e.why)}`:''}${e.sensitivity?` · sensitive to ${esc(e.sensitivity.on)}`:''}${e.core?` · core: ${esc(e.core.join(', ')||'none alone')}`:''}</li>`).join('')}</ul>`}
  function bytesText(n){n=+n||0;const u=['B','KiB','MiB','GiB','TiB'];let i=0;while(n>=1024&&i<u.length-1){n/=1024;i++}return `${n<10&&i?n.toFixed(1):Math.round(n)} ${u[i]}`}
  function seedState(b){
    const m=b.seeded;
    if(m&&m.selected)return `<span class=good>in the map since ${esc(dateText(m.at))}</span>${m.laws_recorded===false?' <span class=muted title="read before its laws were recorded one by one: taken out and put back, it is read again for each law\u2019s score and code">(read before its scores were recorded)</span>':` <span class=muted>${esc(num(m.laws_standing||0))} laws, zones ${esc((m.regions||[]).join(', ')||'none')}</span>`}`;
    if(m)return `<span class=muted>let go ${esc(dateText(m.let_go_utc))}; its readings kept</span>`;
    if(b.identical_to)return `<b class=warn>identical to ${esc(b.identical_to)}: refused</b>`;
    return '<span class=muted>not in the map</span>'}
  function priceText(b,im){
    const p=b.price||{},by=p.seconds_by_n||null;if(!by)return '';
    const level=+(im&&im.level)||0,sizes=Object.keys(by).map(Number).filter(n=>!level||n<=level);
    if(!sizes.length)return '';
    const ratio=((im&&im.ratios)||{}).by_n||{},alone=[];let secs=0;
    for(const n of sizes){const r=+ratio[n];secs+=(+by[n]||0)*(r||1);if(!r)alone.push(n)}
    const workers=+(im&&im.workers)||0,hours=secs/3600;
    const how=+b.prior?'every law run again':im&&im.check==='every law'?'every law run again, as the study asks; a size the record never ran for a law is not priced':b.recorded!=null&&!+b.recorded?'every law run again: an older dex, it records no reading of its laws’ starts to carry':'at most, every law run again; read in as recorded, one reading a zone';
    const basis=alone.length===sizes.length?'by its record’s own chain seconds, which leave out a run’s work beside its chains':alone.length?`by its record’s seconds times a run’s whole time here against them, N=${alone.map(num).join(', ')} by its record’s seconds alone (no dex law run at that size here yet)`:'by its record’s seconds times a run’s whole time here against them';
    return ` <span class=muted title="${esc(p.said||'')}">· to read again here to N=${esc(num(Math.max(...sizes)))}: about ${esc(hours<10?hours.toFixed(1):Math.round(hours))} core-hours ${basis}${workers?`, ${esc((hours/workers).toFixed(1))} hours on ${esc(num(workers))} workers`:''} (${how})</span>`}
  function importRow(b,im){
    if(!b.readable)return `<tr class=map-import-unread><td></td><td><code>${esc(b.name)}</code></td><td colspan=6 class=muted>not readable yet${b.why?`: ${say(b.why)}`:''} (still being copied?)</td></tr>`;
    const same=b.science_same?'<span class=good>same</span>':`<b class=warn title="${esc((b.science_differ||[]).join(', '))}: its laws come in alone, each run here from nothing, no score or zone carried">another science: laws only</b>`;
    const on=!!(b.seeded&&b.seeded.selected), can=!b.identical_to&&(b.in_folder!==false||b.seeded);
    const where=b.in_folder===false?' <span class=muted title="read from its path or no longer in the import folder">(not in the folder)</span>':'';
    const waits=(b.part==='dex'||b.part==='study bundle')&&!b.seeded&&im&&im.in_hand?` <span class=warn title="${esc(im.in_hand.why)}">waits: read in once ${esc(im.in_hand.bundle||'the dex before it')} has been checked</span>`:'';
    return `<tr><td>${takenText(b,on,can)}</td><td><code>${esc(b.name)}</code>${where}</td><td>study ${esc(b.study)}</td><td>${b.build!=null?`build ${esc(b.build)}`:'<span class=muted>-</span>'}</td><td>${esc(SYS.clockLocal(b.built_utc,{date:true,seconds:true}))}</td><td>${b.bytes!=null?esc(bytesText(b.bytes)):'<span class=muted>-</span>'}</td><td>${b.part==='dex'?'<b>dex</b>: ':''}${+b.prior?`<b class=warn title="made before every run carried its verdict: its readings are unverified prior data, kept beside as the baseline a heal is read against; every law is run here again and read on its own certified seeds">${esc(num(b.prior))} law${+b.prior===1?'':'s'} unverified prior, run here again</b>${b.laws!=null?` of ${esc(num(b.laws))}`:''}`:`${esc(num(b.scoring||0))} scoring laws${b.laws!=null?` of ${esc(num(b.laws))}`:''}${b.regions!=null?`, ${esc(num(b.regions))} zone${+b.regions===1?'':'s'}`:''}`}${priceText(b,im)}${waits}</td><td>${same} ${seedState(b)}</td></tr>`}
  function takenText(b,on,can){
    if(on)return '<span class=good title="read in: its laws are in this study\u2019s map and in the dex it writes">taken</span>';
    if(!can)return '<b class=warn>refused</b>';
    if(b.seeded)return '<span class=muted title="let go: its file left the folder; its readings are kept">let go</span>';
    return '<span class=muted title="read in once it has stood unchanged one pass of the folder">waits a pass</span>'}
  function inHandLine(im){const h=im&&im.in_hand;return h?`<div class="warn map-in-hand" id=mapInHand title="the dex check reads one dex at a time: a dex uploaded or put into the folder now waits there">a dex is in hand: ${say(h.why)}. A study bundle can still be uploaded.</div>`:''}
  function dexLine(d){
    const w=(d&&d.dex)||{},c=w.counts||{},k=w.kept||{};
    const writeTook=Object.values(w.steps||{}).reduce((a,v)=>a+(+v||0),0);
    const writeLeft=spent=>!writeTook?'':spent>2*writeTook+30?`, <b class=warn>${esc((spent/writeTook).toFixed(1))} times as long as the last one (${esc(SYS.duration(writeTook,'long'))})</b>`:`, about <b>${esc(SYS.duration(Math.max(1,writeTook-spent),'long'))}</b> left by the last one`;
    const zoned=c.zones!=null&&c.readings!=null;
    const tile=(value,label,sub)=>`<div class=dex-tile><b>${esc(num(value||0))}</b><span>${label}</span>${sub?`<small>${sub}</small>`:''}</div>`;
    const tiles=w.path?`<div class=dex-tiles id=mapDexTiles>${zoned?tile(c.zones,'zones',`${esc(num(c.mapped||0))} mapped, ${esc(num(c.not_mapped||0))} not mapped, ${esc(num(c.parked||0))} parked, ${esc(num(c.one_reading||0))} of one reading`):''}${tile(c.laws,'laws',c.differs?`<b class=warn>${esc(num(c.differs))} differ</b>`:'')}${zoned?tile(c.readings,'readings',`<span class=good>${esc(num(c.here||0))} run here</span>, ${esc(num(c.imported||0))} imported`)+tile(c.verified_zones,'zones verified here','')+(c.outcomes?tile(c.classes,'classes found',`${esc(num(c.outcomes))} outcomes`):''):''}</div>`:'';
    const heldBack=w.held_back&&(w.held_back.laws||w.held_back.differ_count)?`<div class=warn id=mapDexHeldBack title="${esc([w.held_back.why||'',...(w.held_back.held||[]).map(h=>`${h.code||String(h.law||'').slice(0,12)}: ${h.why||''}`)].filter(Boolean).join('\n'))}">${esc(num(w.held_back.laws||0))} law${+w.held_back.laws===1?'':'s'} read in held back until verified here${w.held_back.differ_count?`, <b class=warn>${esc(num(w.held_back.differ_count))} read here apart from the record</b>`:''}</div>`:'';
    const cut=(w.held_back&&w.held_back.cut_short)||{},cutShort=+cut.replaced||+cut.marked?`<div class=muted id=mapDexCutShort title="${esc(cut.words||'')}">readings read in from runs cut short: <b>${esc(num(cut.replaced||0))}</b> replaced by this folder’s own, ${esc(num(cut.marked||0))} marked, not read here at that N yet</div>`:'';
    const last=w.path?`the last dex, a register of zones: <code>${esc(String(w.path).split('/').pop())}</code>, ${esc(SYS.clockLocal(w.utc,{date:true,seconds:true}))}${w.why?` (${say(w.why)})`:''}`:'no dex written yet: the first within a minute';
    const changes=(w.changes||[]).length?`<details class=map-dex-changes id=mapDexChanges${dexChangesOpen?' open':''}><summary>what this dex adds to the one read in</summary><ul>${w.changes.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></details>`:'';
    const g=w.writing, writing=g&&g.step?`<div class="study-camp study-live-camp map-dex-writing" id=mapDexWriting data-step="${esc(g.step)}"><b>writing</b><span class="study-bar running"><i style="width:${(100*(Math.max(0,(+g.index||1)-1)+(+g.parts_of?Math.min(1,(+g.parts_done||0)/(+g.parts_of)):0))/Math.max(1,+g.of||1)).toFixed(0)}%"></i></span><small>step ${esc(g.index)} of ${esc(g.of)}: ${say(g.words)}${+g.parts_of?` (part ${esc(num(Math.min(+g.parts_of,(+g.parts_done||0)+1)))} of ${esc(num(g.parts_of))})`:''}${g.part?`, now ${say(g.part)}`:''}${g.started?` &middot; ${esc(SYS.duration(Date.now()/1000-(+g.started),'live'))} so far${writeLeft(Date.now()/1000-(+g.started))}`:''}${g.parts&&Object.keys(g.parts).length?` &middot; <span class=muted id=mapDexParts>${esc(Object.entries(g.parts).map(([k,v])=>`${k} ${SYS.duration(v,'live')}`).join(', '))}</span>`:''}${g.pid?` <span class=muted>(pid ${esc(g.pid)})</span>`:''}</small><button type=button class=gsd-control data-admin-write data-map-do=dex data-map-again=1 id=mapDexAgain title="stop this write and start the dex again from the beginning; a write that runs in the folder's controller cannot be stopped here">stop and write again</button></div>`:'';
    const failed=!writing&&w.failed&&w.failed.why&&(!w.at||+w.failed.at>+w.at)?`<div class=warn id=mapDexFailed>the last write of the dex failed: ${say(w.failed.why)}</div>`:'';
    const took=w.steps&&Object.keys(w.steps).length?` &middot; it took ${esc(Object.entries(w.steps).map(([k,v])=>`${k} ${SYS.duration(v,'live')}`).join(', '))}${w.parts&&Object.keys(w.parts).length?` <span id=mapDexTookParts>(own: ${esc(Object.entries(w.parts).map(([k,v])=>`${k} ${SYS.duration(v,'live')}`).join(', '))})</span>`:''}`:'';
    const grew=w.since?`<div class=muted id=mapDexGrew>since the dex before, ${esc(SYS.clockLocal(w.since.from_utc,{date:true,seconds:true}))}: ${['laws','readings','zones','classes','chains','verified'].map(k=>`${(+w.since[k]||0)>=0?'+':''}${esc(num(+w.since[k]||0))} ${k}`).join(', ')}</div>`:'';
    const order=(w.classes_in_order||[]).length?`<details class=map-dex-classes id=mapDexClasses><summary>the classes in the order they became known (${esc(num(w.classes_in_order.length))})</summary><ol>${w.classes_in_order.map(([c,utc,n])=>`<li>${esc(c)} <span class=muted>${esc(dateText(utc))}, ${esc(num(+n||0))} law${+n===1?'':'s'}</span></li>`).join('')}</ol></details>`:'';
    const how=w.path?`<details class="dex-fold map-dex-how" id=mapDexHow${dexHowOpen?' open':''}><summary>how it is written and kept</summary><div class=muted>a new one when it changes (a zone mapped, a push ended, a class added, a law or zone verified), at most every 10 minutes, and every hour when a seed was read since the last${k.hourly?`; kept: ${esc(k.hourly)} of the last day, ${esc(k.daily)} daily, ${esc(k.monthly)} monthly${w.pruned?`, ${esc(num(w.pruned))} older removed`:''}`:''}${took}${w.folder?` · in <code>${esc(w.folder)}</code>`:''}</div></details>`:'';
    return `${tiles}${heldBack}${cutShort}<div class="toolbar map-dex"><span class=muted>${last}</span><button type=button class=gsd-control data-admin-write data-map-do=dex ${writing?'disabled ':''}title="write this folder's register now: every zone, each with its laws and every reading by its size, run here or imported, and every run again checked against the chains recorded for it">${writing?'writing the dex…':'write the dex now'}</button></div>${writing}${failed}${grew}${changes}${order}${how}`}
  function verdictText(v){return v==='confirmed'?'<span class=good>confirmed</span>':v==='denied'?'<b class=warn>denied</b>':v==='carried'?'<span class=muted title="taken as the dex recorded it: imported, not run here">as recorded</span>':'<span class=muted>unmatched</span>'}
  function zoneChoice(d){
    const c=d&&d.focus&&d.focus.dex_check;if(!c)return '';
    const n=c.counts||{}, z=c.zone, rows={length:foldCount(d,'dex_laws',c.laws)};
    const past={length:foldCount(d,'zones_done',c.zones)}, line=z?(z.chosen?`<b>${past.length?'the next zone':'the first zone'}: ${lawLink(z.centre,z.campaign,z.code)}</b>${z.taken_utc?' <span class=muted>taken into focus '+esc(dateText(z.taken_utc))+'</span>':' <span class=muted>taken at the focus’s next step</span>'}<div class=muted>${esc(z.why||'')}</div>`:`<b>${past.length?'no zone left to choose':'no zone chosen'}</b><div class=muted>${esc(z.why||'')}</div>`)
      :`<b>verifying the dex first</b>: ${esc(num(rows.length))} of ${esc(num(n.held||0))} laws read again${c.verify_to?`, each to N=${esc(num(c.verify_to))}`:''} ${lawBar({done:rows.length,planned:n.held||0,progress:n.held?rows.length/n.held:0},'laws of the dex read again and judged')}; no law is taken into focus before every law has read`;
    const tally=`${esc(num(n.confirmed||0))} confirmed, ${n.denied?`<b class=warn>${esc(num(n.denied))} denied</b>`:'0 denied'}, ${esc(num(n.unmatched||0))} unmatched${n.controls?`, ${esc(num(n.controls))} law${+n.controls===1?'':'s'} of known answer never chosen here`:''}`;
    const groups=z&&z.groups&&z.groups.length?`<details class="dex-fold" id=dexZoneGroups${zoneGroupsOpen?' open':''}><summary>the candidates for the next zone, the centre of each term set (${esc(num(z.groups.length))})</summary>${`<table class=map-zone-groups><thead><tr><th title="the law of its term set with the most others within the radius, then the smallest mean distance">centre</th><th title="verified laws within the radius of the centre, the centre counted">near it</th><th>of its term set</th><th>its terms</th><th title="mean distance from the centre to every verified law of its term set">mean</th></tr></thead><tbody>${z.groups.map(g=>`<tr><td>${lawLink(g.centre,z.campaign,g.code)}</td><td>${esc(num(g.near))} within ${esc(z.radius)}</td><td>${esc(num(g.laws))}</td><td class=muted>${esc((g.terms||[]).join(', '))}, ${esc(g.dynamics||'')}</td><td>${esc(Number(g.mean).toFixed(3))}</td></tr>`).join('')}</tbody></table>`}</details>`:'';
    return `<div class=map-dex-check-line>${line}<div class=muted>${tally}${c.campaign?` · the dex campaign C${esc(c.campaign)}`:''}${z&&z.passed_over?` · ${esc(num(z.passed_over))} laws passed over, inside or at the centre of a zone already searched`:''}</div></div>${groups}`}
  function zonesDone(d){
    if(waiting(d,'zones_done'))return foldNote(d,'zones_done');
    const past=(d&&d.focus&&d.focus.dex_check&&d.focus.dex_check.zones)||[];
    return past.length?`<table class=map-zones-done><thead><tr><th>zone</th><th>its centre</th><th>how it ended</th><th title="its laws read alike to the centre">alike</th><th title="the edges found by stepping and halving; held: read again at the larger size">edges</th><th>its central law</th></tr></thead><tbody>${past.map(x=>`<tr><td>${esc(x.region||'-')}</td><td>${lawLink(x.centre,x.of,x.label)}</td><td>${x.stage==='mapped'?'mapped':`<span class=warn>${esc(stageText(x.stage))}</span>`}${x.kind?` <span class=muted>(${esc(x.kind)})</span>`:''}</td><td>${esc(num(x.members))}</td><td>${esc(num(x.edges))}${x.held_to?` <span class=good>held to N=${esc(num(x.held_to))}</span>`:''}</td><td>${x.central?lawLink(x.central.law,x.central.of,x.central.label):'<span class=muted>-</span>'}</td></tr>`).join('')}</tbody></table>`:''}
  function dexLaws(d){
    if(waiting(d,'dex_laws'))return foldNote(d,'dex_laws');
    const c=d&&d.focus&&d.focus.dex_check,rows=(c&&c.laws)||[];
    return rows.length?`<table class=map-dex-check><thead><tr><th>law</th><th title="its score in the dex">score there</th><th title="every chain run here against the chain of the same law, size, seed, start and length in the dex">read again</th><th title="recorded execution counters that agree, differ, or run to another length (not graph digests)">chains</th><th>sizes compared</th></tr></thead><tbody>${rows.map(r=>`<tr><td>${lawLink(r.law,c.campaign,r.code)}</td><td>${r.score!=null?esc(r.score):'<span class=muted>-</span>'}</td><td>${verdictText(r.verdict)}</td><td>${esc(num(r.agree||0))} agree${r.differ?`, <b class=warn>${esc(num(r.differ))} differ</b>`:''}${r.other_length?`, <span class=muted>${esc(num(r.other_length))} of another length</span>`:''}</td><td class=muted>${esc((r.sizes||[]).map(num).join(', ')||'-')}</td></tr>`).join('')}</tbody></table>`:''}
  function seeds(d){
    const f=d&&d.focus, im=(d&&d.imports)||{};
    const where=im.folder?`<div class="toolbar map-import-where"><span>the import folder:</span> <code id=mapImportFolder>${esc(im.folder)}</code><button type=button class=gsd-control data-admin-write data-map-do=open_import title="open this folder in the file manager of the machine GSD runs on">open the folder</button><button type=button class=chip data-map-copy="${esc(im.folder)}" title="copy the folder's path">copy the path</button><button type=button class=gsd-control data-admin-write data-map-upload title="send a dex or a study bundle from this browser into the import folder: its .tar.zst as downloaded, checked by its first bytes and read before it is put there under its own name; nothing in the folder is replaced">upload a dex or study bundle</button><input type=file id=mapUploadFile accept=".zst" hidden><span id=mapUploadNote class=muted>${esc(uploadNote)}</span></div>${inHandLine(im)}`
      :`<div class=empty>${esc(im.why||'no import folder')}</div>`;
    const list=(im.bundles||[]);
    const table=list.length?`<table class=map-imports><thead><tr><th title="taken: its laws and zones are in this study's map and its dex">in the map</th><th>bundle</th><th>study</th><th>build</th><th>built</th><th>size</th><th>its laws</th><th>science and state</th></tr></thead><tbody>${list.map(b=>importRow(b,im)).join('')}</tbody></table>
      <div class="muted map-merge-line">${esc(im.reading||'')}</div>${f?'':'<div class=muted>a seed joins a focus: start one first</div>'}`
      :(im.folder?'<div class=empty>no dex or study bundle in the import folder yet</div>':'');
    return `${where}${table}${!list.length&&f?'<div class=empty>no seed yet: the study maps from its own laws alone</div>':''}`}
  function runOn(d){
    const lists=(d&&d.run_on_lists)||[], now=d&&d.run_on;
    if(now){
      const st=now.stages||{}, rows=(now.laws||[]).map(e=>`<tr><td>C${esc(e.campaign)}</td><td><code>${esc(short(e.law))}</code></td><td>${esc(e.class||'')}</td><td>${esc(e.stage)}</td><td class=muted>${esc(e.rule||'')}${e.at_n!=null?` at N=${esc(num(e.at_n))}`:''}</td></tr>`).join('');
      return `<div class="muted dex-run-on">held laws run on</div><div class=toolbar><span>${esc(num((now.laws||[]).length))} laws named by <code>${esc(now.list)}</code>: ${esc(num(st.waiting||0))} waiting to be decided again, ${esc(num(st['running on']||0))} running on, ${esc(num(st.settled||0))} settled again</span><button type=button class=gsd-control data-admin-write data-map-do=run_on_clear title="name no more laws; a law already run on goes on">name no more</button></div>
        <table class=map-run-on><thead><tr><th>campaign</th><th>law</th><th>class at the gate</th><th>where it stands</th><th>its latest decision</th></tr></thead><tbody>${rows}</tbody></table>`}
    if(!lists.length)return '';
    return '<div class="muted dex-run-on" title="each named law is decided again at the size its gate held it and goes to the next size">held laws a bundle names, to run on:</div>'+lists.map(l=>`<div class=toolbar><span>study ${esc(l.study)}: ${esc(num(l.held))} laws ${esc(l.gate)} holds at N=${esc(num(l.at_n))} in ${esc(l.bundle||'its bundle')}, ${esc(num(l.run_on))} of them read something (${Object.entries(l.classes||{}).map(([k,v])=>`${esc(k)} ${esc(num(v))}`).join(', ')})</span><button type=button class=gsd-control data-admin-write data-map-do=run_on data-map-study="${esc(l.study)}" title="each named law is decided again at the size its gate held it and goes to the next size; the gate's own counts do not move">run them on</button></div>`).join('')}
  function wordsText(words){
    const by=new Map();Object.entries(words||{}).forEach(([start,word])=>{if(!by.has(word))by.set(word,[]);by.get(word).push(START_NAME[start]||start)});
    return [...by.entries()].map(([word,starts])=>`<span class=dex-words><b>${esc(word)}</b>: ${esc(starts.join(', '))}</span>`).join(' · ')}
  function boundsWords(g){return g?`each parameter's least and greatest over the laws of its largest signature: ${(g.terms||[]).join(' + ')}, ${g.dynamics||''}; ${Object.entries(g.bounds||{}).map(([p,[lo,hi]])=>`${p} ${lo===hi?Number(lo).toPrecision(4):`${Number(lo).toPrecision(4)} to ${Number(hi).toPrecision(4)}`}`).join('; ')}`:'no law with its spec'}
  function registerClasses(d){
    const t=d&&d.dex&&d.dex.class_table;
    if(!t||!(t.classes||[]).length)return '<div class=empty id=mapRegisterClasses>the classes arrive with the next dex this folder writes: each a law’s eight settled words, with its centre and bounds</div>';
    const camp=(d.groups&&d.groups.campaign)||null;
    const row=k=>{const g=(k.groups||[])[0];return `<tr class=dex-register-class data-class="${esc(k.name)}"><td><b>${esc(k.name)}</b>${(k.regions||[]).length?`<div class=muted>${esc(k.regions.join(', '))}</div>`:''}</td><td class=dex-words-cell>${wordsText(k.words)}${(k.outcomes||[]).length?`<div class=muted>${esc(k.outcomes.join('; '))}</div>`:''}</td><td>${esc(num(k.laws))}</td><td>${k.centre?`${lawLink(k.centre,camp,k.code)}${g?` <span class="muted dex-bounds" title="the laws of its signature within the radius of its centre, and the farthest of them: ${esc(num(g.near))} of ${esc(num(g.laws))} within ${esc(radiusText(t.radius))}, the widest ${esc(Number(g.widest).toPrecision(3))}${+k.signatures>1?`; the largest of its ${esc(num(k.signatures))} signatures`:''}; ${esc(boundsWords(g))}">its bounds</span>`:''}`:'<span class=muted>none</span>'}</td></tr>`};
    const need=t.required||[];
    const heldCell=k=>!need.length?'<span class=muted>nothing asked</span>':need.map(r=>{const h=(k.held||{})[r.name]||{},st=h.status||'missing';return `<div class="central-held central-${esc(st)}" title="${esc(r.name)}, version ${esc(r.version||'')}: ${esc(num(r.seeds))} seeds at each size">${esc(r.name)}: <b>${esc(st)}</b> <span class=muted>${(r.sizes||[]).map(n=>`${esc(num(n))} ${esc((h.sizes||{})[String(n)]||'missing')}`).join(' · ')}</span></div>`}).join('');
    const w=d&&d.dex&&d.dex.central_work;
    const workText=w&&w.at?`<div class=central-work title="${esc(w.said||'')}">on the fleet: ${esc(num(w.owed||0))} seeds owed, ${esc(num(w.under_way||0))} under way${(w.queued_now||[]).length?`, ${esc(num(w.queued_now.length))} queued at ${esc(SYS.clockLocal(w.at))}`:''}${w.waits?`; ${esc(num(w.waits))} wait on a size their law has not run here`:''}; ${esc(num((w.store||{}).readings||0))} readings kept</div>`:'';
    const heldText=need.map(r=>{const c=(t.held_counts||{})[r.name]||{};return `${esc(r.name)}: ${['held','partial','outdated','missing'].map(w=>`${esc(num(c[w]||0))} ${w}`).join(', ')}`}).join('; ');
    const rows=t.classes.map(k=>row(k).replace(/<\/tr>$/,`<td class=central-held-cell>${heldCell(k)}</td></tr>`)).join('');
    return `<table class="dex-groups dex-register-classes" id=mapRegisterClasses><caption class=muted title="${esc(t.rule||'')}">${esc(num(t.classes.length))} classes in the last dex written, each a law’s eight settled words, ${esc(num(t.not_classed||0))} laws in none; a class’s centre and the bounds of its laws, on its centre’s line, are of its largest signature (terms and dynamics)${need.length?`<div class=central-held-counts title="${esc(t.held_said||'')}">what each centre must hold: ${heldText}</div>${workText}`:''}${t.held_error?`<div class=warn>the central laws’ readings could not be read: ${esc(t.held_error)}</div>`:''}</caption><thead><tr><th>class</th><th title="each start's settled word: the starts that end alike">its eight words</th><th>laws</th><th title="the law with the most others within the radius, then the nearest to the rest">its centre</th><th title="${esc(t.held_said||'what the measurement register asks of every class’s central law')}">what its centre must hold</th></tr></thead><tbody>${rows}</tbody></table>`}
  function doingRows(d){
    const im=(d&&d.imports)||{},w=(d&&d.dex)||{},tl=(d&&d.sync&&d.sync.timeline)||[],klass=tl.find(p=>p.key==='class'),read=tl.find(p=>p.key==='read');
    const dexes=(read&&read.dexes)||[],last=dexes[dexes.length-1];
    const zoning=d&&d.focus&&d.focus.zoning,now=(zoning&&zoning.now)||[],zones=(d&&d.groups&&d.groups.zones)||[];
    const zoneText=z=>{const g=zones.find(x=>+x.number===+z.zone);return `zone ${esc(z.zone)}${g?` of class ${esc(g.class)}${g.name?` (${esc(g.name)})`:''}`:''}`};
    const rows=[
      ['import',im.in_hand?'live':'',im.in_hand?esc(im.in_hand.why):last?`nothing in hand: ${esc(num(dexes.length))} dex${dexes.length===1?'':'es'} read in, the last <code>${esc(last.bundle)}</code> ${esc(SYS.clockLocal(last.since_utc,{date:true}))}`:'no dex read in'],
      ['classing',klass&&klass.state==='under way'?'live':klass&&klass.state==='done'?'good':'',!klass?'nothing to class':klass.state==='under way'?`${esc(num(klass.done||0))} of ${esc(num(klass.of||0))} laws read at N=16,384, each law’s eight starts`:klass.state==='done'?`every law read in classed, ${esc(SYS.clockLocal(klass.finished,{date:true}))}`:'not begun: once the verify ends'],
      ['a class explored',now.length?'live':'',now.length?`searching ${now.map(zoneText).join(', ')}`:zoning&&zoning.done?'every zone dealt with':'no zone searched now'],
      ['export',w.writing&&w.writing.step?'live':'',w.writing&&w.writing.step?`writing the dex, step ${esc(w.writing.index)} of ${esc(w.writing.of)}: ${say(w.writing.words)}`:w.path?`the last dex written ${esc(SYS.clockLocal(w.utc,{date:true,seconds:true}))}: <code>${esc(String(w.path).split('/').pop())}</code>`:'no dex written yet'],
];
    return `<table class=dex-doing id=mapRegisterDoing><tbody>${rows.map(([what,cls,text])=>`<tr class="dex-doing-${esc(what.replace(/\s+/g,'-'))}"><th>${esc(what)}</th><td class="${cls}">${text}</td></tr>`).join('')}</tbody></table>`}
  const HEAL_VERDICTS=['verified','healed','differs','refused','unread'];
  function healBlock(d){
    const logs=(d&&d.dex&&d.dex.heals)||[];
    if(!logs.length)return '';
    return logs.map(h=>{
      const sizes=Object.keys(h.by_size||{}).sort((a,b)=>+a-+b),u=h.unread||{},why=Object.keys(u.reasons||{}),words=u.words||{};
      const total=k=>sizes.reduce((a,n)=>a+(+((h.by_size[n]||{})[k])||0),0);
      const head=`<b>${esc(h.record||'the record')}</b> at the last write: ${esc(num(h.seeds||0))} seeds of the record, ${HEAL_VERDICTS.map(k=>`${esc(num(total(k)))} ${esc(k)}`).join(', ')}${+h.zero_temperature_longer_here?` \u00b7 ${esc(num(h.zero_temperature_longer_here))} zero-temperature seeds healed longer here than recorded`:''}${+h.denied?` \u00b7 <b class=warn>${esc(num(h.denied))} law${+h.denied===1?'':'s'} held back</b>`:''}`;
      const reasons=why.length?`<div class=muted>why a seed is unread: ${why.filter(k=>+u.reasons[k]).map(k=>`<span title="${esc(words[k]||'')}">${esc(num(u.reasons[k]))} ${esc(k)}</span>`).join(' \u00b7 ')||'none unread'}${u.level?` (the read-in reads to N=${esc(num(u.level))} on ${esc(num(u.seeds||0))} seeds)`:''}</div>`:'';
      const rows=sizes.map(n=>{const r=h.by_size[n]||{},w=(u.by_size||{})[n]||{};return `<tr><td>${esc(num(n))}</td>${HEAL_VERDICTS.map(k=>`<td>${+r[k]?esc(num(r[k])):'<span class=muted>0</span>'}</td>`).join('')}<td class=muted>${why.filter(k=>+w[k]).map(k=>`${esc(num(w[k]))} ${esc(k)}`).join('; ')}</td></tr>`}).join('');
      return `<div class=map-heal data-record="${esc(h.record||'')}"><div>${head}</div>${reasons}<table class="dex-groups map-heal-table"><thead><tr><th>N</th>${HEAL_VERDICTS.map(k=>`<th>${esc(k)}</th>`).join('')}<th>why unread</th></tr></thead><tbody>${rows}</tbody></table></div>`}).join('')}
  function compressionBlock(d){
    const c=d&&d.dex&&d.dex.compression;
    if(!c)return '';
    if(c.failed)return `<div class="warn map-compression" id=mapCompression>the compression could not be read: ${esc(c.failed)}</div>`;
    const laws=c.laws||{},zones=c.zones||{},pct=v=>v==null?'-':`${Math.round(100*(+v))}%`;
    const curve=`<table class="dex-groups map-compression-curve"><thead><tr><th>rules</th>${(laws.points||[]).map(p=>`<th>${esc(num(p.rules))}</th>`).join('')}</tr></thead><tbody><tr><td>laws told</td>${(laws.points||[]).map(p=>`<td>${esc(pct(p.share))}</td>`).join('')}</tr><tr><td>held out</td>${(laws.points||[]).map(p=>`<td>${esc(pct(p.held_out))}</td>`).join('')}</tr>${(laws.points||[]).some(p=>p.held_out_by_zone!=null)?`<tr><td title="${esc((laws.by_zone||{}).rule||'')}">held out by zone</td>${(laws.points||[]).map(p=>`<td>${esc(pct(p.held_out_by_zone))}</td>`).join('')}</tr>`:''}</tbody></table>`;
    const b=laws.behaviours;
    const merged=b?`<div id=mapBehaviours title="${esc(b.rule||'')}"><b>${esc(num(laws.classes))} classes are ${esc(num(b.count))} behaviours</b> where an unread start is unknown (${esc(num(b.single))} of one${b.two_ways?`, <b class=warn>${esc(num(b.two_ways))} starts read two ways</b>`:''}): held out the best ${esc(pct((b.best_held_out||{}).held_out))} with ${esc(num((b.best_held_out||{}).rules))} rules, by zone ${esc(pct((b.best_by_zone||{}).held_out))} with ${esc(num((b.best_by_zone||{}).rules))}</div><table class="dex-groups map-behaviours"><thead><tr><th>behaviour</th><th>laws</th><th>classes</th>${Object.keys(((b.behaviours||[])[0]||{}).words||{}).map(s=>`<th>${esc(START_NAME[s]||s)}</th>`).join('')}</tr></thead><tbody>${(b.behaviours||[]).map(x=>`<tr><td>${esc(x.name)}</td><td>${esc(num(x.laws))}</td><td>${esc((x.classes||[]).join(' '))}</td>${Object.values(x.words||{}).map(w=>`<td${w==='unknown'?' class=muted':''}>${esc(w)}</td>`).join('')}</tr>`).join('')}</tbody></table>`:'';
    const starts=Object.entries(laws.starts||{}).map(([start,r])=>`<span class=map-compression-start title="${esc(num(r.words))} words; the most common alone ${esc(pct(r.most_common))}">${esc(START_NAME[start]||start)}: ${r.needed?`${esc(num(r.needed.rules))} rules, ${esc(pct(r.needed.held_out))} held out`:'90% not reached'}</span>`).join(' \u00b7 ');
    const branches=(laws.branches||[]).map(b=>`<li><b>${esc(b.class)}</b> ${esc(num(b.right))} of ${esc(num(b.laws))} laws (${esc(pct(b.of_class))} of its class) by ${esc(num(b.conditions))} condition${+b.conditions===1?'':'s'}: <span class=muted>${esc(b.rule)}</span></li>`).join('');
    return `<details class=map-compression id=mapCompression${compressionOpen?' open':''}><summary title="${esc(c.rule||'')}"><b>How few rules tell the classes</b>: ${esc(laws.said||'')}</summary><div class=muted>one law of each zone, so a searched zone's near copies count once: ${esc(zones.said||'')}</div>${curve}${merged}${starts?`<div>each start's word, the rules for 90% of the laws: ${starts}</div>`:''}${branches?`<div>the branches that tell the most laws a condition, to probe next:</div><ol>${branches}</ol>`:''}</details>`}
  function earlyGateBlock(d){
    const g=d&&d.dex&&d.dex.early_gate;
    if(!g)return '';
    if(g.failed)return `<div class="warn map-early-gate" id=mapEarlyGate>the early gate could not be read: ${esc(g.failed)}</div>`;
    const pct=v=>v==null?'-':`${Math.round(100*(+v))}%`;
    const rows=(g.settings||[]).map(s=>`<tr><td>the words at ${esc(s.key)}</td><td>${esc(num(s.hits))}</td><td>${esc(pct(s.agree))}</td><td>${esc(num(s.held))}</td><td>${esc(pct(s.spared))}</td><td>${esc(num(s.misses))}</td><td>${esc(num(s.hidden_words))}</td></tr>`).join('');
    const missed=((g.chosen||{}).missed||[]).map(m=>`<li><code>${esc(String(m.law||'').slice(0,16))}</code>${m.class?` ${esc(m.class)}`:''}: told ${esc((m.told||[]).join(' | '))}; read ${esc((m.read||[]).join(' | '))}</li>`).join('');
    return `<details class=map-early-gate id=mapEarlyGate${earlyGateOpen?' open':''}><summary title="${esc(g.rule||'')}"><b>The early gate, measured</b>: ${esc(g.said||'')}</summary><table class="dex-groups map-early-gate-table"><thead><tr><th>pattern</th><th>laws to settle</th><th>alike</th><th>held</th><th>hours spared</th><th>missed</th><th>words hidden</th></tr></thead><tbody>${rows}</tbody></table>${missed?`<div>the laws the chosen gate would have missed:</div><ul>${missed}</ul>`:''}</details>`}
  function dexPanel(d){return dexLine(d)+doingRows(d)}
  function tellPanel(d,parts){return compressionBlock(d)+earlyGateBlock(d)+parts.tell||'<div class=empty>nothing read yet: the classes speak once a dex is written</div>'}
  function doublingLine(d){
    const g=d&&d.dex&&d.dex.doubling;
    if(!g)return '';
    if(g.failed)return `<div class=warn id=mapDoubling>the last doubling could not be read: ${esc(g.failed)}</div>`;
    const c=g.cells;
    if(!c)return `<div class=muted id=mapDoubling>${esc(g.said||'no chain of this dex carries its course')}</div>`;
    const sizes=Object.entries(g.by_size||{}).map(([n,s])=>`N=${esc(num(n))}: ${esc(num(s.same_way))} of ${esc(num(s.cells))}`).join(' · ');
    return `<div class=map-doubling id=mapDoubling title="a chunk ends where a run's length has doubled, so a chain's last two course points are the run at half its moves and at its end; a cell is a law at a size from one start over three seeds or more, each certified and off the cap: frozen where not one edge changed, the same way where every seed's mean degree moved up or every seed's down (a quarter would by chance), past its seeds where the move is more than twice their error"><b>the last doubling</b> of ${esc(num(c.cells))} certified cells: <span class=good>${esc(num(c.frozen))} frozen</span>, <b class=warn>${esc(num(c.same_way))} every seed moving the same way</b>, ${esc(num(c.past_its_seeds))} past their seeds${sizes?` <span class=muted>(the same way, by size: ${sizes})</span>`:''}</div>`}
  function verifyPanel(d,parts){return doublingLine(d)+healBlock(d)+parts.differs||'<div class=empty>no record read again yet</div>'}
  function count(id,n){const el=document.getElementById(id);if(el)el.textContent=n?`(${num(n)})`:''}
  const FOLD_OF={dexFoldDone:['done'],dexFoldQueue:['queue'],dexFoldRegions:['regions'],dexFoldDexLaws:['dex_laws'],dexFoldZonesDone:['zones_done'],dexFoldPushEnded:['pushes_ended'],mapDexDiffers:['differs'],dexFound:['outcomes'],dexGroupsAlone:['alone'],dexGroupingClasses:['classes','alone']};
  function folded(d,name){return !!(d&&d.folded&&Object.prototype.hasOwnProperty.call(d.folded,name))}
  function waiting(d,name){return folded(d,name)&&!foldRows[name]}
  function foldCount(d,name,list){return folded(d,name)?+d.folded[name]||0:Array.isArray(list)?list.length:list&&typeof list==='object'?Object.keys(list).length:0}
  function foldNote(d,name){const n=foldCount(d,name);return `<div class=empty>${esc(num(n))} ${n===1?'row':'rows'}, read when this opens</div>`}
  function unfold(d){
    if(!d||!d.folded)return d;
    const v=Object.assign({},d),f=v.focus=d.focus?Object.assign({},d.focus):d.focus,g=v.groups=d.groups?Object.assign({},d.groups):d.groups;
    if(f&&f.dex_check)f.dex_check=Object.assign({},f.dex_check);
    if(g&&g.found)g.found=Object.assign({},g.found);
    const set={done:r=>{if(f)f.done=r},queue:r=>{if(f)f.queue=r},regions:r=>{if(f)f.regions=r},dex_laws:r=>{if(f&&f.dex_check)f.dex_check.laws=r},pushes_ended:r=>{if(v.push)v.push=Object.assign({},v.push,{done:r})},zones_done:r=>{if(f&&f.dex_check)f.dex_check.zones=r},
      differs:r=>{if(g)g.differs=r},outcomes:r=>{if(g&&g.found)g.found.outcomes=r},classes:r=>{if(g)g.classes=r},
      alone:r=>{if(!g)return;const full=new Map(r.map(z=>[+z.number,z]));g.zones=(g.zones||[]).map(z=>z.folded&&full.has(+z.number)?full.get(+z.number):z)}};
    Object.keys(set).forEach(name=>{if(folded(d,name)&&foldRows[name])set[name](foldRows[name])});
    return v}
  async function askFold(name){
    if(foldAsking[name])return;foldAsking[name]=true;const asked=data;
    try{const r=await SYS.getJson(`/api/focus/fold?name=${encodeURIComponent(name)}`);foldRows[name]=(r&&r.rows)||[];foldFor[name]=asked}
    catch(e){note=`a fold could not be read: ${String((e&&e.message)||e)}`;foldFor[name]=asked}
    finally{foldAsking[name]=false}
    render(data)}
  function foldsOpen(){
    if(!data||!data.folded)return;
    const open={};
    Object.entries(FOLD_OF).forEach(([id,names])=>{const el=document.getElementById(id);names.forEach(name=>{open[name]=open[name]||!!(el&&el.open)})});
    Object.keys(open).forEach(name=>{if(!folded(data,name))return;if(!open[name]){delete foldRows[name];delete foldFor[name];return}if(foldFor[name]!==data&&!foldAsking[name])askFold(name)})}
  function render(d){
    data=d||data;
    const put=(id,html)=>{const el=document.getElementById(id);if(el)SYS.patchHtml(el,html)};
    const scope=document.getElementById('mapScope');if(scope)scope.textContent=data&&data.focus?`study ${data.focus.study}`:'';
    const typing=['mapRings','mapConfirm','mapContenders','mapOutward','mapInside','mapPerType','mapStudy'].some(id=>{const el=document.getElementById(id);return el&&document.activeElement===el});
    const box=document.getElementById('mapSettings');if(box)settingsOpen=!!box.open;
    {const el=document.getElementById('dexPhasesFold');if(el)phasesOpen=!!el.open}
    const fold=document.getElementById('mapZoneLaws');if(fold)lawsOpen=!!fold.open;
    const alone=document.getElementById('dexGroupsAlone');if(alone)aloneOpen=!!alone.open;
    ((data&&data.groups&&data.groups.zones)||[]).forEach(z=>{if(z.status!=='searched')return;const el=document.getElementById('dexFolded'+z.number);if(el)foldedOpen[z.number]=!!el.open});
    ((data&&data.groups&&data.groups.classes)||[]).forEach(c=>{const el=document.getElementById('dexClass'+c.number);if(el)classOpen[c.number]=!!el.open});((data&&data.groups&&data.groups.found&&data.groups.found.classes)||[]).forEach(k=>{const el=document.getElementById('dexClass-'+k.name);if(el)classOpen[k.name]=!!el.open});
    {const el=document.getElementById('mapDexChanges');if(el)dexChangesOpen=!!el.open}
    {const el=document.getElementById('dexScheme');if(el)schemeOpen=!!el.open}
    {const el=document.getElementById('dexUniversality');if(el)universalityOpen=!!el.open}
    {const el=document.getElementById('dexFound');if(el)foundOpen=!!el.open}
    {const el=document.getElementById('mapCompression');if(el)compressionOpen=!!el.open}
    {const el=document.getElementById('mapEarlyGate');if(el)earlyGateOpen=!!el.open}
    {const el=document.getElementById('mapDexHow');if(el)dexHowOpen=!!el.open}
    {const el=document.getElementById('dexZoneGroups');if(el)zoneGroupsOpen=!!el.open}
    {const el=document.getElementById('dexGroupingClasses');if(el)groupingClassesOpen=!!el.open}
    {const el=document.getElementById('mapDexDiffers');if(el)differsOpen=!!el.open}
    const at=Date.parse(String((data&&data.zone_now&&data.zone_now.at)||''));if(isFinite(at))offsetMs=Date.now()-at;
    foldsOpen();
    const view=unfold(data);
    if(!typing)put('mapControls',controls(view));
    const parts=groupsParts(view),f=(view&&view.focus)||{},check=f.dex_check||{};
    put('mapStrip',stripPanel(view)+behavioursBlock(view));put('mapDex',dexPanel(view));put('mapSeed',seeds(view));put('mapRunOn',runOn(view));put('mapSync',syncPanel(view));put('mapWorking',working(view));
    put('mapCurrent',current(view));put('mapFocusList',listTable(view,'focus'));put('mapQueue',queue(view));put('mapDone',done(view));
    put('mapPushHead',pushHead(view));put('mapPush',pushList(view));put('mapPushEnded',pushEnded(view));
    put('mapRegister',registerClasses(view));
    put('mapZonesHead',zoneChoice(view)+parts.head);put('mapGroups',parts.table);put('mapZonesDone',zonesDone(view)||'<div class=empty>no class range dealt with yet</div>');put('mapRegions',regions(view));put('mapLegend',parts.legend);
    put('mapVerify',verifyPanel(view,parts));put('mapDexLaws',dexLaws(view)||'<div class=empty>no law of a dex read again yet</div>');put('mapTell',tellPanel(view,parts));
    count('mapFocusListCount',((f.lists||{}).focus||[]).length);count('mapQueueCount',foldCount(view,'queue',f.queue));count('mapDoneCount',foldCount(view,'done',f.done));
    count('mapPushEndedCount',foldCount(view,'pushes_ended',view&&view.push&&view.push.done));count('mapZonesDoneCount',foldCount(view,'zones_done',check.zones));count('mapRegionsCount',foldCount(view,'regions',f.regions));count('mapDexLawsCount',foldCount(view,'dex_laws',check.laws));
    wire();foldsOpen();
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
    if(what==='open_import')return {do:'open_import'};
    if(what==='dex')return button.getAttribute('data-map-again')?{do:'dex',again:true}:{do:'dex'};
    if(what==='verify_again')return {do:'verify_again'};
    if(what==='bring_back')return {do:'bring_back',laws:law?[law]:'all'};
    if(what==='order')return {do:'order',list:button.getAttribute('data-map-list'),law:law||'',move:button.getAttribute('data-map-move')};
    if(what==='run_on_clear')return {do:'run_on',clear:true};
    return {do:'settings',settings:{radii:parseRings(value('mapRings')),confirm_share:+value('mapConfirm'),contenders:+value('mapContenders'),outward_most:+value('mapOutward'),inside_share:+value('mapInside'),mapped_per_type:+value('mapPerType')||3}}}
  function doneNote(body,d){
    if(body.do==='verify_again'&&d&&d.verify_again)return `${num(d.verify_again.released||0)} zone${+d.verify_again.released===1?'':'s'} of ${num(d.verify_again.zones||0)} set to run one reading again here`;
    if(body.do==='bring_back')return body.laws==='all'?'every law kept as a record only is to run again':'the law is to run again';
    if(body.do==='dex'&&d&&d.writing)return d.already?'a dex is already being written: its steps show by the button':'writing the dex: its steps show by the button, and the page keeps reading';
    return `done: ${body.do}`}
  async function act(body){
    note='';resource.suspend();
    try{data=await SYS.postJson('/api/focus',body);note=doneNote(body,data)}
    catch(e){note=String((e&&e.message)||e)}
    finally{resource.resume()}
    render(data);if(body.do==='bring_back'&&window.GSD_LAWS)window.GSD_LAWS.refresh(true)}
  function uploadDone(r){return `uploaded ${r.name} (${bytesText(r.bytes)}): ${r.kind||'a bundle'} of study ${r.study||'?'}${r.build!=null?`, build ${r.build}`:''}, ${num(r.laws||0)} laws${+r.prior?`, ${num(r.prior)} of them unverified prior, each run here again`:''}; ${r.kind==='dex'?'it is read in by itself within a minute or two':'it is read in by itself within a minute or two, all its laws run here again'}`}
  function showUpload(text){uploadNote=text;const el=document.getElementById('mapUploadNote');if(el)el.textContent=text}
  async function upload(file){
    if(!file)return;
    if(!/(\.tar\.zst|_tar\.zst)$/.test(file.name)){showUpload(`${file.name} is not a .tar.zst: upload a dex or a study bundle as it was downloaded`);return}
    const held=((data&&data.imports)||{}).in_hand;if(held&&/^dex_/i.test(file.name)){showUpload(`${file.name} not uploaded: ${held.why}`);return}
    showUpload(`uploading ${file.name}: 0% of ${bytesText(file.size)}`);resource.suspend();
    try{const r=await SYS.postFile(`/api/focus/upload?name=${encodeURIComponent(file.name)}`,file,(done,total)=>showUpload(`uploading ${file.name}: ${Math.floor(100*done/Math.max(1,total))}% of ${bytesText(total)}`));showUpload(uploadDone(r))}
    catch(e){showUpload(String((e&&e.message)||e))}
    finally{resource.resume();refresh(true)}}
  function wire(){
    if(wired)return;const root=document.getElementById('gsdMap');if(!root)return;wired=true;
    root.addEventListener('click',e=>{
      const copy=e.target.closest&&e.target.closest('[data-map-copy]');if(copy){const text=copy.getAttribute('data-map-copy');SYS.copyText(text).then(ok=>{if(ok)copy.textContent='copied'}).catch(()=>{});return}
      const up=e.target.closest&&e.target.closest('[data-map-upload]');if(up){const input=document.getElementById('mapUploadFile');if(input)input.click();return}
      const button=e.target.closest&&e.target.closest('[data-map-do]');if(!button)return;
      let body;try{body=bodyFor(button)}catch(err){note=String(err.message||err);render(data);return}
      act(body)});
    root.addEventListener('toggle',()=>foldsOpen(),true);
    root.addEventListener('change',e=>{if(e.target&&e.target.id==='mapUploadFile'){const file=e.target.files&&e.target.files[0];e.target.value='';upload(file);return}})}
  const resource=SYS.liveResource({endpoint:'/api/focus',current:()=>data,accept:v=>data=v,onError:v=>note=v,hasNote:()=>note,render:()=>render(data)});
  const refresh=force=>{if(window.GSD_LAWS)window.GSD_LAWS.refresh();if(window.GSD_LANDSCAPE)window.GSD_LANDSCAPE.refresh();return resource.refresh(force)};
  window.GSD_MAP={classStrip,classWords,lawBar,startName:name=>START_NAME[name]||name,etaLine,turnLine,warnLine,soFarLine,refresh,render,act,upload,uploadDone,priceText,importRow,inHandLine,bodyFor,dexPanel,dexLine,doingRows,registerClasses,healBlock,compressionBlock,earlyGateBlock,groupsParts,zoneChoice,zonesDone,dexLaws,pushHead,doublingLine,parseRings,ringsText,lawHref,doneNote,forText,longText,whereText,tick,partHtml,termChip,get data(){return data},set data(v){data=v},get note(){return note}};
})();
(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc, MAP=window.GSD_MAP;
  let data=null, note='', wired=false;
  const num=v=>Number(v).toLocaleString('en-US');
  const link=(law,camp,label)=>`<a class="candidate-link map-law" href="${esc(SYS.lawHref(law,camp,{tab:'dex'}))}" title="the law page of ${esc(SYS.lawNameTitle(law,label))}: every start over N, to the deepest size the dex records">${esc(SYS.lawName(law))}</a>`;
  const reachHref=(law,camp,n)=>SYS.lawHref(law,camp,{dex:n});
  const reachLink=(law,camp,n,where,text)=>`<a class="candidate-link top-reach" href="${esc(reachHref(law,camp,n))}" title="the reading at N=${esc(num(n))} in ${esc(where)}: ${esc(String(law||'').slice(0,16))}, opened on its law page under \u2018in the dex\u2019">${esc(text)}</a>`;
  const sig=v=>v==null?'?':String(Number(Number(v).toPrecision(6)));
  const pct=v=>v==null?'?':`${(100*Number(v)).toFixed(1)}%`;
  function registerZones(d){
    const r=d.register;
    const classes=(r&&r.classes)||[],unclassed=r&&r.classes?(r.unclassed||[]):((r&&r.zones)||[]);
    if(!r||!(classes.length||unclassed.length||(r.zones||[]).length))return '<div class=empty>no register yet: it is read from the dex this folder writes, the first within a minute of a dex being read in</div>';
    const rows=boardRows(r);
    const shown=boardShown(rows);
    const cols=BOARD.map(c=>`<th class="top-col top-col-${c.key}${c.key===board.sort?' top-sorted':''}" title="${esc(c.title||'')}">${c.sort===false?esc(c.label):`<button type=button class=top-sort data-top-sort="${c.key}" title="sort by ${esc(c.label||c.key)}: ${c.num?'largest first':'A to Z'}, again for the other way">${esc(c.label)}<span class=top-sort-arrow>${SYS.tableArrow(c.key===board.sort,board.dir)}</span></button>`}</th>`).join('');
    const filters=BOARD.map(c=>`<th class="top-filter-cell top-col-${c.key}">${c.filter===false?'':`<input type=search class=top-filter data-top-filter="${c.key}" placeholder="filter" value="${esc(board.filter[c.key]||'')}" aria-label="filter ${esc(c.label||c.key)}" title="type to keep only the rows whose ${esc(c.label||c.key)} holds it">`}</th>`).join('');
    return SYS.tableHtml({attributes:' class="top-register top-board" id=topRegisterTable',head:cols,extraHead:`<tr class=top-filters>${filters}</tr>`,body:boardBody(shown,r),bodyAttributes:' id=topBoardBody'})}
  const BOARD=[
    {key:'rank',label:'#',num:true,filter:false,sort:false,title:'its place on the board as it is sorted and filtered now'},
    {key:'name',label:'class',title:'the class, by its name in the register, and how many zones it holds; not classed, the zones no class holds'},
    {key:'law',label:'the law shown',title:'the class’s central law, else its law that reached the largest size: its name, then how its zone stands'},
    {key:'class',label:'class',title:'the class found for the zone, the outcomes its eight starts reach, in words'},
    {key:'what',label:'what it is',title:'its class by the scheme in force, the law’s terms with their couplings, and its dynamics: its coordinates'},
    {key:'dex',label:'dex',num:true,title:'the global record: the largest size any law of the zone was read at in the dex read in, wherever it ran; not run here'},
    {key:'here',label:'verified up to',num:true,title:'the largest size this folder has run a law of the zone at itself, evolving and reading it again to check what the dex said: a tick where it read as the dex has it, a warning where it read otherwise'},
    {key:'box',label:'its box',title:'each coupling at the zone’s centre and how far the zone holds below and above it'}];
  const board={sort:'here',dir:-1,filter:{}};
  const reach=z=>Math.max(+z.here_to||0,+z.recorded_to||0);
  function classRow(name,k,zones,again){
    const central=k&&k.central&&zones.find(z=>+z.zone===+k.central.zone);
    const shown=central||zones.slice().sort((a,b)=>reach(b)-reach(a)||(+a.zone||0)-(+b.zone||0))[0];
    const at=k&&k.central&&central?k.central:{};
    return Object.assign({},shown,{name,classSaid:k?k.said||'':'',classParked:!!(k&&k.parked),classZones:zones.length,
      classLaws:k&&k.laws!=null?+k.laws:zones.reduce((s,z)=>s+(+z.laws||0),0),classCentral:!!central,
      runAgain:again||null,here_to:Math.max(+(at.here_to!==undefined?at.here_to:shown.here_to)||0,+(again&&again.matched_to)||0)||null,recorded_to:at.recorded_to!==undefined?at.recorded_to:shown.recorded_to,
      verified:again&&again.matched_to?{here:true,how:'chain by chain'}:at.verified||shown.verified})}
  function boardRows(r){
    const out=[];
    if(r.classes){
      (r.classes||[]).forEach(k=>{if((k.zones||[]).length)out.push(classRow(k.name,k,k.zones,k.run_again))});
      if((r.unclassed||[]).length)out.push(classRow('not classed',null,r.unclassed,r.unclassed_run_again));
      return out}
    const by=new Map();
    (r.zones||[]).forEach(z=>{const key=z.found||'';if(!by.has(key))by.set(key,[]);by.get(key).push(z)});
    by.forEach((zones,key)=>out.push(classRow(key||'not classed',null,zones)));
    return out}
  const termsText=z=>(z.terms||[]).map(t=>`${window.GSD_TERMS?window.GSD_TERMS.label(t.op):t.op} ${t.coeff?t.coeff.c0:''}`).join(' ');
  const boxText=z=>Object.entries(z.box||{}).map(([p,b])=>`${p} ${b.from}`).join(' ')+(z.edges&&z.edges.read!=null?` ${z.edges.held} of ${z.edges.read} edges held at N=${num(z.edges.n)}`:z.box&&Object.keys(z.box).length?'':' not searched');
  const VALUE={dex:z=>z.recorded_to==null?null:+z.recorded_to,here:z=>z.here_to==null?null:+z.here_to};
  const TEXT={name:z=>`${z.name||''} ${z.classZones||0} zones`,law:z=>`${z.law?window.GSD_SYSTEM.lawName(z.law):''} ${z.label||''} ${z.law||''} ${z.status||''}${z.central?' its central law':''} ${z.classLaws||0} laws`,
    class:z=>`${z.found||''} ${z.classSaid||''}${z.classParked?' parked':''}${z.found?'':' not classed'}`,what:z=>`${z.class||'not classed'} ${termsText(z)} ${z.dynamics||''}`,
    dex:z=>z.recorded_to==null?'none':`${num(z.recorded_to)} ${z.recorded_to}`,
    here:z=>`${z.here_to==null?'not run here':`${num(z.here_to)} ${z.here_to}${z.verified&&z.verified.here?` verified ${z.verified.how||''}`:''}`}${(z.otherwise||[]).length?' read otherwise':''}`,box:boxText};
  function boardShown(rows){
    const kept=SYS.tableFilter(rows,TEXT,board.filter),col=BOARD.find(c=>c.key===board.sort)||BOARD[5];
    const tie=(a,b)=>(VALUE.here(b)||0)-(VALUE.here(a)||0)||(VALUE.dex(b)||0)-(VALUE.dex(a)||0)||String(a.name).localeCompare(String(b.name));
    return SYS.tableSort(kept,{value:(col.num&&VALUE[col.key])||TEXT[col.key]||(()=>''),numeric:!!(col.num&&VALUE[col.key]),direction:board.dir,missing:v=>v==null,tie,tieMissing:true,tieEquivalentText:false})}
  function againCell(p){
    if(!p)return '';
    return `<div class="muted top-again" title="the class\u2019s laws run again here: how many have run every seed up to the largest size reached so far; the number above is the largest size a law\u2019s runs matched the dex\u2019s at">${p.n?`${esc(num(p.at))} of ${esc(num(p.laws))} law${+p.laws===1?'':'s'} at N=${esc(num(p.n))}`:`0 of ${esc(num(p.laws))} law${+p.laws===1?'':'s'} so far`}</div>${+p.differ?`<div class=bad>${esc(num(p.differ))} differ from the dex</div>`:''}`}
  function againLine(x){
    const a=x&&x.again;if(!a)return '';
    const said=MAP.soFarLine(a.so_far,a.laws);
    return `<div class="top-again-line" id=topAgain>${said||'the dex is read in: no law of it has run a whole size here yet'}${+a.ended?` \u00b7 ${esc(num(a.ended))} finished`:''}${MAP.etaLine(a.eta)}${MAP.warnLine(a.in_turn||{})}</div>`}
  function boardBody(shown,r){
    const grammar=window.GSD_TERMS;
    const verified=z=>{const o=z.otherwise||[];
      const other=o.length?`<div class=warn title="a reading that does not match is one more reading of the zone's range, never an error; nothing recorded is rewritten">read otherwise: ${o.map(x=>`${esc(SYS.lawName(x.law))}${(x.where||[]).length?` (${x.where.map(w=>`${esc(w.start)} ${esc(w.what)}: recorded ${esc(w.recorded==null?'nothing':w.recorded)}, read ${esc(w.read==null?'nothing':w.read)}`).join('; ')})`:''}`).join('; ')}</div>`:'';
      return (z.here_to&&z.verified&&z.verified.here?` <span class="good top-verified" title="read here as the dex has it, ${esc(z.verified.how||'')}">✓</span>`:'')+other};
    const box=z=>{const sides=Object.entries(z.box||{});return sides.length?sides.map(([param,side])=>`<div>${MAP.partHtml(param,z.terms)} ${esc(sig(side.from))} <span class=muted>−${esc(pct(side.down))} +${esc(pct(side.up))}</span></div>`).join('')+(z.edges&&z.edges.read!=null?`<div class=muted>${esc(num(z.edges.held||0))} of ${esc(num(z.edges.read))} edges held at N=${esc(num(z.edges.n))}</div>`:''):'<span class=muted>not searched</span>'};
    if(!shown.length)return `<tr><td colspan=${BOARD.length} class=muted>no class holds what the filters ask</td></tr>`;
    return shown.map((z,i)=>`<tr class="top-class top-zone-${esc(String(z.status||'').replace(/\s+/g,'-'))}${z.classParked?' top-zone-parked':''}" data-key="class-${esc(z.name)}"><td class="muted top-rank">${esc(i+1)}</td><td class=top-class-name><b>${esc(z.name)}</b><div class=muted>${esc(num(z.classZones||0))} zone${+z.classZones===1?'':'s'}</div></td><td>${link(z.law,r.home,z.label)}<div class=muted>${esc(z.status||'')}${z.classCentral||z.central?', its central law':', its law that reached the largest size'} · ${esc(num(z.classLaws||0))} law${+z.classLaws===1?'':'s'}</div></td><td class=top-zone-class>${z.found?`<b>${esc(z.found)}</b>`:'<span class=muted>not classed</span>'}${z.classSaid?`<div class=muted>${esc(z.classSaid)}</div>`:''}${z.classParked?'<span class="dex-chip warn">parked</span>':''}</td><td><b>${esc(z.class||'not classed')}</b><div class=top-zone-terms>${grammar?grammar.html(z.terms||[]):''}</div><div class=muted>${esc(z.dynamics||'')}</div></td><td class=top-n>${z.recorded_to?reachLink(z.recorded_by||z.law,r.home,z.recorded_to,'the dex',num(z.recorded_to)):'<span class=muted>none</span>'}</td><td class=top-n>${z.here_to?`<b>${reachLink(z.here_by||z.law,r.home,z.here_to,'this folder',num(z.here_to))}</b>`:'<span class=muted>not run here</span>'}${verified(z)}${againCell(z.runAgain)}</td><td class=top-zone-box>${box(z)}</td></tr>`).join('')}
  function boardAgain(){
    const r=(data||{}).register;if(!r)return;
    const body=document.getElementById('topBoardBody');
    if(body)SYS.patchHtml(body,boardBody(boardShown(boardRows(r)),r))}
  function put(id,html){const el=document.getElementById(id);if(el)SYS.patchHtml(el,html)}
  function render(d){
    data=d||data;const x=data||{};
    if(x.error||x.focus===false){put('topRegister',`<div class=empty>${esc(x.error||'no focus in this folder: start the study first')}</div>`);return}
    put('topRegister',againLine(x)+registerZones(x));wire()}
  function sortBy(key){
    const col=BOARD.find(c=>c.key===key);if(!col||col.sort===false)return;
    const next=SYS.tableNextSort({key:board.sort,dir:board.dir},key,col.num?-1:1);board.sort=next.key;board.dir=next.dir
    if(data)put('topRegister',againLine(data)+registerZones(data))}
  function filterBy(key,value){board.filter[key]=String(value||'');boardAgain()}
  function wire(){
    if(wired)return;const root=document.getElementById('gsdTop');if(!root)return;wired=true;
    root.addEventListener('input',e=>{const f=e.target&&e.target.getAttribute&&e.target.getAttribute('data-top-filter');if(f)filterBy(f,e.target.value)});
    root.addEventListener('click',e=>{const s=e.target.closest&&e.target.closest('[data-top-sort]');if(s)sortBy(s.getAttribute('data-top-sort'))})}
  const resource=SYS.liveResource({endpoint:'/api/focus/top',current:()=>data,accept:v=>data=v,onError:v=>note=v,hasNote:()=>note,render:()=>render(data)});
  const refresh=resource.refresh;
  window.GSD_TOP={refresh,render,sortBy,filterBy,board,boardRows,boardShown,get data(){return data},set data(v){data=v}};
})();
(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc, MAP=window.GSD_MAP, AGAIN_MS=30000;
  let data=null, note='', wired=false;
  const num=v=>v==null?'-':Number(v).toLocaleString('en-US');
  const LAWS=[
    {key:'name',label:'law',title:'a press opens the law with every plot the dex has of it'},
    {key:'terms',label:'its terms',title:'what its energy counts'},
    {key:'words',label:'its eight starts',title:'what each start became at the largest size the dex read it at from its starts: empty, random, square, triangular, cubic, bcc, fcc, 4D; filter by a start and its word, as in square: kept'},
    {key:'at',label:'from its starts to N=',num:true,title:'the largest size the dex holds a reading of every start at'},
    {key:'read_to',label:'read to N=',num:true,title:'the largest size the dex holds any reading at'},
    {key:'here_to',label:'run here to N=',num:true,title:'the largest size this folder has read the law at itself'},
    {key:'zone',label:'zone',num:true,title:'the zone of the dex it stands in'},
    {key:'class',label:'its zone\u2019s class',title:'the class of its zone in words'}];
  const board={sort:'at',dir:-1,filter:{}};
  const nameOf=l=>l.name||SYS.lawName(l.law);
  const TEXT={name:l=>`${nameOf(l)} ${l.law}`,terms:l=>(l.terms||[]).join(' '),words:l=>`${l.words||''} ${MAP.classWords(l.words)}`,at:l=>`${num(l.at)} ${l.at||''}`,read_to:l=>`${num(l.read_to)} ${l.read_to||''}`,
    here_to:l=>l.here_to?`${num(l.here_to)} ${l.here_to}`:'not run here',zone:l=>l.zone==null?'':String(l.zone),class:l=>l.class||''};
  function shown(){
    const col=LAWS.find(c=>c.key===board.sort)||LAWS[3];
    return SYS.tableSort(SYS.tableFilter((data&&data.laws)||[],TEXT,board.filter),{value:col.num?(l=>l[col.key]):TEXT[col.key],numeric:!!col.num,direction:board.dir,tie:(a,b)=>String(a.law).localeCompare(String(b.law))})}
  const cell={name:l=>`<a class="candidate-link map-law" href="${esc(SYS.lawHref(l.law,data.campaign))}">${esc(nameOf(l))}</a>`,
    terms:l=>(l.terms||[]).map(t=>window.GSD_TERMS?window.GSD_TERMS.label(t):t).map(esc).join(', '),
    words:l=>l.words?MAP.classStrip(l.words):'<span class=muted>its chain from empty alone</span>',class:l=>esc(l.class||'')};
  const body=rows=>rows.length?SYS.tableRows(rows,LAWS,(l,c)=>`<td>${(cell[c.key]||(x=>esc(c.num&&c.key!=='zone'?num(x[c.key]):x[c.key]==null?'-':x[c.key])))(l)}</td>`,l=>` data-key="${esc(l.law)}"`):`<tr><td colspan=${LAWS.length} class=muted>no law holds what the filters ask</td></tr>`;
  function table(){
    if(note&&!data)return `<div class=empty>${esc(note)}</div>`;
    if(!data||!(data.laws||[]).length)return '<div class=empty>no dex read in or written here yet</div>';
    const head=LAWS.map(c=>`<th title="${esc(c.title)}"><button type=button class=top-sort data-laws-sort="${c.key}">${esc(c.label)}<span class=top-sort-arrow>${SYS.tableArrow(c.key===board.sort,board.dir)}</span></button></th>`).join('');
    const filters=LAWS.map(c=>`<th class=top-filter-cell><input type=search class=top-filter data-laws-filter="${c.key}" placeholder="filter" value="${esc(board.filter[c.key]||'')}" aria-label="filter ${esc(c.label)}"></th>`).join('');
    return SYS.tableHtml({attributes:' class="top-register top-board map-laws" id=mapLawsTable',head,extraHead:`<tr class=top-filters>${filters}</tr>`,body:body(shown()),bodyAttributes:' id=mapLawsBody'})}
  function counted(){const el=document.getElementById('mapLawsCount'),all=((data&&data.laws)||[]).length,now=all?shown().length:0;if(el)el.textContent=all?(now<all?`(${num(now)} of ${num(all)})`:`(${num(all)})`):''}
  function ends(x){const by={};Object.entries(x.starts||{}).forEach(([start,end])=>{(by[end]=by[end]||[]).push(MAP.startName(start))});return Object.entries(by).map(([end,starts])=>`${end}: ${starts.length===8?'every start':starts.join(', ')}`).join('; ')}
  const retired=()=>((data&&data.laws)||[]).filter(l=>l.retired);
  function retiredPage(){
    const rows=retired(),said=(data&&data.retired)||{};
    if(!rows.length)return '<div class=empty>no law is kept as a record only yet</div>';
    const waiting=rows.filter(l=>!l.retired.again).length;
    return `<p class=muted>${esc(said.said||'')}</p>${waiting>1?`<div class=toolbar><button type=button class=gsd-control data-admin-write data-map-do=bring_back title="their records stay as they are; each runs again from its starts, and is judged anew when its new reading is in">run all ${num(waiting)} again</button></div>`:''}`
      +SYS.tableHtml({attributes:' class="top-register map-laws" id=mapRetiredTable',head:`<th>law</th><th>its terms</th><th title="the archive: no space probe read it at N=${num(said.n)} or above; a record only: every start that came to N=${num(said.n)} ended with nothing left to read">why it is not run</th><th></th>`,
        body:rows.map(l=>`<tr data-key="retired-${esc(l.law)}"><td>${cell.name(l)}</td><td>${cell.terms(l)}</td><td>${l.retired.kind==='archive'||l.retired.read===false?'<b>archive</b>: ':''}${esc(ends(l.retired)||l.retired.why||'')}</td><td>${l.retired.again?`<span class=muted>to run again, asked ${esc(SYS.clockLocal(l.retired.again))}</span>`:`<button type=button class=chip data-admin-write data-map-do=bring_back data-map-law="${esc(l.law)}" title="its record stays as it is; it runs again from its starts, and is judged anew when its new reading is in">run again</button>`}</td></tr>`).join('')})}
  function renderRetired(){const el=document.getElementById('mapRetired');if(!el)return;SYS.patchHtml(el,retiredPage());const count=document.getElementById('mapRetiredCount'),n=retired().length;if(count)count.textContent=n?`(${num(n)} of ${num(data.laws.length)})`:''}
  function render(){const el=document.getElementById('mapLaws');if(!el)return;SYS.patchHtml(el,table());counted();renderRetired();wire()}
  function sortBy(key){const col=LAWS.find(c=>c.key===key);if(!col)return;const next=SYS.tableNextSort({key:board.sort,dir:board.dir},key,col.num?-1:1);board.sort=next.key;board.dir=next.dir;render()}
  function filterBy(key,value){board.filter[key]=String(value||'');const el=document.getElementById('mapLawsBody');if(el)SYS.patchHtml(el,body(shown()));counted()}
  function wire(){
    if(wired)return;const root=document.getElementById('mapLaws');if(!root)return;wired=true;
    root.addEventListener('input',e=>{const key=e.target&&e.target.getAttribute&&e.target.getAttribute('data-laws-filter');if(key)filterBy(key,e.target.value)});
    root.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-laws-sort]');if(b)sortBy(b.getAttribute('data-laws-sort'))})}
  const resource=SYS.liveResource({endpoint:'/api/focus/dex-laws',current:()=>data,accept:v=>{data=v;note=''},onError:v=>note=v,hasNote:()=>false,render});
  let asked=-Infinity;
  function refresh(force=false){const now=Date.now(),empty=!((data&&data.laws)||[]).length,open=['dexFoldLaws','dexFoldRetired'].some(id=>(document.getElementById(id)||{}).open);if(!force&&!empty&&(now-asked<AGAIN_MS||!open))return Promise.resolve();asked=now;return resource.refresh(force)}
  window.GSD_LAWS={refresh,render,sortBy,filterBy,shown,board,get data(){return data},set data(v){data=v}};
})();
(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc, MAP=window.GSD_MAP, AGAIN_MS=30000;
  let data=null, note='', wired=false, asked=-Infinity;
  const pick={before:'',after:''};
  const num=v=>v==null?'-':Number(v).toLocaleString('en-US');
  const MOST=8, SHORT={nothing:'nothing changed',changed:'it changed',few:'too early to say',broken:'stop: the old runs do not come out the same'};
  const of=(k,n)=>`${num(k)} of ${num(n)}`;
  const link=law=>`<a class="candidate-link map-law" href="${esc(SYS.lawHref(law,null))}">${esc((data.names||{})[law]||SYS.lawName(law))}</a>`;
  const word=w=>w==null?'at rest':esc(w);
  const table=(id,heads,rows)=>rows.length?SYS.tableHtml({attributes:` class="top-register land-table" id=${id}`,head:heads.map(([said,title])=>`<th title="${esc(title||'')}">${esc(said)}</th>`).join(''),body:rows.join('')}):'';
  function choices(){
    const one=(side,said)=>`<label>${said} <select data-land-side="${side}">${(data.dexes||[]).map(name=>`<option value="${esc(name)}"${name===data[side]?' selected':''}>${esc(name)}</option>`).join('')}</select></label>`;
    return (data.dexes||[]).length>1?`<div class="toolbar land-choice">${one('before','before')} ${one('after','after')}</div>`:''}
  function waiting(){
    if(data.state==='running')return `<div class=land-wait>comparing the two dexes${data.what?`: ${esc(data.what)}`:''} ${MAP.lawBar({planned:100,done:100*(+data.share||0)},'how far the comparison is, by the time the last one took')} ${esc(Math.round(100*(+data.share||0)))}%, about ${esc(SYS.duration(Math.max(1,Math.round(+data.left||0)),'budget'))} left</div>`;
    if(data.state==='failed')return `<div class="empty warn">not compared: ${esc(data.why||'')}</div>`;
    return `<div class=empty>${esc(data.why||'two dexes are needed')}</div>`}
  function sizes(m){return table('landSizes',[['N'],['laws read both ways','laws both dexes hold a reading of at this size, from runs of like length'],['of them moved','at least one start ends in another word'],['new seeds alone move','laws read twice under the same rules, on wholly other seeds: how many moved by chance'],['starts'],['of them moved'],['left out','one of the two runs was at least twice as long as the other, which moves words by itself']],
    Object.entries(m.by_n||{}).map(([n,at])=>`<tr${+n===+m.at?' class=land-lead title="the size the answer is read at: where chance moves the fewest laws"':''}><td>${num(n)}</td><td>${num(at.words.laws)}</td><td>${num(at.words.laws_moved)}</td><td>${of(at.words.chance.laws_moved,at.words.chance.laws)}</td><td>${num(at.words.starts)}</td><td>${num(at.words.starts_moved)}</td><td>${num(at.longer.laws)}</td></tr>`))}
  function fresh(m){
    const c=m.combinations||{},d=m.dimensions||{};
    return table('landFresh',[['not in the earlier dex: what the eight starts end as'],['laws']],(c.fresh||[]).map(x=>`<tr><td>${MAP.classStrip(x.words)} <span class=muted>${esc(MAP.classWords(x.words))}</span></td><td>${x.laws.slice(0,MOST).map(link).join(', ')}${x.laws.length>MOST?` and ${num(x.laws.length-MOST)} more`:''}${x.first?' <span class=muted>first read in the later dex</span>':''}</td></tr>`))
      +table('landDimensions',[['a dimension far from every earlier one'],['start'],['d_s'],['d_V']],(d.found||[]).map(x=>`<tr><td>${link(x.law)}${x.first?' <span class=muted>first read in the later dex</span>':''}</td><td>${esc(MAP.startName(x.start))}</td><td>${x.d_s==null?'-':esc(Number(x.d_s).toFixed(2))}</td><td>${x.d_V==null?'-':esc(Number(x.d_V).toFixed(2))}</td></tr>`))
      +table('landGone',[['seen before and not after, in the laws read both ways'],['laws before']],(c.gone||[]).map(x=>`<tr><td>${MAP.classStrip(x.words)} <span class=muted>${esc(MAP.classWords(x.words))}</span></td><td>${num(x.laws)}</td></tr>`))}
  function moved(m){
    const term=x=>(x.added||[]).map(t=>`${esc(t.op)} ${esc(t.c0)}`).join(', ');
    return table('landWays',[['from'],['to'],['starts'],['laws']],(m.ways||[]).map(x=>`<tr><td>${word(x.from)}</td><td>${word(x.to)}</td><td>${num(x.starts)}</td><td>${num(x.laws)}</td></tr>`))
      +table('landMoved',[['law'],['N'],['its starts that moved'],...(m.moved||[]).some(x=>(x.added||[]).length)?[['the new term']]:[]],(m.moved||[]).map(x=>`<tr data-key="${esc(x.law)}-${esc(x.n)}"><td>${link(x.law)}</td><td>${num(x.n)}</td><td>${x.starts.map(([s,a,b])=>`${esc(MAP.startName(s))}: ${word(a)} \u2192 ${word(b)}`).join(', ')}</td>${term(x)?`<td>${term(x)}</td>`:''}</tr>`))}
  function longer(m){return table('landLonger',[['moved, one of its two runs at least twice as long: not counted above'],['N'],['moves a node, before and after'],['its starts that moved']],(m.longer||[]).map(x=>`<tr data-key="longer-${esc(x.law)}-${esc(x.n)}"><td>${link(x.law)}</td><td>${num(x.n)}</td><td>${num((x.ran||[])[0])}, ${num((x.ran||[])[1])}</td><td>${x.starts.map(([s,a,b])=>`${esc(MAP.startName(s))}: ${word(a)} \u2192 ${word(b)}`).join(', ')}</td></tr>`))}
  function differ(m){return table('landDiffer',[['a run that does not repeat'],['N'],['seed'],['start'],['what differs: before, after']],((m.zero||{}).differ||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${num(x.n)}</td><td>${esc(x.seed)}</td><td>${esc(MAP.startName(x.start))}</td><td>${Object.entries(x.what||{}).map(([k,v])=>`${esc(k.replace(/_/g,' '))} ${esc(v[0])}, ${esc(v[1])}`).join('; ')}</td></tr>`))}
  function difference(m){
    const d=m.difference;if(!d)return '';
    const drawn=x=>x.from?esc(x.from):'<span class=muted>-</span>';
    const kind=c=>c==null?'<span class=muted>no class</span>':esc(c);
    const said=w=>w==null?'<span class=muted>not read</span>':esc(w);
    const cell=c=>c?`${esc(Number(c[0]).toPrecision(4))} <span class=muted>&plusmn; ${esc(Number(c[1]).toPrecision(2))}</span>`:'-';
    return `<h3 class=land-diff title="every law, start and probe value that differs between the two dexes, each listed; nothing here is judged against chance">every difference, law by law</h3>`
      +table('landIn',[['in the later dex alone'],['drawn as','the law\'s first code: the study and campaign that drew it'],['read to N'],['class']],(d.laws_in||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${drawn(x)}</td><td>${num(x.read_to)}</td><td>${kind(x.class)}</td></tr>`))
      +table('landOut',[['in the earlier dex alone'],['drawn as'],['read to N'],['why it is not in the later one']],(d.laws_out||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${drawn(x)}</td><td>${num(x.read_to)}</td><td>${esc(x.why)}</td></tr>`))
      +table('landDeeper',[['read to a larger size'],['from N'],['to N']],(d.deeper||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${num(x.from)}</td><td>${num(x.to)}</td></tr>`))
      +table('landClasses',[['of another class'],['before'],['after']],(d.classes||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${kind(x.was)}</td><td>${kind(x.now)}</td></tr>`))
      +table('landWords',[['a start that ends otherwise','at a size both dexes read'],['N'],['start'],['before'],['after']],(d.words||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${num(x.n)}</td><td>${esc(MAP.startName(x.start))}</td><td>${said(x.was)}</td><td>${said(x.now)}</td></tr>`))
      +table('landNumbers',[['a probe value that moved','by more than three of its errors, the start ending in the same word'],['N'],['start'],['probe'],['before'],['after']],(d.numbers||[]).map(x=>`<tr><td>${link(x.law)}</td><td>${num(x.n)}</td><td>${esc(MAP.startName(x.start))}</td><td>${esc(x.probe)}</td><td>${cell(x.was)}</td><td>${cell(x.now)}</td></tr>`))}
  function page(){
    if(note&&!data)return `<div class=empty>${esc(note)}</div>`;
    if(!data)return '<div class=empty>the comparison arrives with the page</div>';
    const m=data.state==='ready'?data.made:null;
    if(!m)return choices()+waiting();
    const state=(m.verdict||{}).state;
    return `${choices()}<p class="land-said land-${esc(state)}">${esc(m.headline)}</p><ul class=land-lines>${(m.lines||[]).map(l=>`<li>${esc(l)}</li>`).join('')}</ul>${state==='broken'?differ(m):fresh(m)+sizes(m)+moved(m)+longer(m)+difference(m)}`}
  function summary(){
    const el=document.getElementById('mapLandscapeSaid');if(!el)return;
    el.textContent=!data?'':data.state==='ready'?`(${SHORT[((data.made||{}).verdict||{}).state]||''}: ${data.before} and ${data.after})`:data.state==='running'?'(comparing\u2026)':''}
  function render(){const el=document.getElementById('mapLandscape');if(!el)return;SYS.patchHtml(el,page());summary();wire()}
  function choose(side,name){pick.before=side==='before'?name:(data&&data.before)||'';pick.after=side==='after'?name:(data&&data.after)||'';return refresh(true)}
  function wire(){
    if(wired)return;const root=document.getElementById('mapLandscape');if(!root)return;wired=true;
    root.addEventListener('change',e=>{const side=e.target&&e.target.getAttribute&&e.target.getAttribute('data-land-side');if(side)choose(side,e.target.value)})}
  const endpoint=()=>`/api/focus/landscape${pick.before||pick.after?`?before=${encodeURIComponent(pick.before)}&after=${encodeURIComponent(pick.after)}`:''}`;
  const resource=SYS.liveResource({endpoint,current:()=>data,accept:v=>{data=v;note=''},onError:v=>note=v,hasNote:()=>false,render});
  function refresh(force=false){const now=Date.now(),going=data&&(data.state==='running'||data.state==='waiting');if(!force&&data&&!going&&now-asked<AGAIN_MS)return Promise.resolve();asked=now;return resource.refresh(force)}
  window.GSD_LANDSCAPE={refresh,render,choose,endpoint,get data(){return data},set data(v){data=v}};
})();
