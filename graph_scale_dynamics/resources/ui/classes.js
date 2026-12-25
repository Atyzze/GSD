(function(){
  const SYS=window.GSD_SYSTEM, esc=SYS.esc;
  const ORDER=['empty','given','square','triangular','cubic','bcc','fcc','tesseract'];
  const START_NAME={empty:'empty',given:'random',square:'square',triangular:'triangular',cubic:'cubic',bcc:'bcc',fcc:'fcc',tesseract:'tesseract'};
  const PROBES=[['mean_degree','degree'],['d_s','d_s'],['d_V','d_V'],['d_B','d_B'],['d_w','d_w'],['giant_fraction','giant']];
  const FILMS_EVERY_MS=10000;
  const num=v=>Number(v).toLocaleString('en-US'),lawsOf=n=>`${num(n)} law${+n===1?'':'s'}`;
  const fix=(v,d=2)=>v==null||!isFinite(+v)?'':(+v).toFixed(d);
  const wordClass=w=>'cls-w-'+String(w||'unread').replace(/[^a-z]+/g,'-');
  let list=null,page=null,films=null,find='',progress=null,said='',pressing=false;
  const SORTS={classes:{key:'laws',dir:-1},members:{key:'score',dir:-1}};
  function numberAsked(){const m=/\/class\/(\d+)\/?$/.exec(location.pathname);return m?+m[1]:null}
  function classHref(n){return SYS.route('/class/'+n)}
  function lawLink(law){return `<a class="candidate-link" href="${esc(SYS.lawHref(law))}" title="${esc(SYS.lawNameTitle(law))}">${esc(SYS.lawName(law))}</a>`}
  function words(w){return `<span class=cls-words>${ORDER.map(s=>`<i class="cls-word ${wordClass(w[s])}" title="${esc(START_NAME[s])}: ${esc(SYS.endWord(w[s]))}">${s==='tesseract'?'T':esc((START_NAME[s]||s).slice(0,1))}</i>`).join('')}</span>`}
  function wordCell(word,end){
    const d=end&&end.d_s?fix(end.d_s[1]):'',k=end&&end.mean_degree?fix(end.mean_degree[1],end.mean_degree[1]>0&&end.mean_degree[1]<1?2:1):'';
    const piece=end&&end.giant_fraction?end.giant_fraction[1]:null,small=piece!=null&&piece<.5&&word!=='empty'?`${piece<.01?'under 1':Math.round(100*piece)}% in one piece`:'';
    return `<td class="cls-end ${wordClass(word)}" title="${esc(SYS.endWord(word))}${end?` at N=${num(end.n)}: the middle law's degree ${k}${d?`, d_s ${d}`:''}${small?`, ${small}`:''}`:''}"><b>${esc(SYS.endWord(word))}</b>${end?`<small>${k?`k ${k}`:''}${d?` d ${d}`:''}${small?`<br>${small}`:''}</small>`:''}</td>`}
  function termsText(row){
    if((row.shared||[]).length)return `<span title="every law of the class has these terms">${row.shared.map(esc).join(', ')}</span>`;
    const top=(row.terms||[]).slice(0,3).map(t=>`${esc(t.term)} <span class=muted>${num(t.laws)}</span>`).join(', ');
    return `<span class=muted title="no term in every law: the most common, with how many laws hold each">${top}</span>`}
  function matches(row,text){
    const q=String(text||'').trim().toLowerCase();
    if(!q)return true;
    if(/^c?\d+$/.test(q))return String(row.number)===q.replace(/^c/,'');
    return [...(row.terms||[]).map(t=>t.term),...Object.entries(row.words||{}).flatMap(([s,w])=>[w,SYS.endWord(w)].map(said=>`${START_NAME[s]||s}: ${said}`)),...(row.tags||[])].some(t=>String(t).toLowerCase().includes(q))}
  const CLASS_COLS=[{key:'number',label:'class',num:true,first:1,get:r=>r.number},{key:'laws',label:'laws',num:true,get:r=>r.laws,title:'laws whose eight starts end as this row says, each word the same at two sizes'},
    ...ORDER.map(s=>({key:s,label:START_NAME[s],get:r=>(r.words||{})[s]?SYS.endWord(r.words[s]):''})),{key:'terms',label:'terms',get:r=>[...(r.shared||[]),...(r.terms||[]).map(t=>t.term)][0]||''},
    {key:'best',label:'best',num:true,get:r=>r.best||0,title:'the best score among its laws'},{key:'apart',label:'apart',num:true,get:r=>r.apart||0,title:'laws one of whose starts reads far from the rest of the class at its largest size'}];
  const LAW_COLS=[{key:'law',label:'law',get:m=>SYS.lawName(m.law)},{key:'code',label:'code',get:m=>m.code||'',title:'the code it was last given in a study'},{key:'score',label:'score',num:true,get:m=>m.score||0},
    {key:'terms',label:'terms',get:m=>(m.terms||[]).join(', ')},{key:'to_n',label:'to N',num:true,get:m=>m.to_n||0},{key:'cold',label:'cold',num:true,get:m=>+!!m.zero_temperature,title:'at zero temperature; and in how many starts it reads far from the rest'}];
  function sorted(rows,name,cols,tie){
    const held=SORTS[name],col=cols.find(c=>c.key===held.key)||cols[0];
    return SYS.tableSort(rows,{value:col.get,numeric:!!col.num,direction:held.dir,tie,compareText:(a,b)=>a.localeCompare(b,undefined,{numeric:true})})}
  function heads(name,cols){
    return cols.map(c=>{const on=SORTS[name].key===c.key;return `<th${c.title?` title="${esc(c.title)}"`:''} aria-sort="${on?(SORTS[name].dir>0?'ascending':'descending'):'none'}"><button type=button class=top-sort data-cls-sort="${name}:${c.key}">${esc(c.label)}<span class=top-sort-arrow>${SYS.tableArrow(on,SORTS[name].dir)}</span></button></th>`}).join('')}
  function sortBy(name,key){
    const col=(name==='classes'?CLASS_COLS:LAW_COLS).find(c=>c.key===key);
    if(col)SORTS[name]=SYS.tableNextSort(SORTS[name],key,col.first||(col.num?-1:1))}
  function wireSorts(host,again){host.querySelectorAll('[data-cls-sort]').forEach(b=>{b.onclick=()=>{sortBy(...b.dataset.clsSort.split(':'));again()}})}
  function renderList(){
    const host=document.getElementById('classesBody');
    if(!host)return;
    const d=list||{};
    const rows=sorted((d.classes||[]).filter(r=>matches(r,find)),'classes',CLASS_COLS,(a,b)=>a.number-b.number);
    const whole=(d.classes||[]).reduce((s,r)=>s+r.laws,0),waiting=(d.waiting||[]).reduce((s,r)=>s+r.laws.length,0);
    const head=`<div class=cls-head><b>${num((d.classes||[]).length)} classes</b> hold ${num(whole)} laws; ${num(waiting)} wait for a start to be read; ${num(d.not_classed||0)} are not classed.${d.made_utc?` <span class=muted>From the dex written ${esc(SYS.clockLocal(d.made_utc))}.</span>`:''}</div>
      <div class=cls-tools><input id=classesFind class="gsd-control" placeholder="C9, a term, a word, a tag" value="${esc(find)}"></div>`;
    const table=rows.length?`<table class=cls-table><thead><tr>${heads('classes',CLASS_COLS)}</tr></thead><tbody>${rows.map(r=>`<tr data-key="c${esc(r.number)}"><td><a href="${esc(classHref(r.number))}" data-gsd-page="classes" class=cls-link>C${esc(r.number)}</a></td><td>${num(r.laws)}<small class=muted title="laws at zero temperature">${r.zero_temperature?` ${num(r.zero_temperature)} cold`:''}</small></td>${ORDER.map(s=>wordCell((r.words||{})[s],(r.ends||{})[s])).join('')}<td class=cls-terms>${termsText(r)}</td><td>${num(r.best||0)}</td><td>${r.apart?num(r.apart):''}</td></tr>`).join('')}</tbody></table>`:`<div class=empty>${(d.classes||[]).length?'no class matches':'no class yet: classes are made each time the dex is written'}</div>`;
    const wait=(d.waiting||[]).length?`<details class=dex-fold id=classesWaitingFold><summary title="a law with a start that was not read has no class of its own yet: it stands beside the classes whose words agree with every start it read">laws that wait for a start to be read <span class=muted>${num(waiting)}</span></summary><table class=cls-table><thead><tr><th>its words so far</th><th>laws</th><th>fits</th></tr></thead><tbody>${d.waiting.map((w,i)=>`<tr data-key="w${i}"><td>${words(w.words)}</td><td>${num(w.laws.length)}</td><td>${w.fits.length?w.fits.map(n=>`<a href="${esc(classHref(n))}" data-gsd-page="classes">C${esc(n)}</a>`).join(', ')+(w.fits_in_all>w.fits.length?` and ${num(w.fits_in_all-w.fits.length)} more`:''):'<span class=warn>no class yet: something not seen whole</span>'}</td></tr>`).join('')}</tbody></table></details>`:'';
    SYS.patchHtml(host,head+table+regionsHtml(d)+termLinks(d)+toldHtml(d.told)+wait);
    const input=document.getElementById('classesFind');
    if(input)input.oninput=()=>{find=input.value;renderList();const again=document.getElementById('classesFind');if(again){again.focus();again.selectionStart=again.selectionEnd=again.value.length}};
    wireSorts(host,renderList)}
  const count=t=>`<b>${esc(t.term)}</b> in ${num(t.sets)}, ${num(t.blind)} by chance`;
  function makesHtml(p){
    const l=p.links;
    if(!l)return '';
    const head=`<h3 title="${esc((p.said||{}).links||'')}">What makes it <span class=muted>of its ${num(l.sets)} set${l.sets===1?'':'s'} of terms, among the ${num(l.of)} that have a class</span></h3>`,lines=[];
    if((l.always||[]).length)lines.push(`In every one: ${l.always.map(t=>`<b>${esc(t)}</b>`).join(', ')}.`);
    const more=(l.more||[]).filter(t=>!(l.always||[]).includes(t.term));
    if(more.length)lines.push(`Oftener than chance: ${more.map(count).join('; ')}.`);
    if((l.never||[]).length)lines.push(`<b class=bad>Never seen to make it</b>: ${l.never.map(t=>`<b>${esc(t.term)}</b>, ${num(t.blind)} by chance`).join('; ')}.`);
    if((l.seldom||[]).length)lines.push(`Seldom: ${l.seldom.map(count).join('; ')}.`);
    if(!lines.length)lines.push(l.sets<5?'Too few sets of terms to say what makes it.':'No term is held more or less often than chance would have it.');
    if((l.absent||[]).length)lines.push(`<span class=muted>Not seen in it either, which chance alone may explain: ${l.absent.map(esc).join(', ')}.</span>`);
    return head+lines.map(t=>`<div>${t}</div>`).join('')}
  function termLinks(d){
    const all=d.links||[],rows=all.filter(r=>(r.more||[]).length||(r.never||[]).length||(r.seldom||[]).length),rest=all.filter(r=>!rows.includes(r));
    if(!all.length)return '';
    const ends=(list,seen)=>list.map(e=>`${esc(START_NAME[e.start]||e.start)}: ${esc(SYS.endWord(e.word))} <span class=muted>${seen?`${num(e.sets)} of ${num(e.of)}, `:''}${num(e.blind)} by chance</span>`).join('<br>');
    return `<details class=dex-fold id=classesTermsFold><summary title="${esc((d.said||{}).links||'')}">what each term makes and what it was never seen to make <span class=muted>${num(all.length)} terms, each by its side</span></summary><table class=cls-table><thead><tr><th>term</th><th title="sets of terms, among those of every law with a class, that hold it">sets</th><th>laws</th><th>classes</th><th>makes, oftener than chance</th><th>never seen to make</th><th>seldom makes</th></tr></thead><tbody>${rows.map(r=>`<tr data-key="t${esc(r.term)}"><td>${esc(r.term)}</td><td>${num(r.sets)}</td><td>${num(r.laws)}</td><td>${num(r.classes)}</td><td>${ends(r.more||[],true)}</td><td>${ends(r.never||[],false)}</td><td>${ends(r.seldom||[],true)}</td></tr>`).join('')}</tbody></table>${rest.length?`<div class=muted>With no end reached more or less often than chance would have it: ${rest.map(r=>`${esc(r.term)} (${num(r.sets)} sets)`).join(', ')}.</div>`:''}</details>`}
  const startsSaid=l=>l.map(s=>START_NAME[s]||s).join(', '),regionSaid=r=>`${r.locked.length?`<b>${esc(startsSaid(r.locked))}</b> ${r.locked.length===1?'is':'are'} locked and no other ${r.ends==='empties'?'but empty':'start'} is`:r.ends==='empties'?'no lattice is locked':'no start is locked'}; by its degrees a node <b>${esc(r.ends)}</b>${r.ends==='empties'?`, and <b>${r.knot?'a small knot of links stands by itself':'no small knot of links stands by itself'}</b>`:''}${r.near?'; <b>nearly every move stays near by</b>':''}`;
  const classLinks=l=>l.map(([n,k])=>`<a href="${esc(classHref(n))}" data-gsd-page="classes">C${esc(n)}</a> ${num(k)}`).join(', ');
  function regionHtml(p){
    const r=p.region;
    if(!r)return '';
    const all=r.inside===r.laws,alone=!r.others_in_all;
    return `<h3 title="${esc((p.said||{}).region||'')}">By formulas alone <span class=muted>at zero temperature, nothing run</span></h3><div>${regionSaid(r)}. <b>${num(r.inside)} of its ${num(r.laws)}</b> cold laws are so${all?'':`, the rest in ${num(r.regions-1)} other region${r.regions===2?'':'s'}`}; ${alone?'<b>no law of another class is</b>':`so ${r.others_in_all===1?'is 1 law of another class':`are ${num(r.others_in_all)} laws of other classes`}: ${classLinks(r.others)}`}.${all&&alone?' <b>These formulas are this class.</b>':''}</div>`}
  function regionsHtml(d){
    const rows=d.regions||[];
    if(!rows.length)return '';
    const laws=rows.reduce((s,r)=>s+r.laws,0),first=rows.reduce((s,r)=>s+r.classes[0][1],0);
    return `<details class=dex-fold id=classesRegionsFold><summary title="${esc((d.said||{}).region||'')}">the laws at zero temperature, by formulas alone <span class=muted>${num(rows.length)} regions hold ${num(laws)} laws; ${num(first)} are of the commonest class of theirs</span></summary><table class=cls-table><thead><tr><th title="starts no single move can leave">locked</th><th title="what the degree at which a node's energy is least comes to">by its degrees</th><th>laws</th><th>classes, with their laws in it</th></tr></thead><tbody>${rows.map((r,i)=>`<tr data-key="r${i}"><td>${r.locked.length?esc(startsSaid(r.locked)):'<span class=muted>none</span>'}</td><td>${esc(r.ends)}${r.ends==='empties'?` <span class=muted>${r.knot?'but a small knot stands':'and no small knot stands'}</span>`:''}${r.near?' <span class=muted>moves near by</span>':''}</td><td>${num(r.laws)}</td><td>${classLinks(r.classes)}${r.classes_in_all>r.classes.length?` <span class=muted>and ${num(r.classes_in_all-r.classes.length)} more</span>`:''}</td></tr>`).join('')}</tbody></table></details>`}
  function toldHtml(t){
    const tested=t&&t.tested;
    if(!tested)return '';
    const since=t.since||{starts:{}},sum=(held,key)=>Object.values(held.starts||{}).reduce((s,c)=>s+c[key],0),part=(right,told)=>told?`${num(right)} of ${num(told)} <span class=muted>${Math.round(100*right/told)}%</span>`:'';
    const row=(name,a,b,common)=>`<tr data-key="s${esc(name)}"><td>${esc(name)}</td><td>${part(a.right,a.told)}</td><td>${common?`${esc(SYS.endWord(common.word))} <span class=muted>${Math.round(100*common.share)}%</span>`:''}</td><td>${part(a.certain_right,a.certain)}</td><td>${part(a.sure_right,a.sure)}</td><td>${b?part(b.right,b.told):''}</td></tr>`;
    const whole=held=>Object.fromEntries(['right','told','certain','certain_right','sure','sure_right'].map(k=>[k,sum(held,k)]));
    return `<details class=dex-fold id=classesToldFold><summary title="${esc(t.said||'')}">how a law ends, told before it runs <span class=muted>right for ${num(sum(tested,'right'))} of ${num(sum(tested,'told'))} starts of laws with other terms; decides nothing</span></summary><table class=cls-table><thead><tr><th>start</th><th title="each classed law told from those of other terms than its own">right</th><th title="what one would be right in by always saying the commonest word">the commonest word</th><th title="at zero temperature, where every single move costs energy">where certain</th><th title="where ${Math.round(100*(t.sure||.9))}% or more of the nearest laws' weight says one word">where sure</th><th title="laws classed after they were told, since this folder's first dex">told before, since</th></tr></thead><tbody>${ORDER.filter(s=>tested.starts[s]).map(s=>row(START_NAME[s],tested.starts[s],(since.starts||{})[s],(tested.commonest||{})[s])).join('')}${row('all',whole(tested),since.laws?whole(since):null,null)}</tbody></table>${(t.wrong||[]).length?`<div class=muted>The last told wrong: ${t.wrong.slice(-5).map(w=>`${lawLink(w.law)} from ${esc(START_NAME[w.start]||w.start)}, told ${esc(SYS.endWord(w.told))}, came ${esc(SYS.endWord(w.came))}`).join('; ')}.</div>`:''}</details>`}
  function spreadText(c,d=2){return c?`${fix(c.middle,d)} <span class=muted>${fix(c.least,d)} to ${fix(c.most,d)}</span>`:''}
  function renderPage(){
    const host=document.getElementById('classesBody');
    if(!host)return;
    const p=page;
    if(!p||p.error||!p.words){SYS.patchHtml(host,`<div class=cls-back><a href="${esc(SYS.route('/dex'))}" data-gsd-page="classes">every class</a></div><div class=empty>${esc((p&&p.error)||'reading the class')}</div>`);return}
    const dyn=p.dynamics||{};
    const said=dyn=>[['beta','beta'],['locality','locality'],['swap','share of swaps']].filter(([k])=>dyn[k]).map(([k,name])=>`${name} ${spreadText(dyn[k])}`).join(' &middot; ');
    const facts=`<div class=cls-head><b>C${esc(p.number)}</b> ${num(p.laws)} laws, ${num(dyn.zero_temperature||0)} at zero temperature. ${(p.shared||[]).length?`Every law holds ${p.shared.map(esc).join(', ')}.`:'No term is in every law.'} <span class=muted>${said(dyn)}</span></div>
      <div class=cls-words-long>${ORDER.map(s=>`<span class="${wordClass(p.words[s])}"><b>${esc(START_NAME[s])}</b> ${esc(SYS.endWord(p.words[s]))}</span>`).join('')}</div>`;
    const g=p.largest||{},rounded=v=>String(Number(Number(v).toPrecision(4)));
    const near=g.laws?`, with ${num(g.near)} of the ${num(g.laws)} laws of its terms and dynamics close by`:'';
    const bounds=Object.entries(g.bounds||{}).map(([k,[lo,hi]])=>`${esc(k)} ${rounded(lo)}${lo===hi?'':` to ${rounded(hi)}`}`).join('; ');
    const asked=(p.asked||[]).map(r=>{const h=(p.held||{})[r.name]||{};return `${esc(r.name)}: <b>${esc(h.status||'missing')}</b> ${(r.sizes||[]).map(n=>`${num(n)} ${esc((h.sizes||{})[String(n)]||'missing')}`).join(', ')}`}).join('; ');
    const looks=new Map();Object.entries(p.tags||{}).forEach(([t,n])=>{const at=t.indexOf(': '),from=t.slice(0,at),look=t.slice(at+2);if(!looks.has(look))looks.set(look,[]);looks.get(look).push([START_NAME[from]||from,n])});
    const said1=([look,froms])=>`${esc(look)}: ${froms.map(([f,n])=>`${esc(f)} ${num(n)}`).join(', ')}`,every=[...looks.entries()].sort((x,y)=>y[1].reduce((t,[,n])=>t+n,0)-x[1].reduce((t,[,n])=>t+n,0)).map(said1),tags=every.slice(0,3).join('; ')+(every.length>3?` <span title="${every.slice(3).join('; ')}">and ${num(every.length-3)} more</span>`:'');
    const more=`${p.centre?`<div>Its centre: ${lawLink(p.centre)}${near}.${asked?` <span class=muted>What a centre must hold: ${asked}.</span>`:''}</div>`:''}${bounds?`<div class=muted>The largest of its ${num(p.signatures)} set${p.signatures===1?'':'s'} of terms: ${esc((g.terms||[]).join(', '))}; ${esc(g.dynamics||'')}; ${bounds}.</div>`:''}${(p.regions||[]).length?`<div class=muted>Zones: ${p.regions.map(esc).join(', ')}.</div>`:''}${tags?`<div class=muted title="beside the class, never what makes it: how many of its laws carry each">How its laws' graphs look, by start: ${tags}.</div>`:''}`;
    const starts=`<h3>Each start by size <span class=muted>the middle law's value, then the least to the most</span></h3>${ORDER.filter(s=>p.starts&&p.starts[s]).map(s=>`<details class=dex-fold data-key="s${s}"${s==='empty'?' open':''}><summary class="${wordClass(p.words[s])}"><b>${esc(START_NAME[s])}</b> ${esc(SYS.endWord(p.words[s]))}</summary><table class=cls-table><thead><tr><th>N</th><th>laws</th>${PROBES.map(([,n])=>`<th>${esc(n)}</th>`).join('')}</tr></thead><tbody>${(p.sizes||[]).filter(n=>p.starts[s][String(n)]).map(n=>{const c=p.starts[s][String(n)],laws=Math.max(...Object.values(c).map(x=>x.laws));return `<tr data-key="n${n}"><td>${num(n)}</td><td>${num(laws)}</td>${PROBES.map(([q])=>`<td>${c[q]?spreadText(c[q])+(c[q].laws<laws?` <span class=muted>(${num(c[q].laws)})</span>`:''):''}</td>`).join('')}</tr>`}).join('')}</tbody></table></details>`).join('')}`;
    const probe=q=>(PROBES.find(([k])=>k===q)||[0,q])[1],start=s=>START_NAME[s]||s;
    const apart=(p.apart||[]).length?`<h3>Apart <span class=muted title="${esc((p.said||{}).far||'')}">${num(p.apart.length)} of its laws read far from the rest at their largest size</span></h3><table class=cls-table><thead><tr><th>law</th><th>N</th><th>farthest at</th><th>its value</th><th>the class's middle</th><th>and</th></tr></thead><tbody>${p.apart.map(a=>`<tr data-key="a${esc(a.law)}"><td>${lawLink(a.law)}</td><td>${num(a.n)}</td><td>${esc(probe(a.what))} from ${esc(start(a.start))}</td><td>${fix(a.value,3)}</td><td>${fix(a.middle,3)}</td><td class=muted${(a.also||[]).length?` title="${esc(a.also.map(o=>`${probe(o.what)} from ${start(o.start)}: ${fix(o.value,3)}, the middle ${fix(o.middle,3)}`).join('\n'))}"`:''}>${(a.also||[]).length?`${num(a.also.length)} more`:''}</td></tr>`).join('')}</tbody></table>`:'<h3>Apart <span class=muted>no law reads far from the rest</span></h3>';
    const differs=c=>(c.differs||[]).map(d=>`${esc(start(d.start))} ${esc(SYS.endWord(d.there))}, here ${esc(SYS.endWord(d.here))}`).join('; '),pct=v=>`${Math.round(100*v)}%`,other=c=>`<a href="${esc(classHref(c.number))}" data-gsd-page="classes">C${esc(c.number)}</a>`;
    const by=(c,b)=>!b?'':`${b.told?'':'<span class=muted>no single number does; the best: </span>'}${esc(b.what)} ${esc(b.side)} ${rounded(b.at)}: ${pct(b.mine)} of C${esc(p.number)}, ${pct(b.theirs)} of C${esc(c.number)}`;
    const nearest=((p.near||{}).classes||[]).length?`<h3>Its nearest classes <span class=muted title="${esc((p.said||{}).near||'')}">and the one number that best tells them apart</span></h3><table class=cls-table><thead><tr><th>class</th><th>laws</th><th>what differs</th><th>told by</th></tr></thead><tbody>${p.near.classes.map(c=>`<tr data-key="n${esc(c.number)}"><td>${other(c)}</td><td>${num(c.laws)}</td><td>${differs(c)}</td><td>${by(c,c.by)||`<span class=muted>too few laws here to say</span>`}</td></tr>`).join('')}</tbody></table>`:'';
    const small=((p.near||{}).small||[]).length?`<div class=muted>One start away, of fewer laws: ${p.near.small.map(c=>`${other(c)} (${differs(c)}; ${num(c.laws)})`).join(', ')}.</div>`:'';
    const limits=SYS.limitsHtml(p.limits,{of:'its centre',startName:start});
    const members=`<h3>Its laws <span class=muted>${num((p.members||[]).length)}</span></h3><table class=cls-table><thead><tr>${heads('members',LAW_COLS)}</tr></thead><tbody>${sorted(p.members||[],'members',LAW_COLS).map(m=>`<tr data-key="m${esc(m.law)}"><td>${lawLink(m.law)}</td><td class=muted>${esc(m.code||'')}</td><td>${num(m.score)}</td><td>${(m.terms||[]).map(esc).join(', ')}</td><td>${m.to_n?num(m.to_n):''}</td><td>${m.zero_temperature?'cold':''}${m.apart?` <span class=warn>apart ${num(m.apart)}</span>`:''}</td></tr>`).join('')}</tbody></table>`;
    const terms=`<h3>Terms <span class=muted>${num((p.terms||[]).length)}; the weight is the middle law's, then the least to the most</span></h3><table class=cls-table><thead><tr><th>term</th><th>laws</th><th>weight</th></tr></thead><tbody>${(p.terms||[]).map((t,i)=>`<tr data-key="t${i}"><td>${esc(t.term)}</td><td>${num(t.weights.laws)}</td><td>${spreadText(t.weights,3)}</td></tr>`).join('')}</tbody></table>`;
    SYS.patchHtml(host,`<div class=cls-back><a href="${esc(SYS.route('/dex'))}" data-gsd-page="classes">every class</a></div>`+facts+more+filmsOf(p)+regionHtml(p)+makesHtml(p)+starts+limits+nearest+small+apart+members+terms);
    wireSorts(host,renderPage)}
  const long=s=>SYS.duration(s,'long'),hours=s=>SYS.duration(s,'dex-hours'),spanOf=b=>b?`${long(b[0])} to ${long(b[1])}`:'';
  function timeRow(name,left,between,ends){return `<tr><td>${name}</td><td>${esc(long(left))}</td><td class=muted>${esc(spanOf(between))}</td><td>${ends?esc(window.GSD_MAP.dayClock(ends)):''}</td></tr>`}
  function bar(share,live){return SYS.progressBar({classes:`dex-phase-bar${live?' live':''}`,fraction:Math.max(0,Math.min(1,share||0)),decimals:1})}
  function checkHtml(p){
    const c=p.check,to=`N=${num(p.level||p.first)}`;
    if(!c)return `<div class=empty>${(p.dexes||[]).length?'the dex is being read in':'no dex is being checked: put one in the watched folder'}</div>`;
    const bad=c.differ||[],match=`<b>${num(c.matching)}</b> match their record so far, ${bad.length?`<b class=bad>${num(bad.length)} differ</b>: ${bad.slice(0,5).map(lawLink).join(', ')}${bad.length>5?` and ${num(bad.length-5)} more`:''}`:'none differ'}`;
    if(c.ended&&!c.laws)return '<div class=empty>no law of these dexes is run again: their laws are archived</div>';
    if(c.ended)return `<div><b>${lawsOf(c.laws)} ${+c.laws===1?'is':'are'} checked to ${to}</b>${c.ended_utc?`, done ${esc(window.GSD_MAP.dayClock(c.ended_utc))}`:''}: ${match.replace(' so far','')}.</div>${bar(1)}`;
    const now=c.now,next=c.next,whole=c.whole;
    const at=now?`N=${num(now.n)} is running and <b>${num(now.laws)} of ${num(now.of)}</b> law${+now.of===1?' is':'s are'} through it`:'its first runs are being queued';
    return `<div><b>${lawsOf(c.laws)} ${+c.laws===1?'is':'are'} being checked to ${to}</b>: ${at}.</div>${bar(c.share,true)}<div class=dxp-share>${num(Math.floor(1000*(c.share||0))/10)}% of the work; ${match}.</div>`
      +(whole?`<table class="cls-table dxp-times"><thead><tr><th></th><th>time left</th><th title="nine in ten times told on dex 195 fell inside the range that was told with them">between</th><th>done about</th></tr></thead><tbody>${timeRow(`this size, N=${num(now.n)}`,now.left_seconds,now.between_seconds,now.ends_utc)}${next?timeRow(`the next, N=${num(next.n)}`,next.left_seconds,next.between_seconds,next.ends_utc):''}${timeRow('all of it',whole.left_seconds,whole.between_seconds,whole.ends_utc)}</tbody></table>`:'')
      +window.GSD_MAP.warnLine({sizes:now?[now]:[],quiet:c.quiet})}
  function largerHtml(p){
    const more=(p.larger||[]).filter(r=>r.laws>0),asked=p.level>p.first&&p.check&&!p.check.ended;
    if(!more.length&&!asked)return '';
    const row=r=>`<div class=dxp-more><button type=button class=gsd-control data-dex-level="${r.n}"${pressing?' disabled':''}>check to N=${num(r.n)}</button> ${+r.seconds?`about ${esc(long(r.seconds))} more (${esc(spanOf(r.between_seconds))}), ${esc(hours(r.core_seconds))} of one worker`:'how long it takes is not known before a size has run'}, up to ${num(r.laws)} laws</div>`;
    return `<h3 title="${esc(p.words||'')}">Check further <span class=muted>a size opens once every law is through the one below</span></h3>${more.map(row).join('')}${asked?`<div class=dxp-more><button type=button class=gsd-control data-dex-level="${p.first}"${pressing?' disabled':''}>stop at N=${num(p.first)}</button> runs under way finish, no larger one starts</div>`:''}`}
  function dexLine(d){
    const held=d.state==='being checked'||d.state==='checked';
    const facts=held?[`<b>${num(d.laws)}</b> law${+d.laws===1?'':'s'}`,`${num(d.new)} new`,d.shared?`${num(d.shared)} another dex holds too`:'',d.state==='checked'?'all checked':`${num(d.compared||0)} compared so far`,d.differ?`<b class=bad>${num(d.differ)} differ</b>`:'',d.not_run?`${num(d.not_run)} archived, not run`:''].filter(Boolean).join(', '):`${esc(d.state)}${d.state==='being read in'&&d.bytes?`, ${num(Math.max(1,Math.round(d.bytes/1e6)))} MB`:''}${d.why?`: ${esc(d.why)}`:''}`;
    return `<div class=dxp-dex data-key="d${esc(d.name)}"><code>${esc(d.name)}</code> <span>${facts}${d.in_folder?'':held?' <span class=muted>(taken out of the folder)</span>':': taken out of the folder'}</span>${held?bar(d.share,d.state==='being checked'):''}</div>`}
  function renderProgress(){
    const host=document.getElementById('dexProgress'),box=document.getElementById('dexProgressBox');
    if(!host||!box)return;
    box.hidden=numberAsked()!=null;
    const p=progress;
    if(!p)return;
    const dexes=(p.dexes||[]).map(dexLine).join('');
    SYS.patchHtml(host,`${p.error?`<div class="empty warn">how far the check is could not be read: ${esc(p.error)}</div>`:checkHtml(p)}${largerHtml(p)}${said?`<div class=dxp-said>${esc(said)}</div>`:''}<h3 title="a dex put into this folder is read in by itself, one that is taken out is let go; several are one pool: a law two of them hold runs once and is compared with both">Watched folder <code>${esc(p.folder||p.why||'')}</code></h3>${dexes||'<div class=empty>no dex in it</div>'}`);
    host.querySelectorAll('[data-dex-level]').forEach(b=>{b.onclick=()=>press(+b.dataset.dexLevel)})}
  async function press(n){
    if(pressing)return;
    pressing=true;said='';renderProgress();
    try{const done=(await SYS.postJson('/api/focus',{do:'dex_level',n})).dex_level;said=n>done.before?`the dex is checked on to N=${num(n)}: ${num(done.laws)} laws go on now, the rest as they come through N=${num(done.before)}`:`the dex is checked to N=${num(n)}`;progress=await SYS.getJson('/api/focus/dex-progress')}
    catch(err){said=String(err&&err.message||err)}
    finally{pressing=false;renderProgress()}}
  async function refreshProgress(){
    refreshEven().catch(()=>{});
    refreshSheets().catch(()=>{});
    refreshEdges().catch(()=>{});
    if(window.GSD_ACTIVE_PAGE!=='classes'||numberAsked()!=null||pressing)return renderProgress();
    progress=await SYS.getJson('/api/focus/dex-progress');renderProgress()}
  let even=null,evenAt=0,evenOpen=null,evenSaid='';
  const shareWords=s=>s===0?'off':s===1?'all':`1 in ${Math.round(1/s)}`;
  function renderEven(){
    const box=document.getElementById('dexEvenBox'),host=document.getElementById('dexEven'),count=document.getElementById('dexEvenCount');
    if(!box||!host)return;
    box.hidden=numberAsked()!=null||!even;
    if(!even)return;
    if(count)count.textContent=even.count?num(even.count):'';
    const laws=even.laws||[],shares=(even.shares||[]).includes(even.share)?even.shares:[...(even.shares||[]),even.share],key=l=>`${l.law}:${l.n}`;
    const buttons=shares.map(s=>`<button type=button class="gsd-control${s===even.share?' active':''}" data-admin-write data-even-share="${esc(s)}" aria-pressed="${s===even.share}">${esc(shareWords(s))}</button>`).join('');
    const going=`${num(even.made)} made by themselves${even.running||even.queued?`, ${num(even.running)} being made, ${num(even.queued)} waiting`:''}`;
    const row=l=>{const so=(l.starts||[]).map(s=>START_NAME[s]||s),other=(l.settled||[]).filter(s=>!(l.starts||[]).includes(s)).map(s=>START_NAME[s]||s),open=evenOpen===key(l);
      return `<tr data-key="e${esc(key(l))}"><td>${lawLink(l.law)}</td><td>${num(l.n)}</td><td>${num(l.links)}</td><td title="${esc(so.join(', '))}">${num(so.length)}</td><td title="${esc(other.join(', '))}">${num(other.length)}</td><td>${l.videos?`<button type=button class=gsd-control data-even-open="${esc(key(l))}" aria-expanded="${open}">${open?'hide':'show'} ${num(l.videos)}</button>`:'\u2014'}${l.on_the_way?` <span class=muted>${num(l.on_the_way)} on the way</span>`:''}</td></tr>`
        +(open?`<tr data-key="o${esc(key(l))}"><td colspan=6><div class=cls-films>${(l.films||[]).slice().sort((a,b)=>ORDER.indexOf(a.start)-ORDER.indexOf(b.start)||a.seed-b.seed).map(filmCell).join('')}</div></td></tr>`:'')};
    SYS.patchHtml(host,`<div class=toolbar title="${esc(even.said||'')}"><span class=muted>made by themselves only of each class\u2019s central law, once the dex has confirmed it, on this share of the workers</span>${buttons} <span class=muted>${going}</span></div>${evenSaid?`<div class="warn">${esc(evenSaid)}</div>`:''}`
      +(laws.length?`<table class=cls-table><thead><tr><th>law</th><th>N</th><th title="the links of every node of the graph it ends on">links a node</th><th title="the starts that ended so">starts so</th><th title="the starts that settled on something else">otherwise</th><th>videos</th></tr></thead><tbody>${laws.map(row).join('')}</tbody></table>`:'<div class=empty>no law of the dex has ended so from two starts yet</div>'));
    host.querySelectorAll('[data-even-share]').forEach(b=>{b.onclick=()=>pressEven(Number(b.dataset.evenShare))});
    host.querySelectorAll('[data-even-open]').forEach(b=>{b.onclick=()=>openEven(b.dataset.evenOpen)});
    if(evenOpen)SYS.playOn(host.querySelector('.cls-films'))}
  function openEven(which){
    evenOpen=evenOpen===which?null:which;renderEven();
    const host=document.getElementById('dexEven');
    if(evenOpen&&host)SYS.playTogether(host.querySelector('.cls-films'))}
  async function pressEven(share){
    evenSaid='';
    try{even=(await SYS.postJson('/api/focus',{do:'own_films',share})).own_films;evenAt=Date.now()}catch(err){evenSaid=String(err&&err.message||err)}
    renderEven()}
  async function refreshEven(now=false){
    if(window.GSD_ACTIVE_PAGE==='classes'&&numberAsked()==null&&(now||Date.now()-evenAt>=15000)){evenAt=Date.now();even=await SYS.getJson('/api/focus/own-films')}
    renderEven()}
  let sheets=null,sheetsAt=0;
  const SHEETS_SHOWN=40,SHEET_MANY={'torus':'tori','Klein bottle':'Klein bottles','sphere':'spheres','projective plane':'projective planes'};
  function sheetChip(k){
    const from=Object.entries(k.starts||{}).map(([s,n])=>`${START_NAME[s]||s} ${n}`).join(', '),steps=Object.entries(k.sizes||{}).sort((a,b)=>b[1]-a[1]).map(([said,n])=>`${n} of ${said}`).join('; ');
    const name=k.kind==='apart'?`${num(k.runs)} as ${k.name}`:`${num(k.runs)} ${k.runs===1?k.name:SHEET_MANY[k.name]||k.name}`;
    return `<span class="dex-chip good" data-surface="${esc(k.name)}" title="${esc(`from ${from}${steps?`; steps: ${steps}`:''}${k.betti?`; Betti numbers ${k.betti.join(' ')}`:''}`)}">${esc(name)}${k.faces==='triangles'?' of triangles':''}</span>`}
  const ofRuns=pair=>pair?`<td class="${pair[0]?'':'muted'}">${num(pair[0])} of ${num(pair[1])}</td>`:'<td class=muted>\u2014</td>';
  function renderSheets(){
    const box=document.getElementById('dexSheetsBox'),host=document.getElementById('dexSheets'),count=document.getElementById('dexSheetsCount');
    if(!box||!host)return;
    box.hidden=numberAsked()!=null||!sheets||!sheets.asked;
    if(box.hidden)return;
    const laws=sheets.laws||[],shown=laws.slice(0,SHEETS_SHOWN);
    if(count)count.textContent=laws.length?num(laws.length):'';
    const row=l=>l.sizes.map((s,at)=>`<tr data-key="s${esc(l.law)}:${esc(s.n)}"><td>${at?'':lawLink(l.law)}</td><td>${num(s.n)}</td>${ofRuns((s.grown||{}).empty)}${ofRuns((s.grown||{}).given)}${ofRuns([s.closed,s.ended])}<td>${s.kinds.filter(k=>k.kind==='closed'||k.kind==='apart').map(sheetChip).join(' ')}${s.probes?`<div class=muted>the probes read ${esc(SYS.sheetsRead(s.probes))}</div>`:''}</td></tr>`).join('');
    const rest=[laws.length>shown.length?`and ${num(laws.length-shown.length)} more, not listed`:'',sheets.none?`of ${num(sheets.none)} other law${sheets.none===1?'':'s'} no run closed`:'',sheets.left?`${num(sheets.left)} ended runs still to be read`:''].filter(Boolean).join('; ');
    SYS.patchHtml(host,`<div title="${esc(sheets.said||'')}">${laws.length?`<table class=cls-table><thead><tr><th>law</th><th>N</th><th title="runs that began with no links and ended closed">from empty</th><th title="runs that began with links at random and ended closed">from random</th><th title="ended runs that are closed, from every start">all starts</th><th>what they are</th></tr></thead><tbody>${shown.map(row).join('')}</tbody></table>`:'<div class=empty>no ended run has closed up yet</div>'}${rest?`<div class=muted>${esc(rest)}.</div>`:''}</div>`)}
  async function refreshSheets(){
    if(window.GSD_ACTIVE_PAGE==='classes'&&numberAsked()==null&&Date.now()-sheetsAt>=(sheets&&sheets.left?2000:sheets&&!sheets.asked?300000:20000)){sheetsAt=Date.now();sheets=await SYS.getJson('/api/focus/surfaces')}
    renderSheets()}
  let edges=null,edgesAt=0;
  const about=v=>v==null?'':String(+(+v).toPrecision(4)),AXIS_NAME={degree_anchor:'degree anchor','degree_anchor degree':'degree it asks for',induced_square_count:'induced squares',square_edge_overlap:'square overlap',beta:'beta (colder is higher)','additions among in and out':'additions among in and out'};
  const axisName=a=>AXIS_NAME[a]||String(a).replace(/_/g,' '),valuesOf=v=>Object.entries(v||{}).map(([k,x])=>`${esc(axisName(k))} ${esc(about(x))}`).join(', ')||'as drawn';
  const sweepsOf=t=>t&&t.slow_sweep!=null?`${num(Math.round(t.slow_sweep))} sweeps`:'';
  function edgeCell(e){
    if(!e)return '<td class=muted>it begins there</td>';
    if(e.lost_at==null)return `<td class="${e.closed?'':'muted'}">${e.closed?'held as far as tried, ':'held so far to '}${esc(about(e.held_to))}</td>`;
    const lost=e.at_lost,word=lost&&(lost.else||[])[0];
    return `<td class="${e.closed?'':'muted'}" title="${esc(lost?`${lost.yes} of ${lost.asked} seeds still do it at ${about(e.lost_at)}`:'')}">${e.closed?'':'so far '}between <b>${esc(about(e.held_to))}</b> and ${esc(about(e.lost_at))}${word?` <span class=muted>then ${esc(word[0])}</span>`:''}</td>`}
  function edgesOf(l){
    const rows=Object.entries(l.edges||{}).map(([axis,e])=>{const sides=[e.down,e.up];if(+e.own<0)sides.reverse();return `<tr data-key="g${esc(l.law)}:${esc(l.n)}:${esc(axis)}"><td>${esc(axisName(axis))}</td>${edgeCell(sides[0])}<td>${esc(about(e.own))}</td>${edgeCell(sides[1])}</tr>`}).join('');
    const b=l.best,d=l.drawn,gain=b&&d&&b.slow_sweep&&d.slow_sweep?d.slow_sweep/b.slow_sweep:null;
    const fast=b&&b.law!==l.law?`<div>Fastest so far: ${lawLink(b.law)}, ${valuesOf(b.values)}: ${sweepsOf(b)} for its slowest quarter of seeds, ${sweepsOf(d)} as drawn${gain?`, <b>${num(Math.round(10*gain)/10)} times sooner</b>`:''}.</div>`:l.phase==='done'&&l.n===64?'<div>No law between the edges is faster by a fifth.</div>':'';
    return `<div data-key="l${esc(l.law)}:${esc(l.n)}"><div>${lawLink(l.law)} at N=${num(l.n)}: ${l.word?`<b>${esc(l.word)}</b>, ${num(Math.round(100*(l.share||0)))}% of its seeds`:'its own seeds run first'}. <span class=muted>${l.phase==='done'?'Done':`Now: ${esc(l.phase)}`}; ${lawsOf(l.laws)} tried, ${num(l.done||0)} of ${num(l.runs||0)} runs in${l.given_up?`, ${num(l.given_up)} of them left early`:''}.</span></div>`
      +(rows?`<table class=cls-table><thead><tr><th>parameter</th><th>lost below</th><th>as drawn</th><th>lost above</th></tr></thead><tbody>${rows}</tbody></table>`:'')+fast+'</div>'}
  function renderEdges(){
    const box=document.getElementById('dexEdgesBox'),host=document.getElementById('dexEdges');
    if(!box||!host)return;
    box.hidden=numberAsked()!=null||!edges||!(edges.asked||(edges.laws||[]).length);
    if(!box.hidden)SYS.patchHtml(host,`<div title="${esc(edges.said||'')}">${(edges.laws||[]).map(edgesOf).join('')||'<div class=empty>put a law\'s file into the import folder: its edges are looked for by themselves</div>'}</div>`)}
  async function refreshEdges(){
    if(window.GSD_ACTIVE_PAGE==='classes'&&numberAsked()==null&&Date.now()-edgesAt>=10000){edgesAt=Date.now();edges=await SYS.getJson('/api/focus/law-edges')}
    renderEdges()}
  function filmCell(f){
    const where=`${START_NAME[f.start]||f.start}, N=${num(f.n)}, seed ${f.seed}`,at=`/api/focus/film?attempt=${encodeURIComponent(f.attempt)}&part=`;
    return `<figure class=cls-film data-key="f${esc(f.attempt)}"><video controls loop muted playsinline preload=none${f.cover?` poster="${esc(SYS.videoSize(SYS.api(at+'cover')))}"`:''} src="${esc(SYS.videoSize(SYS.api(at+'film')))}" title="the video of ${esc(SYS.lawName(f.law))} from ${esc(where)}, shown by its last frame"></video><figcaption>${lawLink(f.law)}<br>${esc(where)}</figcaption></figure>`}
  function filmsOf(p){
    const held=films&&films.number===p.number?films.rows:[];
    return held.length?`<h3>Its laws, visualized <span class=muted>each by its last frame, by start</span></h3><div class=cls-films>${held.slice().sort((a,b)=>ORDER.indexOf(a.start)-ORDER.indexOf(b.start)||b.n-a.n||a.law.localeCompare(b.law)).map(filmCell).join('')}</div>`:''}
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
    renderProgress();
    if(asked==null)renderList();else renderPage()}
  SYS.every('classes',refresh);
  SYS.every('dex-progress',refreshProgress);
  window.GSD_CLASSES={refresh,refreshProgress,refreshEven,renderEven,openEven,pressEven,renderProgress,sortBy,press,matches,render:()=>numberAsked()==null?renderList():renderPage(),ORDER,START_NAME};
})();
