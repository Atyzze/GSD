(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc;
  const ORDER=['empty','given','square','triangular','cubic','bcc','fcc','tesseract'];
  const START_NAME={empty:'empty',given:'random',square:'square',triangular:'triangular',cubic:'cubic',bcc:'bcc',fcc:'fcc',tesseract:'4D'};
  const PROBES=[['mean_degree','degree'],['d_s','d_s'],['d_V','d_V'],['d_B','d_B'],['d_w','d_w'],['giant_fraction','giant']];
  const FILMS_EVERY_MS=10000;
  const num=v=>Number(v).toLocaleString('en-US');
  const fix=(v,d=2)=>v==null||!isFinite(+v)?'':(+v).toFixed(d);
  const wordClass=w=>'cls-w-'+String(w||'unread').replace(/[^a-z]+/g,'-');
  let list=null,page=null,films=null,find='',sort='laws';
  function numberAsked(){const m=/\/class\/(\d+)\/?$/.exec(location.pathname);return m?+m[1]:null}
  function classHref(n){return SYS.route('/class/'+n)}
  function lawLink(law){return `<a class="candidate-link" href="${esc(SYS.lawHref(law))}" title="${esc(SYS.lawNameTitle(law))}">${esc(SYS.lawName(law))}</a>`}
  function words(w){return `<span class=cls-words>${ORDER.map(s=>`<i class="cls-word ${wordClass(w[s])}" title="${esc(START_NAME[s])}: ${esc(w[s]||'unread')}">${esc((START_NAME[s]||s).slice(0,1))}</i>`).join('')}</span>`}
  function wordCell(word,end){
    const d=end&&end.d_s?fix(end.d_s[1]):'',k=end&&end.mean_degree?fix(end.mean_degree[1],end.mean_degree[1]>0&&end.mean_degree[1]<1?2:1):'';
    const piece=end&&end.giant_fraction?end.giant_fraction[1]:null,small=piece!=null&&piece<.5&&word!=='empty'?`${piece<.01?'under 1':Math.round(100*piece)}% in one piece`:'';
    return `<td class="cls-end ${wordClass(word)}" title="${esc(word||'unread')}${end?` at N=${num(end.n)}: the middle law's degree ${k}${d?`, d_s ${d}`:''}${small?`, ${small}`:''}`:''}"><b>${esc(word||'unread')}</b>${end?`<small>${k?`k ${k}`:''}${d?` d ${d}`:''}${small?`<br>${small}`:''}</small>`:''}</td>`}
  function termsText(row){
    if((row.shared||[]).length)return `<span title="every law of the class has these terms">${row.shared.map(esc).join(', ')}</span>`;
    const top=(row.terms||[]).slice(0,3).map(t=>`${esc(t.term)} <span class=muted>${num(t.laws)}</span>`).join(', ');
    return `<span class=muted title="no term in every law: the most common, with how many laws hold each">${top}</span>`}
  function matches(row,text){
    const q=String(text||'').trim().toLowerCase();
    if(!q)return true;
    if(/^c?\d+$/.test(q))return String(row.number)===q.replace(/^c/,'');
    return [...(row.terms||[]).map(t=>t.term),...Object.entries(row.words||{}).map(([s,w])=>`${START_NAME[s]||s}: ${w}`),...(row.tags||[])].some(t=>String(t).toLowerCase().includes(q))}
  function sorted(rows){
    const by={laws:r=>-r.laws,score:r=>-(r.best||0),number:r=>r.number,apart:r=>-(r.apart||0)}[sort]||(r=>-r.laws);
    return rows.slice().sort((a,b)=>by(a)-by(b)||a.number-b.number)}
  function renderList(){
    const host=document.getElementById('classesBody');
    if(!host)return;
    const d=list||{};
    const rows=sorted((d.classes||[]).filter(r=>matches(r,find)));
    const whole=(d.classes||[]).reduce((s,r)=>s+r.laws,0),waiting=(d.waiting||[]).reduce((s,r)=>s+r.laws.length,0);
    const head=`<div class=cls-head><b>${num((d.classes||[]).length)} classes</b> hold ${num(whole)} laws; ${num(waiting)} wait for a start to be read; ${num(d.not_classed||0)} are not classed.${d.made_utc?` <span class=muted>From the dex written ${esc(SYS.clockLocal(d.made_utc))}.</span>`:''}</div>
      <div class=cls-tools><input id=classesFind class="gsd-control" placeholder="C9, a term, a word, a tag" value="${esc(find)}"> sort by ${['laws','score','number','apart'].map(k=>`<button class="gsd-control${sort===k?' active':''}" data-cls-sort="${k}" type=button>${k}</button>`).join(' ')}</div>`;
    const table=rows.length?`<table class=cls-table><thead><tr><th>class</th><th title="laws whose eight starts end as this row says, each word the same at two sizes">laws</th>${ORDER.map(s=>`<th>${esc(START_NAME[s])}</th>`).join('')}<th>terms</th><th title="the best score among its laws">best</th><th title="laws one of whose starts reads far from the rest of the class at its largest size">apart</th></tr></thead><tbody>${rows.map(r=>`<tr data-key="c${esc(r.number)}"><td><a href="${esc(classHref(r.number))}" data-gsd-page="classes" class=cls-link>C${esc(r.number)}</a></td><td>${num(r.laws)}<small class=muted title="laws at zero temperature">${r.zero_temperature?` ${num(r.zero_temperature)} cold`:''}</small></td>${ORDER.map(s=>wordCell((r.words||{})[s],(r.ends||{})[s])).join('')}<td class=cls-terms>${termsText(r)}</td><td>${num(r.best||0)}</td><td>${r.apart?num(r.apart):''}</td></tr>`).join('')}</tbody></table>`:`<div class=empty>${(d.classes||[]).length?'no class matches':'no class yet: classes are made each time the dex is written'}</div>`;
    const wait=(d.waiting||[]).length?`<details class=dex-fold id=classesWaitingFold><summary title="a law with a start that was not read has no class of its own yet: it stands beside the classes whose words agree with every start it read">laws that wait for a start to be read <span class=muted>${num(waiting)}</span></summary><table class=cls-table><thead><tr><th>its words so far</th><th>laws</th><th>fits</th></tr></thead><tbody>${d.waiting.map((w,i)=>`<tr data-key="w${i}"><td>${words(w.words)}</td><td>${num(w.laws.length)}</td><td>${w.fits.length?w.fits.map(n=>`<a href="${esc(classHref(n))}" data-gsd-page="classes">C${esc(n)}</a>`).join(', ')+(w.fits_in_all>w.fits.length?` and ${num(w.fits_in_all-w.fits.length)} more`:''):'<span class=warn>no class yet: something not seen whole</span>'}</td></tr>`).join('')}</tbody></table></details>`:'';
    SYS.patchHtml(host,head+table+wait);
    const input=document.getElementById('classesFind');
    if(input)input.oninput=()=>{find=input.value;renderList();const again=document.getElementById('classesFind');if(again){again.focus();again.selectionStart=again.selectionEnd=again.value.length}};
    host.querySelectorAll('[data-cls-sort]').forEach(b=>{b.onclick=()=>{sort=b.dataset.clsSort;renderList()}})}
  function spreadText(c,d=2){return c?`${fix(c.middle,d)} <span class=muted>${fix(c.least,d)} to ${fix(c.most,d)}</span>`:''}
  function renderPage(){
    const host=document.getElementById('classesBody');
    if(!host)return;
    const p=page;
    if(!p||p.error||!p.words){SYS.patchHtml(host,`<div class=cls-back><a href="${esc(SYS.route('/dex'))}" data-gsd-page="classes">every class</a></div><div class=empty>${esc((p&&p.error)||'reading the class')}</div>`);return}
    const dyn=p.dynamics||{};
    const said=dyn=>[['beta','beta'],['locality','locality'],['swap','share of swaps']].filter(([k])=>dyn[k]).map(([k,name])=>`${name} ${spreadText(dyn[k])}`).join(' &middot; ');
    const facts=`<div class=cls-head><b>C${esc(p.number)}</b> ${num(p.laws)} laws, ${num(dyn.zero_temperature||0)} at zero temperature. ${(p.shared||[]).length?`Every law holds ${p.shared.map(esc).join(', ')}.`:'No term is in every law.'} <span class=muted>${said(dyn)}</span></div>
      <div class=cls-words-long>${ORDER.map(s=>`<span class="${wordClass(p.words[s])}"><b>${esc(START_NAME[s])}</b> ${esc(p.words[s])}</span>`).join('')}</div>`;
    const g=p.largest||{},rounded=v=>String(Number(Number(v).toPrecision(4)));
    const near=g.laws?`, with ${num(g.near)} of the ${num(g.laws)} laws of its terms and dynamics close by`:'';
    const bounds=Object.entries(g.bounds||{}).map(([k,[lo,hi]])=>`${esc(k)} ${rounded(lo)}${lo===hi?'':` to ${rounded(hi)}`}`).join('; ');
    const asked=(p.asked||[]).map(r=>{const h=(p.held||{})[r.name]||{};return `${esc(r.name)}: <b>${esc(h.status||'missing')}</b> ${(r.sizes||[]).map(n=>`${num(n)} ${esc((h.sizes||{})[String(n)]||'missing')}`).join(', ')}`}).join('; ');
    const looks=new Map();Object.entries(p.tags||{}).forEach(([t,n])=>{const at=t.indexOf(': '),from=t.slice(0,at),look=t.slice(at+2);if(!looks.has(look))looks.set(look,[]);looks.get(look).push([START_NAME[from]||from,n])});
    const said1=([look,froms])=>`${esc(look)}: ${froms.map(([f,n])=>`${esc(f)} ${num(n)}`).join(', ')}`,every=[...looks.entries()].sort((x,y)=>y[1].reduce((t,[,n])=>t+n,0)-x[1].reduce((t,[,n])=>t+n,0)).map(said1),tags=every.slice(0,3).join('; ')+(every.length>3?` <span title="${every.slice(3).join('; ')}">and ${num(every.length-3)} more</span>`:'');
    const more=`${p.centre?`<div>Its centre: ${lawLink(p.centre)}${near}.${asked?` <span class=muted>What a centre must hold: ${asked}.</span>`:''}</div>`:''}${bounds?`<div class=muted>The largest of its ${num(p.signatures)} set${p.signatures===1?'':'s'} of terms: ${esc((g.terms||[]).join(', '))}; ${esc(g.dynamics||'')}; ${bounds}.</div>`:''}${(p.regions||[]).length?`<div class=muted>Zones: ${p.regions.map(esc).join(', ')}.</div>`:''}${tags?`<div class=muted title="beside the class, never what makes it: how many of its laws carry each">How its laws' graphs look, by start: ${tags}.</div>`:''}`;
    const starts=`<h3>Each start by size <span class=muted>the middle law's value, then the least to the most</span></h3>${ORDER.filter(s=>p.starts&&p.starts[s]).map(s=>`<details class=dex-fold data-key="s${s}"${s==='empty'?' open':''}><summary class="${wordClass(p.words[s])}"><b>${esc(START_NAME[s])}</b> ${esc(p.words[s])}</summary><table class=cls-table><thead><tr><th>N</th><th>laws</th>${PROBES.map(([,n])=>`<th>${esc(n)}</th>`).join('')}</tr></thead><tbody>${(p.sizes||[]).filter(n=>p.starts[s][String(n)]).map(n=>{const c=p.starts[s][String(n)],laws=Math.max(...Object.values(c).map(x=>x.laws));return `<tr data-key="n${n}"><td>${num(n)}</td><td>${num(laws)}</td>${PROBES.map(([q])=>`<td>${c[q]?spreadText(c[q])+(c[q].laws<laws?` <span class=muted>(${num(c[q].laws)})</span>`:''):''}</td>`).join('')}</tr>`}).join('')}</tbody></table></details>`).join('')}`;
    const probe=q=>(PROBES.find(([k])=>k===q)||[0,q])[1],start=s=>START_NAME[s]||s;
    const apart=(p.apart||[]).length?`<h3>Apart <span class=muted title="${esc((p.said||{}).far||'')}">${num(p.apart.length)} of its laws read far from the rest at their largest size</span></h3><table class=cls-table><thead><tr><th>law</th><th>N</th><th>farthest at</th><th>its value</th><th>the class's middle</th><th>and</th></tr></thead><tbody>${p.apart.map(a=>`<tr data-key="a${esc(a.law)}"><td>${lawLink(a.law)}</td><td>${num(a.n)}</td><td>${esc(probe(a.what))} from ${esc(start(a.start))}</td><td>${fix(a.value,3)}</td><td>${fix(a.middle,3)}</td><td class=muted${(a.also||[]).length?` title="${esc(a.also.map(o=>`${probe(o.what)} from ${start(o.start)}: ${fix(o.value,3)}, the middle ${fix(o.middle,3)}`).join('\n'))}"`:''}>${(a.also||[]).length?`${num(a.also.length)} more`:''}</td></tr>`).join('')}</tbody></table>`:'<h3>Apart <span class=muted>no law reads far from the rest</span></h3>';
    const differs=c=>(c.differs||[]).map(d=>`${esc(start(d.start))} ${esc(d.there)}, here ${esc(d.here)}`).join('; '),pct=v=>`${Math.round(100*v)}%`,other=c=>`<a href="${esc(classHref(c.number))}" data-gsd-page="classes">C${esc(c.number)}</a>`;
    const by=(c,b)=>!b?'':`${b.told?'':'<span class=muted>no single number does; the best: </span>'}${esc(b.what)} ${esc(b.side)} ${rounded(b.at)}: ${pct(b.mine)} of C${esc(p.number)}, ${pct(b.theirs)} of C${esc(c.number)}`;
    const nearest=((p.near||{}).classes||[]).length?`<h3>Its nearest classes <span class=muted title="${esc((p.said||{}).near||'')}">and the one number that best tells them apart</span></h3><table class=cls-table><thead><tr><th>class</th><th>laws</th><th>what differs</th><th>told by</th></tr></thead><tbody>${p.near.classes.map(c=>`<tr data-key="n${esc(c.number)}"><td>${other(c)}</td><td>${num(c.laws)}</td><td>${differs(c)}</td><td>${by(c,c.by)||`<span class=muted>too few laws here to say</span>`}</td></tr>`).join('')}</tbody></table>`:'';
    const small=((p.near||{}).small||[]).length?`<div class=muted>One start away, of fewer laws: ${p.near.small.map(c=>`${other(c)} (${differs(c)}; ${num(c.laws)})`).join(', ')}.</div>`:'';
    const members=`<h3>Its laws <span class=muted>${num((p.members||[]).length)}, the best score first</span></h3><table class=cls-table><thead><tr><th>law</th><th title="the code it was last given in a study">code</th><th>score</th><th>terms</th><th>to N</th><th></th></tr></thead><tbody>${(p.members||[]).map(m=>`<tr data-key="m${esc(m.law)}"><td>${lawLink(m.law)}</td><td class=muted>${esc(m.code||'')}</td><td>${num(m.score)}</td><td>${(m.terms||[]).map(esc).join(', ')}</td><td>${m.to_n?num(m.to_n):''}</td><td>${m.zero_temperature?'cold':''}${m.apart?` <span class=warn>apart ${num(m.apart)}</span>`:''}</td></tr>`).join('')}</tbody></table>`;
    const terms=`<h3>Terms <span class=muted>${num((p.terms||[]).length)}; the weight is the middle law's, then the least to the most</span></h3><table class=cls-table><thead><tr><th>term</th><th>laws</th><th>weight</th></tr></thead><tbody>${(p.terms||[]).map((t,i)=>`<tr data-key="t${i}"><td>${esc(t.term)}</td><td>${num(t.weights.laws)}</td><td>${spreadText(t.weights,3)}</td></tr>`).join('')}</tbody></table>`;
    SYS.patchHtml(host,`<div class=cls-back><a href="${esc(SYS.route('/dex'))}" data-gsd-page="classes">every class</a></div>`+facts+more+filmsOf(p)+starts+nearest+small+apart+members+terms)}
  function filmCell(f){
    const where=`${START_NAME[f.start]||f.start}, N=${num(f.n)}, seed ${f.seed}`,at=`/api/focus/film?attempt=${encodeURIComponent(f.attempt)}&part=`;
    return `<figure class=cls-film data-key="f${esc(f.attempt)}"><video controls loop muted playsinline preload=none${f.cover?` poster="${esc(SYS.api(at+'cover'))}"`:''} src="${esc(SYS.api(at+'film'))}" title="the film of ${esc(SYS.lawName(f.law))} from ${esc(where)}, shown by its last frame"></video><figcaption>${lawLink(f.law)}<br>${esc(where)}</figcaption></figure>`}
  function filmsOf(p){
    const held=films&&films.number===p.number?films.rows:[];
    return held.length?`<h3>Films of its laws <span class=muted>each by its last frame, by start</span></h3><div class=cls-films>${held.slice().sort((a,b)=>ORDER.indexOf(a.start)-ORDER.indexOf(b.start)||b.n-a.n||a.law.localeCompare(b.law)).map(filmCell).join('')}</div>`:''}
  async function askFilms(number){
    if(films&&films.number===number&&Date.now()-films.at<FILMS_EVERY_MS)return;
    films={number,at:Date.now(),rows:films&&films.number===number?films.rows:[]};
    try{const found=await SYS.getJson('/api/focus/class-films?number='+number);if(films.number===number)films.rows=found.films||[]}catch(err){}}
  async function refresh(){
    if(window.GSD_ACTIVE_PAGE!=='classes')return;
    const asked=numberAsked(),held=asked==null?list:page&&page.number===asked?page:null,since=held&&held.digest?`since=${encodeURIComponent(held.digest)}`:'';
    let found;
    try{found=await SYS.getJson(asked==null?`/api/focus/classes${since?'?'+since:''}`:`/api/focus/class?number=${asked}${since?'&'+since:''}`)}
    catch(err){if(asked==null)throw err;found={error:String(err&&err.message||err)}}
    if(numberAsked()!==asked)return;
    if(!found.unchanged){if(asked==null)list=found;else page=found}
    if(asked!=null&&!page.error)await askFilms(asked);
    if(asked==null)renderList();else renderPage()}
  SYS.every('classes',refresh);
  window.GSD_CLASSES={refresh,matches,render:()=>numberAsked()==null?renderList():renderPage(),ORDER,START_NAME};
})();
