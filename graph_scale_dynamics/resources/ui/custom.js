(function(){
  const SYS=window.GSD_SYSTEM, TERMS=window.GSD_TERMS, esc=SYS.esc;
  const num=v=>Number(v).toLocaleString('en-US'), fine=v=>String(+Number(v).toPrecision(12));
  const GOING_MS=3000,STILL_MS=15000,CHECK_AFTER_MS=250;
  const SCALE_SAID={one:'the same at every N',log_N:'times ln N',inv_log_N:'over ln N',inv_N:'over N',inv_sqrt_N:'over the root of N',power:'times N to a power'};
  const START_NAME={given:'random',triangular:'triangular',square:'square',empty:'empty',cubic:'cubic',bcc:'BCC',fcc:'FCC',tesseract:'tesseract'};
  let held=null,asked=undefined,draft=null,base=null,check=null,checking=0,said='',acting=false,timer=null;
  let sizes=null,starts=null,seeds=1,film=true,note='';

  function lawAsked(){return (new URLSearchParams(location.search).get('law')||'').trim()}
  function copy(v){return JSON.parse(JSON.stringify(v))}
  function same(a,b){return a.op===b.op&&JSON.stringify(a.params||{})===JSON.stringify(b.params||{})}
  function before(term){return base&&base.law?base.spec.terms.find(one=>same(one,term)):null}
  function take(found){base=found.base;draft=copy(found.base.spec);draft.dynamics=draft.dynamics||{};check=null;said='';look()}
  function fromTyped(v){const text=String(v).trim().replace(',','.');return text===''||!Number.isFinite(+text)?null:+text}

  function termRow(term,i){
    const was=before(term),coeff=term.coeff||{},op=(held.operators||[]).find(o=>o.op===term.op)||{params:{}};
    const moved=was&&(was.coeff.c0!==coeff.c0||was.coeff.scale!==coeff.scale||was.coeff.p!==coeff.p);
    const params=Object.entries(op.params).map(([name,[lo,hi]])=>`<label>${esc(name)} <input class="gsd-control cst-num" data-cst-param="${i}:${esc(name)}" value="${esc(term.params[name])}" inputmode=numeric title="a whole number, ${lo} to ${hi}"></label>`).join('');
    return `<tr data-key="t${esc(term.op)}${esc(JSON.stringify(term.params))}"><td>${TERMS.chip(term,{compact:true})}</td><td><input class="gsd-control cst-num" data-cst-weight="${i}" value="${esc(coeff.c0)}" inputmode=decimal title="its weight: below 0 the law wants more of it, above 0 less"></td>
      <td><select class=gsd-control data-cst-scale="${i}">${held.scales.map(s=>`<option value="${esc(s)}"${s===(coeff.scale||'one')?' selected':''}>${esc(SCALE_SAID[s]||s)}</option>`).join('')}</select>${coeff.scale==='power'?` <input class="gsd-control cst-num" data-cst-power="${i}" value="${esc(coeff.p??0)}" inputmode=decimal title="the power of N, ${held.limits.power[0]} to ${held.limits.power[1]}">`:''}</td>
      <td>${params}</td><td class=muted>${!base.law?'':was?(moved?`was ${esc(fine(was.coeff.c0))}${was.coeff.scale!=='one'?` ${esc(SCALE_SAID[was.coeff.scale]||was.coeff.scale)}`:''}`:'as it was'):'new'}</td><td><button type=button class=gsd-control data-cst-drop="${i}">remove</button></td></tr>`}

  function termsHtml(){
    const here=new Set(draft.terms.map(t=>t.op)),gone=base.law?base.spec.terms.map((t,i)=>[t,i]).filter(([t])=>!draft.terms.some(one=>same(one,t))):[];
    const free=(held.operators||[]).filter(o=>!here.has(o.op)||Object.keys(o.params).length);
    return `<table class="cls-table cst-table"><thead><tr><th>term</th><th>weight</th><th>with the size</th><th></th><th></th><th></th></tr></thead><tbody>${draft.terms.map(termRow).join('')||'<tr><td colspan=6 class=muted>no term yet: a law needs one</td></tr>'}</tbody></table>
      <div class=eng-ask><select id=customAdd class=gsd-control><option value="">add a term</option>${free.map(o=>`<option value="${esc(o.op)}">${esc(TERMS.label(o.op))}</option>`).join('')}</select>${gone.map(([t,i])=>`<button type=button class=gsd-control data-cst-back="${i}">put back ${esc(TERMS.label(t.op))} ${esc(TERMS.coeffText(t))}</button>`).join('')}</div>`}

  function dynamicsHtml(){
    const d=draft.dynamics,mix=d.move_mix||{},was=base.law?base.spec.dynamics:null,wasSwap=was?+(was.move_mix||{}).swap||0:null;
    const old=(now,then,text)=>was&&now!==then?` <span class=muted>was ${esc(text(then))}</span>`:'';
    return `<div class=eng-ask><label title="how much a rise in energy is held back: high T lets the graph wander, low T lets it settle. T is 1/beta">T <input class="gsd-control cst-num" id=customT value="${d.beta?esc(fine(1/d.beta)):''}" inputmode=decimal${d.zero_temperature?' disabled':''}></label><label>beta <input class="gsd-control cst-num" id=customBeta value="${esc(d.beta)}" inputmode=decimal${d.zero_temperature?' disabled':''}></label>${old(d.beta,was&&was.beta,b=>`beta ${fine(b)}`)}
      <label title="no rise in energy is ever taken"><input type=checkbox id=customZero${d.zero_temperature?' checked':''}> T=0</label>
      <label title="the share of the moves that swap the ends of two edges, which keeps every degree; the rest is half additions, half removals">swaps <input class="gsd-control cst-num" id=customSwap value="${esc(fine(+mix.swap||0))}" inputmode=decimal></label>${old(+mix.swap||0,wasSwap,fine)}
      <label title="the share of the additions tried between nodes already near each other; 0 tries every pair alike">locality <input class="gsd-control cst-num" id=customLocality value="${esc(fine(+d.locality||0))}" inputmode=decimal></label>${old(+d.locality||0,was?+was.locality||0:0,fine)}</div>`}

  function checkHtml(){
    if(checking&&!check)return '<span class=muted>checking it</span>';
    if(!check)return '';
    if(check.error)return `<span class=warn>it could not be checked: ${esc(check.error)}</span>`;
    if(check.problems.length)return `<span class=warn>not a law yet: ${esc(check.problems.join('; '))}</span>`;
    const own=base.law===check.law;
    return `<b>${esc(SYS.lawName(check.law))}</b> ${own?'<span class=muted>the law you started from, unchanged: saved, it runs one more seed</span>':check.here?`<a class=candidate-link href="${esc(SYS.lawHref(check.law))}">this folder has run this law before</a>`:'<span class=muted>new to this folder</span>'}${check.floor!=null?` <span class=muted title="no graph can have less energy under this law; whether one gets there is what the run shows">no graph goes below ${esc(fine(check.floor))} a node</span>`:''}`}

  function runHtml(){
    const names=Object.keys(held.starts||{}).length?held.starts:START_NAME,every=Object.keys(names),on=starts||every,at=sizes||held.first,ready=check&&!check.error&&!check.problems.length&&!checking;
    return `<div class=eng-ask>${held.sizes.map(n=>`<label class=eng-tick><input type=checkbox data-cst-size="${n}"${at.includes(n)?' checked':''}> N=${num(n)}</label>`).join('')}<label>seeds <select id=customSeeds class=gsd-control>${[1,2,3,4].map(n=>`<option${n===seeds?' selected':''}>${n}</option>`).join('')}</select></label><label class=eng-tick title="each run is visualized once it has settled: made again from its first move to its last and drawn as it goes"><input type=checkbox id=customFilm${film?' checked':''}> visualize each run</label></div>
      <div class=eng-ask>${every.map(s=>`<label class=eng-tick><input type=checkbox data-cst-start="${esc(s)}"${on.includes(s)?' checked':''}> ${esc(START_NAME[s]||names[s]||s)}</label>`).join('')}</div>
      <div class=eng-ask><input id=customNote class="gsd-control cst-note" maxlength=300 placeholder="a note: what you expect of it" value="${esc(note)}"><button type=button class=gsd-control id=customRun data-admin-write=""${!ready||acting||!held.focus||!at.length||!on.length?' disabled':''}>save and run</button> <span class=muted>${held.focus?`${num(at.length*on.length*seeds)} runs, before the fleet's other work`:'this folder has no study under way: a law is run by one'}</span></div>`}

  function filmHtml(law,run){
    const f=run.film,where=`${START_NAME[run.start]||run.start}, N=${num(run.n)}, seed ${run.seed}`;
    if(f&&f.status==='done'){const at=`/api/focus/film?attempt=${encodeURIComponent(f.attempt)}&part=`;
      return `<figure class=cls-film data-key="f${esc(f.attempt)}"><video controls loop muted playsinline preload=none${f.cover?` poster="${esc(SYS.api(at+'cover'))}"`:''} src="${esc(SYS.api(at+'film'))}" title="${esc(where)}, shown by its last frame"></video><figcaption>${esc(where)}<br><span class=muted>${esc(f.end_said||'')}</span><br><a href="${esc(SYS.api(at+'film'))}" download="${esc(f.file||'')}">download</a></figcaption></figure>`}
    const left=f&&((f.left||{}).said||(f.waits||{}).said),state=run.refused?`not visualized: ${run.refused}`:f&&f.status==='removed'?'its video was deleted from the video folder':f&&f.status==='cancelled'?'its video was cancelled':f&&f.error?`not visualized: ${f.error}`:f?`visualizing: ${left||f.status}`:run.status==='done'?(law.films?'run; it is visualized next':'run'):run.status==='leased'?'running now':run.status==='queued'?'waits for a free worker':run.status;
    return `<div class=cst-wait data-key="r${esc(run.n)}${esc(run.start)}${esc(run.seed)}"><b>${esc(where)}</b><br><span class=muted>${esc(state)}</span></div>`}

  function lawHtml(law){
    const from=law.from?`from <a class=candidate-link href="${esc(SYS.lawHref(law.from))}">${esc(SYS.lawName(law.from))}</a>: ${esc((law.changed||[]).join(', '))||'unchanged'}`:'';
    return `<section class=cst-law data-key="l${esc(law.law)}"><div class=eng-ask><a class=candidate-link href="${esc(SYS.lawHref(law.law))}"><b>${esc(SYS.lawName(law.law))}</b></a> <span>${from}</span> <span class=muted>${esc(SYS.clockLocal(law.asked_utc||law.made_utc,{date:true}))}${law.stopped_utc?', stopped':''}</span> <a class=gsd-control href="${esc(SYS.route('/custom?law='+law.law))}" data-cst-open="${esc(law.law)}">customize</a>${law.going?` <button type=button class=gsd-control data-cst-stop="${esc(law.law)}" data-admin-write="">stop</button>`:''}</div>${law.note?`<div class=muted>${esc(law.note)}</div>`:''}<div class=cls-films>${law.runs.map(run=>filmHtml(law,run)).join('')}</div></section>`}

  function put(id,html){const host=document.getElementById(id);if(host)SYS.patchHtml(host,html);return host}
  function each(host,selector,act){if(host)host.querySelectorAll(selector).forEach(act)}

  function drawCheck(){put('customCheck',checkHtml())}
  function drawRun(){
    const host=put('customRunBox',runHtml()+(said?`<div class=dxp-said>${esc(said)}</div>`:''));
    if(!host)return;
    each(host,'[data-cst-size]',box=>{box.onchange=()=>{const now=new Set(sizes||held.first),n=+box.dataset.cstSize;if(box.checked)now.add(n);else now.delete(n);sizes=held.sizes.filter(one=>now.has(one));drawRun()}});
    each(host,'[data-cst-start]',box=>{box.onchange=()=>{const every=Object.keys(Object.keys(held.starts||{}).length?held.starts:START_NAME),now=new Set(starts||every);if(box.checked)now.add(box.dataset.cstStart);else now.delete(box.dataset.cstStart);starts=every.filter(one=>now.has(one));drawRun()}});
    const seed=host.querySelector('#customSeeds'),filmed=host.querySelector('#customFilm'),words=host.querySelector('#customNote'),go=host.querySelector('#customRun');
    if(seed)seed.onchange=()=>{seeds=+seed.value;drawRun()};
    if(filmed)filmed.onchange=()=>{film=filmed.checked};
    if(words)words.oninput=()=>{note=words.value};
    if(go)go.onclick=run}
  function drawLaws(){
    const laws=held.laws||[],host=put('customLaws',laws.length?laws.map(lawHtml).join(''):'<div class=empty>no hand-crafted law in this folder yet</div>');
    each(host,'[data-cst-stop]',b=>{b.onclick=()=>act({do:'craft_stop',law:b.dataset.cstStop})});
    each(host,'[data-cst-open]',a=>{a.onclick=event=>{event.preventDefault();open(a.dataset.cstOpen)}})}
  function drawLaw(){
    const from=put('customFrom',base.law?`<div class=eng-ask>from <a class=candidate-link href="${esc(SYS.lawHref(base.law))}">${esc(SYS.lawName(base.law))}</a> <button type=button class=gsd-control id=customReset>as it was</button></div>`:'<div class=muted>a blank law: open another law\u2019s page and press customize to start from it, or name one here</div>');
    const reset=from&&from.querySelector('#customReset');
    if(reset)reset.onclick=()=>{draft=copy(base.spec);drawLaw();look()};
    const terms=put('customTerms',termsHtml());
    each(terms,'[data-cst-weight]',box=>{box.oninput=()=>{draft.terms[+box.dataset.cstWeight].coeff.c0=fromTyped(box.value);look()};box.onchange=drawLaw});
    each(terms,'[data-cst-power]',box=>{box.oninput=()=>{draft.terms[+box.dataset.cstPower].coeff.p=fromTyped(box.value);look()}});
    each(terms,'[data-cst-scale]',box=>{box.onchange=()=>{const coeff=draft.terms[+box.dataset.cstScale].coeff;coeff.scale=box.value;if(box.value==='power')coeff.p=coeff.p??0;else delete coeff.p;drawLaw();look()}});
    each(terms,'[data-cst-param]',box=>{box.oninput=()=>{const [i,name]=box.dataset.cstParam.split(':');draft.terms[+i].params[name]=fromTyped(box.value);look()};box.onchange=drawLaw});
    each(terms,'[data-cst-drop]',b=>{b.onclick=()=>{draft.terms.splice(+b.dataset.cstDrop,1);drawLaw();look()}});
    each(terms,'[data-cst-back]',b=>{b.onclick=()=>{draft.terms.push(copy(base.spec.terms[+b.dataset.cstBack]));drawLaw();look()}});
    const add=terms&&terms.querySelector('#customAdd');
    if(add)add.onchange=()=>{const op=held.operators.find(o=>o.op===add.value);if(!op)return;draft.terms.push({op:op.op,params:Object.fromEntries(Object.keys(op.params).map(name=>[name,4])),coeff:{c0:1,scale:'one'}});drawLaw();look()};
    const dyn=put('customDynamics',dynamicsHtml()),d=draft.dynamics;
    const field=(id,set)=>{const box=dyn&&dyn.querySelector('#'+id);if(box){box.oninput=()=>{set(fromTyped(box.value));look()};box.onchange=drawLaw}};
    field('customT',v=>{d.beta=v?+(1/v).toPrecision(12):null});
    field('customBeta',v=>{d.beta=v});
    field('customLocality',v=>{if(v===0)delete d.locality;else d.locality=v});
    field('customSwap',v=>{const rest=v==null?null:+((1-v)/2).toPrecision(12);d.move_mix={add:rest,delete:rest,swap:v}});
    const zero=dyn&&dyn.querySelector('#customZero');
    if(zero)zero.onchange=()=>{if(zero.checked)d.zero_temperature=true;else delete d.zero_temperature;drawLaw();look()}}
  function render(){
    if(!held)return;
    if(held.error){put('customFrom',`<div class="empty warn">${esc(held.error)}</div>`);return}
    drawLaw();drawCheck();drawRun();drawLaws()}

  function look(){
    const mine=++checking;
    clearTimeout(timer);
    timer=setTimeout(async()=>{
      let found;
      try{found=await SYS.getJson('/api/focus/craft-check?spec='+encodeURIComponent(JSON.stringify(draft)))}
      catch(err){found={error:String(err&&err.message||err),problems:[]}}
      if(mine!==checking)return;
      checking=0;check=found;drawCheck();drawRun()},CHECK_AFTER_MS)}
  async function act(body){
    if(acting)return;
    acting=true;said='';drawRun();
    try{said=(await SYS.postJson('/api/focus',body)).crafted.said}
    catch(err){said=String(err&&err.message||err)}
    finally{acting=false}
    await refresh()}
  function run(){return act({do:'craft',from:base.law||undefined,spec:draft,sizes:sizes||held.first,starts:starts||undefined,seeds,films:film,note})}
  function open(law){try{history.pushState({page:'custom'},'',SYS.route('/custom?law='+encodeURIComponent(law)))}catch(_){}asked=undefined;return refresh()}
  async function refresh(){
    if(window.GSD_ACTIVE_PAGE!=='custom')return;
    const law=lawAsked(),fresh=law!==asked;
    let found;
    try{found=await SYS.getJson('/api/focus/craft'+(law?`?law=${encodeURIComponent(law)}`:''))}
    catch(err){if(held&&!held.error&&!fresh)throw err;found={error:String(err&&err.message||err)}}
    held=found&&found.base?found:{error:(found&&found.error)||'the law could not be read'};
    if(held.error)return render();
    if(fresh||!draft){asked=law;take(found);render()}
    else{drawRun();drawLaws()}}
  SYS.every('custom',refresh,{rest:()=>held&&(held.laws||[]).some(law=>law.going)?GOING_MS:STILL_MS});
  const find=document.getElementById('customFind');
  if(find)find.onsubmit=event=>{event.preventDefault();const name=document.getElementById('customFindLaw').value.trim().split('~').filter(part=>/^[0-9a-f]{4,}$/.test(part))[0]||document.getElementById('customFindLaw').value.trim();if(name)open(name)};
  window.GSD_CUSTOM={refresh,render,run,open,look,draft:()=>draft,check:()=>check};
})();
