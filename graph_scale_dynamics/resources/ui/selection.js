(function(){
  'use strict';
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const num=v=>(+v||0).toLocaleString('en-US');
  const UNDER_WAY='under way',WAITING='waiting',SETTLED='settled';
  function ladder(facts,keep){
    const by=new Map();
    const at=n=>{n=+n;if(!by.has(n))by.set(n,{n,laws:0,under_way:0,settled:Object.create(null),waiting:0,scoring:0});return by.get(n)};
    for(const row of facts||[]){
      if(keep&&!keep.has(row[0]+'|'+row[1]))continue;
      const [,,rungs,word,rule,atN,nextN,score,scoreN]=row;
      for(const n of rungs||[])at(n).laws++;
      if(word===UNDER_WAY&&nextN!=null)at(nextN).under_way++;
      else if(word===SETTLED&&atN!=null){const s=at(atN).settled,k=rule||'a condition';s[k]=(s[k]||0)+1}
      else if(word===WAITING&&atN!=null)at(atN).waiting++;
      if(score>0&&scoreN!=null)at(scoreN).scoring++;
    }
    return [...by.keys()].sort((a,b)=>a-b).map(n=>by.get(n));
  }
  function deepest(row){const r=row&&row[2]||[];return r.length?Math.max(...r):null}
  function render(rows,opts){
    opts=opts||{};
    if(!rows||!rows.length)return `<div class=empty>${esc(opts.empty||'no law of the selection has a reading yet')}</div>`;
    const rules=new Map();
    for(const r of rows)for(const [k,v] of Object.entries(r.settled||{}))rules.set(k,(rules.get(k)||0)+v);
    const gates=[...rules.keys()].sort((a,b)=>rules.get(b)-rules.get(a)||a.localeCompare(b));
    const cell=v=>(+v||0)?`<b>${esc(num(v))}</b>`:'<span class=muted>0</span>';
    const sum=k=>rows.reduce((t,r)=>t+(+r[k]||0),0);
    const head=`<tr><th title="the graph size N, in nodes">size</th><th title="laws of the selection with a reading at this size">reached</th><th title="laws of the selection whose next size is this one, running or queued">running or queued</th>${gates.map(g=>`<th title="laws of the selection settled at this size by ${esc(g)}">settled: ${esc(g)}</th>`).join('')}<th title="laws of the selection read to this size and waiting to be extended past it">waiting to be extended</th><th title="laws of the selection whose score was read at this size">scoring</th></tr>`;
    const body=rows.map(r=>`<tr><td><code>N=${esc(num(r.n))}</code></td><td class=num>${cell(r.laws)}</td><td class=num>${cell(r.under_way)}</td>${gates.map(g=>`<td class=num>${cell((r.settled||{})[g])}</td>`).join('')}<td class=num>${cell(r.waiting)}</td><td class=num>${cell(r.scoring)}</td></tr>`).join('');
    const foot=`<tr class=ladder-total><td><b>all</b></td><td></td><td class=num>${cell(sum('under_way'))}</td>${gates.map(g=>`<td class=num>${cell(rules.get(g))}</td>`).join('')}<td class=num>${cell(sum('waiting'))}</td><td class=num>${cell(sum('scoring'))}</td></tr>`;
    return `<table class="ladder selection-ladder"><thead>${head}</thead><tbody>${body}</tbody><tfoot>${foot}</tfoot></table>`;
  }
  window.GSD_SELECTION={ladder,render,deepest};
})();
