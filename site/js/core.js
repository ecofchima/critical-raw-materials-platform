/* Loading, names, numbers, colours and downloads. Shared by every page. */
'use strict';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const cache={};
/* d3.csvParse builds code from the first line, which the safety rules of the server forbid. This reads the rows and makes the same objects */
const table=t=>{const[h=[],...R]=d3.csvParseRows(t);return R.map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]||''])))};
const load=(f,kind)=>cache[f]??=fetch('data/'+f).then(r=>{if(!r.ok)throw Error(f+' could not be loaded');return kind==='json'?r.json():r.text().then(table)}).catch(e=>{delete cache[f];throw e});
const maybe=(f,kind)=>load(f,kind).catch(()=>null);           // a table that may not exist yet
const EU27='AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split(' '), inEU=new Set(EU27);
const ENT=['CHN','USA','EU','MEX','S19','JPN','KOR','COD'];    // these keep one colour on every chart
const colour=c=>ENT.includes(c)?`var(--${c})`:'var(--other)';
const STAGE={raw:'Raw',processed:'Processed',component:'Component',scrap:'Scrap and residues'};
const DB={};                                                   // tables loaded once at the start
const cname=c=>DB.names?.get(c)||c;
async function boot(){
  const [m,c,w,e,k,g]=await Promise.all([load('materials.json','json'),load('countries.csv'),load('materials_world.csv'),load('economy_materials.csv'),load('codes.csv'),load('glossary.csv')]);
  Object.assign(DB,{materials:m,world:w,economy:e,codes:k,glossary:g,names:new Map(c.map(r=>[r.iso3,r.name])),countries:c,by:new Map(m.map(x=>[x.slug,x])),wby:new Map(w.map(x=>[x.material,x]))});
}
/* numbers. Money comes in thousand US dollars */
const sig=(v,n=3)=>{const d=Math.max(0,n-1-Math.floor(Math.log10(Math.abs(v)||1)));return v.toLocaleString('en-US',{maximumFractionDigits:Math.min(d,4)})};
const money=k=>{const v=k*1e3,a=Math.abs(v);return a>=1e12?'$'+sig(v/1e12)+' trillion':a>=1e9?'$'+sig(v/1e9)+' billion':a>=1e6?'$'+sig(v/1e6)+' million':a>0?'$'+Math.round(v).toLocaleString('en-US'):'$0'};
const pct=s=>{const v=s*100;return v===0?'0%':v>99.5&&v<100?'over 99%':v>=10?Math.round(v)+'%':v>=.1?sig(v,2)+'%':'under 0.1%'};
/* trade files */
const DATASET='BACI HS2007, release V202601 (CEPII), as prepared in the CRMP trade dataset. Own calculation';
const trade=s=>cache['t-'+s]??=load(`trade/${s}.csv`).then(R=>{const o=[];for(const r of R){const g=r.group,sh=g.endsWith('*'),st=sh?g.slice(0,-1):g;for(const p of r.buyer_and_value_kusd.split(' ')){const i=p.indexOf(':');o.push({y:+r.year,o:r.exporter,d:p.slice(0,i),v:+p.slice(i+1),g:st,sh})}}return o});
/* EU members are joined and their trade with each other is left out, except when one of them is the economy in view */
function euJoin(F,keep){const m=new Map();for(const f of F){let a=f.o,b=f.d;const ea=inEU.has(a),eb=inEU.has(b);if(keep){if(ea&&eb&&a!==keep&&b!==keep)continue;if(ea&&a!==keep&&b!==keep)a='EU';if(eb&&b!==keep&&a!==keep)b='EU'}else{if(ea&&eb)continue;if(ea)a='EU';if(eb)b='EU'}const k=f.y+a+'|'+b+'|'+f.g+f.sh,x=m.get(k);x?x.v+=f.v:m.set(k,{...f,o:a,d:b})}return[...m.values()]}
const hhi=v=>{const t=d3.sum(v);return t?d3.sum(v,x=>(x/t)**2):0};
/* codes behind a material or a view */
const codesOf=(name,stage,shared)=>DB.codes.filter(c=>c.material===name&&c.used==='1'&&(!stage||stage==='all'||c.stage===stage)&&(shared||c.shared==='0'));
const onlyShared=name=>{const c=DB.codes.filter(c=>c.material===name&&c.used==='1');return c.length>0&&c.every(x=>x.shared==='1')};
/* specialist words: [[anode]] or [[foil|copper foil]] in a text */
const gloss=t=>esc(t).replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g,(_,a,b)=>{const g=DB.glossary.find(x=>x.term.toLowerCase()===a.toLowerCase());return g?`<dfn tabindex="0" data-g="${esc(g.term)}">${b||a}</dfn>`:(b||a)});
/* tooltip */
const tip=$('#tip');
function showTip(lines,x,y){tip.replaceChildren(...lines.filter(Boolean).map((t,i)=>Object.assign(document.createElement(i?'span':'b'),{textContent:t})));tip.hidden=false;const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=Math.max(8,Math.min(innerWidth-w-8,x+14))+'px';tip.style.top=(y+18+h>innerHeight?Math.max(8,y-h-12):y+18)+'px'}
const hideTip=()=>{tip.hidden=true};
addEventListener('scroll',hideTip,{passive:true});addEventListener('keydown',e=>{if(e.key==='Escape')hideTip()});
for(const ev of['pointerover','focusin'])document.addEventListener(ev,e=>{const d=e.target.closest?.('dfn');if(!d)return;const g=DB.glossary.find(x=>x.term===d.dataset.g),b=d.getBoundingClientRect();showTip([g.term,g.plain],b.left,b.bottom-8)});
for(const ev of['pointerout','focusout'])document.addEventListener(ev,e=>{if(e.target.closest?.('dfn'))hideTip()});
/* downloads: on a normal web host the browser saves the file; inside Claude the page asks the app to save it */
const inClaude=()=>!!window.claude?.use;
async function save(name,data){
  if(inClaude()){const d=await window.claude.use('downloads').catch(()=>null);if(d){await d.save({filename:name,data});return}throw Error('This view does not allow downloads.')}
  const a=document.createElement('a');a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type:'text/csv;charset=utf-8'}));a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4e3)}
const say=(b,t)=>{const o=b.dataset.t??=b.textContent;b.textContent=t;setTimeout(()=>b.textContent=o,2600)};
async function trySave(b,name,make){try{await save(name,await make());say(b,'Saved')}catch(e){say(b,/declin|cancel|denied|abort/i.test(e?.message+e?.code)?'Not saved':e?.message?.startsWith('This view')?e.message:'Could not save. Try again')}}
