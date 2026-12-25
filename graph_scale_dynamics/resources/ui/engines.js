(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc;
  const num=v=>Number(v).toLocaleString('en-US');
  const long=s=>SYS.duration(s,'long'), hours=s=>SYS.duration(s,'dex-hours');
  let held=null,size=null,second=0,ticks={},bench=null,said='',acting=false;
  const SORT={key:'class',dir:1},GOING_MS=2000,STILL_MS=15000;
  function seconds(v){return v==null?'':v<0.0995?`${Math.round(1000*v)} ms`:v<10?`${(+v).toFixed(2)} s`:v<120?`${(+v).toFixed(1)} s`:long(v)}
  function memory(b){return b==null?'':b<1048576?'under 1 MB':`${Math.round(b/1048576)} MB`}
  function times(v){return v==null?'':v>=10?`${Math.round(v)}×`:v>=0.1?`${(+v).toFixed(2)}×`:`1/${Math.round(1/v)}`}
  function engines(d){return (d&&d.engines)||[]}
  function sizesAsked(d){const n=size||d.first;return [n,...(second&&second!==n?[second]:[])].sort((x,y)=>x-y)}
  function isTicked(d,e){return e.available&&(ticks[e.engine]??(e.main&&!(e.slow_from&&Math.max(...sizesAsked(d))>e.slow_from)))}
  function chosen(d){return engines(d).filter(e=>isTicked(d,e)).map(e=>e.engine)}
  function sizesSaid(ns){return (ns||[]).map(n=>`N=${num(n)}`).join(ns.length===2?' and ':', ')}
  function costOf(d,names){
    const by=names.map(name=>[name,0]);
    let seeds=0;
    for(const n of sizesAsked(d)){
      const c=(d.costs||{})[String(n)];
      if(!c)return null;
      seeds+=c.seeds_core_seconds;
      by.forEach(one=>{one[1]+=c.by_engine[one[0]]||0})}
    const core=seeds+by.reduce((s,[,v])=>s+v,0);
    return {core,wall:core/Math.max(1,d.workers||1),most:by.slice().sort((a,b)=>b[1]-a[1])[0]}}
  function shownName(d,name){return (engines(d).find(e=>e.engine===name)||{}).shown||name}
  function why(e){
    if(e.available)return `${e.written_in}${e.covers?`; it runs only the laws made of its ${e.covers} terms`:''}`;
    return e.runs_here===false?`this processor lacks ${(e.needs||[]).join(', ')}`:'not built on this host'}
  function leftOut(d){
    const w=d.without||[];
    if(!w.length)return '';
    return `<div class=muted>Left out: ${w.map(c=>`<a class=cls-link data-gsd-page="classes" href="${esc(SYS.route('/class/'+c))}">C${esc(c)}</a>`).join(', ')}. ${w.length===1?'Its laws are':'Their laws are'} in the dex's archive, or run in no campaign here: a law brought back on its own page puts its class in the next bench.</div>`}
  function whose(d){
    const all=d.of_classes>d.classes?`The central laws of the <b>top ${num(d.classes)}</b> of ${num(d.of_classes)} classes`:d.classes===1?'The central law of the <b>one class</b> that runs here':`The central laws of <b>all ${num(d.classes)} classes</b> that run here`;
    return `${all}${d.stand_ins?` (for ${num(d.stand_ins)} of them the best other law, the central one not running here)`:''}`}
  function costText(d,names){
    const c=costOf(d,names),sizes=sizesAsked(d),runs=d.classes*d.starts*sizes.length;
    if(!c)return '';
    const share=c.most&&c.core?Math.round(100*c.most[1]/c.core):0,slow=engines(d).filter(e=>e.main&&e.available&&!isTicked(d,e)&&e.slow_from&&sizes[sizes.length-1]>e.slow_from);
    return `${whose(d)}, one new seed each at ${esc(sizesSaid(sizes))}, from ${num(d.starts)} starts: ${num(runs)} runs for the dex. About <b>${esc(long(c.wall))}</b> on ${num(d.workers)} workers (${esc(hours(c.core))} of processor time${share>50?`, ${share}% of it ${esc(shownName(d,c.most[0]))}`:''}).${slow.length?` ${slow.map(e=>`${esc(e.shown)} is left out above N=${num(e.slow_from)} for its time: tick it to have it`).join('. ')}.`:''}`}
  function askHtml(d){
    if(!d.classes)return `<div class=empty>no class of the dex has a law this folder runs: a bench can start once the dex written here has classes</div>`;
    const n=size||d.first,names=chosen(d),option=(s,on)=>`<option value="${s}"${on?' selected':''}>N=${num(s)}</option>`;
    const boxes=engines(d).map(e=>`<label class="eng-tick${e.available?'':' off'}" title="${esc(why(e))}"><input type=checkbox data-engine="${esc(e.engine)}"${isTicked(d,e)?' checked':''}${e.available?'':' disabled'}> ${esc(e.shown)}</label>`).join('');
    return `<div class=eng-ask><label>size <select id=engineSize class=gsd-control>${(d.sizes||[]).map(s=>option(s,s===n)).join('')}</select></label><label>and <select id=engineSecond class=gsd-control title="a second size to set beside it"><option value="0">no second size</option>${(d.sizes||[]).filter(s=>s!==n).map(s=>option(s,s===second)).join('')}</select></label>${boxes}<button type=button class=gsd-control id=engineStart${acting||!names.length?' disabled':''}>start the bench</button></div>
      <div class=eng-cost>${names.length?costText(d,names):'choose one engine or more'}</div>${leftOut(d)}`}
  function goingHtml(d,b){
    const now=(b.running||[]).slice(0,4).map(r=>`${esc(SYS.lawName(r.law))} at N=${num(r.n)}`).join(', ');
    return `<div>Bench ${num(b.number)}, ${esc(sizesSaid(b.sizes))}: <b>${num(b.runs.done)} of ${num(b.runs.of)}</b> runs done.${b.left_seconds!=null?` About ${esc(long(b.left_seconds))} left.`:''}</div>${SYS.progressBar({classes:'dex-phase-bar live',fraction:Math.max(0,Math.min(1,b.share||0)),decimals:1})}
      <div class=muted>${now?`now: ${now}${b.running.length>4?` and ${num(b.running.length-4)} more`:''}`:'its first runs take the next free workers'}</div>
      <div class=eng-ask><button type=button class=gsd-control id=engineStop${acting?' disabled':''}>stop the bench</button> <span class=muted>the seeds already made stay in the dex</span></div>`}
  function sameCell(e){
    if(!e.runs)return '';
    if(e.same===e.runs)return `<span class=eng-same>all ${num(e.runs)}</span>`;
    return `<b class=bad title="${esc(e.apart.map(a=>`${SYS.lawName(a.law)}, N=${num(a.n)}, ${a.start}`).join('; '))}">${num(e.runs-e.same)} of ${num(e.runs)} differ</b>`}
  function notRun(e){return [e.outside?`${num(e.outside)} outside its terms`:'',e.stopped?`${num(e.stopped)} stopped`:'',e.errors.length?`failed: ${e.errors[0]}`:''].filter(Boolean).join('; ')}
  function resultHtml(d,b){
    const ran=b.engines.filter(e=>e.runs).sort((x,y)=>(x.times_rust&&y.times_rust?y.times_rust-x.times_rust:x.each-y.each)),none=b.engines.filter(e=>!e.runs);
    if(!ran.length)return `<div class=empty>${b.going?'the first engines are still running':'no engine finished a run in this bench'}</div>`;
    const sizes=b.sizes.length>1?b.sizes:[],slowest=Math.max(...ran.map(e=>e.each)),probes=b.seeds.probes_each;
    const row=e=>`<tr data-key="e${esc(e.engine)}"><td><b>${esc(e.shown)}</b>${notRun(e)?`<small>${esc(notRun(e))}</small>`:''}</td><td class=eng-num><b>${esc(times(e.times_rust))}</b></td><td class=eng-num>${esc(seconds(e.each))}${SYS.progressBar({classes:'eng-bar',fraction:e.each/slowest,decimals:1})}</td><td class=eng-num>${probes==null?'':esc(seconds(e.each+probes))}</td>${sizes.map(n=>{const at=(e.sizes||{})[String(n)];return `<td class=eng-num>${at?`${esc(seconds(at.each))}<small>${esc(times(at.times_rust))}</small>`:''}</td>`}).join('')}<td class=eng-num>${esc(seconds(e.seconds))}</td><td class=eng-num>${esc(memory(e.peak_bytes))}</td><td>${sameCell(e)}</td></tr>`;
    return `<table class="cls-table eng-table"><thead><tr><th>engine</th><th title="Rust's processor time over this engine's, on the runs both made">speed, Rust is 1</th><th title="processor time of one seed's chain, the mean over every start${sizes.length?' and size':''}">a chain</th><th title="the chain and the reading of its probes, which is the same work for every engine${probes==null?'':`: ${seconds(probes)} here`}">a seed in the dex</th>${sizes.map(n=>`<th title="the mean chain at this size, and the speed against Rust there">N=${num(n)}</th>`).join('')}<th title="processor time of all its runs">in all</th><th title="the most memory a run took beyond what its process held before it">memory</th><th title="the engine's graph and record against the seed's own, to the last bit">same as the seed</th></tr></thead><tbody>${ran.map(row).join('')}</tbody></table>
      ${none.length?`<div class=muted>${none.map(e=>`${esc(e.shown)}: no run${notRun(e)?` (${esc(notRun(e))})`:''}`).join('; ')}</div>`:''}
      <div class=eng-seeds><b>${num(b.seeds.made)}</b> new run${b.seeds.made===1?'':'s'} made, each one start of a law's new seed, <b>${num(b.seeds.read)}</b> read by the probes and counted in the dex${b.seeds.failed?`; <b class=bad>${num(b.seeds.failed)} failed</b>`:''}.</div>`}
  function lawCols(b){
    return [{key:'class',label:'class',num:true,get:r=>r.class},{key:'law',label:'law',get:r=>SYS.lawName(r.law)},{key:'seed',label:'seed',num:true,get:r=>r.seed,title:'the seed the bench gave this law: a seed its record does not hold'},
      {key:'done',label:'runs',num:true,get:r=>r.done},...b.engines.map(e=>({key:'e:'+e.engine,label:e.shown,num:true,get:r=>r.seconds[e.engine]??null,title:"processor time of this law's runs, all sizes and starts"})),{key:'same',label:'same',get:r=>r.same?'yes':'no'}]}
  function lawsHtml(d,b){
    const rows=b.laws.filter(r=>r.done);
    if(!rows.length)return '';
    const cols=lawCols(b),col=cols.find(c=>c.key===SORT.key)||cols[0];
    const sorted=SYS.tableSort(rows,{value:col.get,numeric:!!col.num,direction:SORT.dir,tie:(x,y)=>x.class-y.class});
    const head=cols.map(c=>{const on=col.key===c.key;return `<th${c.title?` title="${esc(c.title)}"`:''} aria-sort="${on?(SORT.dir>0?'ascending':'descending'):'none'}"><button type=button class=top-sort data-eng-sort="${esc(c.key)}">${esc(c.label)}${SYS.tableArrow(on,SORT.dir)}</button></th>`}).join('');
    const row=r=>`<tr data-key="l${esc(r.law)}"><td><a class=cls-link data-gsd-page="classes" href="${esc(SYS.route('/class/'+r.class))}">C${esc(r.class)}</a></td><td><a class="candidate-link" href="${esc(SYS.lawHref(r.law))}" title="${esc(SYS.lawNameTitle(r.law))}">${esc(SYS.lawName(r.law))}</a>${r.centre?'':' <small title="the class\'s central law does not run here">not its centre</small>'}</td><td class=eng-num>${num(r.seed)}</td><td class=eng-num>${num(r.done)}</td>${b.engines.map(e=>`<td class=eng-num>${esc(seconds(r.seconds[e.engine]))}</td>`).join('')}<td>${r.same?'yes':'<b class=bad>no</b>'}</td></tr>`;
    return `<details class=dex-fold id=engineLaws><summary>class by class <span class=muted>${num(rows.length)}</span></summary><table class="cls-table eng-table"><thead><tr>${head}</tr></thead><tbody>${sorted.map(row).join('')}</tbody></table></details>`}
  function hereHtml(d){
    const row=e=>`<tr data-key="h${esc(e.engine)}"><td><b>${esc(e.shown)}</b></td><td>${esc(e.written_in)}</td><td>${esc(e.best||'')}</td><td>${e.reference?'the reference':e.default?'runs the fleet':''}</td><td>${e.covers?`${num(e.covers)} terms`:'every term'}</td><td>${(e.draws||[]).map(x=>`<span title="${esc((((d.random_source||{}).sources)||{})[x]||'')}">${esc(x)}</span>`).join(', ')}</td><td>${e.available?'yes':`<span class=warn>${esc(why(e))}</span>`}</td><td><code>${esc(e.fingerprint||'')}</code></td></tr>`;
    return `${d.lead?`<p class=muted>${esc(d.lead)}</p>`:''}<table class="cls-table eng-table"><thead><tr><th>engine</th><th>written in</th><th>best for</th><th></th><th>runs</th><th>draws its random numbers from</th><th>on this host</th><th>fingerprint</th></tr></thead><tbody>${engines(d).map(row).join('')}</tbody></table>${d.random_source?`<p class=muted title="${esc(d.random_source.said)}">This folder\u2019s study draws from <b>${esc(d.random_source.source)}</b>: ${esc(d.random_source.sources[d.random_source.source])}. A design names another with limits.draws_from.</p>`:''}`}
  function skippingHtml(d){
    const s=d.skipping;
    if(!s)return '';
    const row=e=>`<tr data-key="s${esc(e.engine)}"><td><b>${esc(e.shown)}</b></td><td>${esc(e.written_in)}</td><td>${esc(e.best)}</td><td>${esc(e.weak)}</td><td>${esc(e.does)}</td><td title="${esc(e.exactly)}">${esc(e.laws)}</td><td class=eng-num>${num(e.largest)}</td><td>${e.available?'yes':e.lacks.length?`<span class=muted>this processor lacks ${esc(e.lacks.join(', '))}</span>`:'<span class=muted>no C compiler here</span>'}</td><td>${esc(e.fingerprint)}</td></tr>`;
    return `<p class=muted>${esc(s.lead)}</p><table class="cls-table eng-table"><thead><tr><th>engine</th><th>written in</th><th>best for</th><th>weak at</th><th>how it works</th><th>its laws</th><th class=eng-num title="the largest graph it can run; a study\u2019s setting may stop sooner">to N=</th><th>on this host</th><th>fingerprint</th></tr></thead><tbody>${s.engines.map(row).join('')}</tbody></table><p class=muted title="${esc(s.asked?s.asked.said:s.said)}">${s.asked?`This folder\u2019s study lets them take over (<b>${esc(s.asked.setting)}</b>), ${s.asked.from_sweep?`from sweep ${num(s.asked.from_sweep)} on`:'from the first move on'} at the soonest. A run\u2019s own page says which made which sweeps.`:'No study of this folder asks for them: its own engine makes every move.'}</p>`}
  function put(id,html){const host=document.getElementById(id);if(host)SYS.patchHtml(host,html);return host}
  function render(){
    const d=held;
    if(!d)return;
    if(d.error){put('enginesAsk',`<div class="empty warn">the engines could not be read: ${esc(d.error)}</div>`);return}
    const b=d.bench,going=b&&b.going;
    const ask=put('enginesAsk',(going?goingHtml(d,b):askHtml(d))+(said?`<div class=dxp-said>${esc(said)}</div>`:''));
    const kept=(d.kept||[]).length>1?`<div class=eng-kept>${d.kept.map(k=>`<button type=button class="gsd-control${b&&b.number===k.number?' active':''}" data-bench="${k.number}">${num(k.number)}: ${esc(sizesSaid(k.sizes))}, ${esc(SYS.clockLocal(k.asked_utc,{date:true}))}${k.stopped_utc?', stopped':''}</button>`).join('')}</div>`:'';
    const result=put('enginesResult',b?kept+resultHtml(d,b)+lawsHtml(d,b):'<div class=empty>no bench has run in this folder yet</div>');
    put('enginesHere',hereHtml(d));
    put('enginesSkipping',skippingHtml(d));
    const title=document.getElementById('enginesResultTitle');
    if(title)title.textContent=b?`Bench ${b.number}, ${sizesSaid(b.sizes)}${b.going?', under way':b.stopped_utc?', stopped':''}`:'Results';
    if(ask){
      const one=ask.querySelector('#engineSize'),two=ask.querySelector('#engineSecond'),start=ask.querySelector('#engineStart'),stop=ask.querySelector('#engineStop');
      if(one)one.onchange=()=>{size=+one.value;if(second===size)second=0;render()};
      if(two)two.onchange=()=>{second=+two.value;render()};
      ask.querySelectorAll('[data-engine]').forEach(box=>{box.onchange=()=>{ticks[box.dataset.engine]=box.checked;render()}});
      if(start)start.onclick=begin;
      if(stop)stop.onclick=end}
    if(result){
      result.querySelectorAll('[data-eng-sort]').forEach(button=>{button.onclick=()=>{const key=button.dataset.engSort;if(SORT.key===key)SORT.dir=-SORT.dir;else{SORT.key=key;SORT.dir=key==='class'||key==='law'?1:-1}render()}});
      result.querySelectorAll('[data-bench]').forEach(button=>{button.onclick=()=>{bench=+button.dataset.bench;refresh()}})}}
  async function act(body,words){
    if(acting)return;
    acting=true;said='';render();
    try{said=words((await SYS.postJson('/api/focus',body)).bench);bench=null}
    catch(err){said=String(err&&err.message||err)}
    finally{acting=false}
    await refresh()}
  function begin(){return act({do:'engine_bench',sizes:sizesAsked(held),engines:chosen(held)},done=>`bench ${done.number} has begun: ${done.laws===1?'one law':`${num(done.laws)} laws`}, ${done.laws===1?'its':'their'} runs go before everything else`)}
  function end(){return act({do:'engine_bench_stop'},done=>`bench ${done.number} is stopped: ${done.let_go===1?'one queued run':`${num(done.let_go)} queued runs`} let go`)}
  async function refresh(){
    if(window.GSD_ACTIVE_PAGE!=='engines')return;
    try{held=await SYS.getJson('/api/focus/engines'+(bench==null?'':`?bench=${bench}`))}
    catch(err){if(!held||held.error)held={error:String(err&&err.message||err)};else throw err}
    render()}
  SYS.every('engines',refresh,{rest:()=>held&&held.bench&&held.bench.going?GOING_MS:STILL_MS});
  window.GSD_ENGINES={refresh,render,times,seconds,begin,end};
})();
