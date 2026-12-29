/* Every chart of the platform goes through figure(): title, text, plot, source, codes, method, data and image. */
'use strict';
const LIGHT={'--bg':'#fff','--ink':'#14172b','--mut':'#5b6078','--line':'#d9dbe6','--soft':'#f1eefa','--grid':'#e7e8ef','--axis':'#a5a9bb','--land':'#e6e7ee','--other':'#8a90a6','--c-brand':'#3247c9','--s0':'#dfe4fb','--s1':'#b4bff5','--s2':'#8493ea','--s3':'#5267da','--s4':'#2c40b8','--s5':'#141f73','--CHN':'#ec4647','--USA':'#257de0','--EU':'#6a4ce2','--MEX':'#008a17','--S19':'#00b894','--JPN':'#ee7fac','--KOR':'#f2a600','--COD':'#f47230','--mark':'#ffe14a','--p1':'#fff','--p2':'#d8d4ea','--p3':'#5c6186'};
const mctx=document.createElement('canvas').getContext('2d');
const tw=(s,z=13,b=400)=>{mctx.font=`${b} ${z}px Archivo, Arial, sans-serif`;return mctx.measureText(s).width};
const clip=(s,w,z=13)=>{if(tw(s,z)<=w)return s;let t=s;while(t.length>1&&tw(t+'…',z)>w)t=t.slice(0,-1);return t.trimEnd()+'…'};
const wrapText=(s,w,z=13,b=400)=>{const o=[];let l='';for(const t of String(s).split(' ')){if(l&&tw(l+' '+t,z,b)>w){o.push(l);l=t}else l=l?l+' '+t:t}if(l)o.push(l);return o};
let figN=0;const figures=new Map();
const resize=new ResizeObserver(E=>{for(const e of E){const f=figures.get(e.target);if(f&&Math.abs(f.w-e.contentRect.width)>2){f.w=e.contentRect.width;f.paint()}}});
/* o: title, sub, codes (rows of codes.csv), codeNote, method, source, link, rows (data to download), file, draw(node,width), legend */
function figure(host,o){
  const f=document.createElement('figure'),id='fig'+(++figN);
  const cs=o.codes?.length?`<details><summary>HS codes used (${o.codes.length})</summary><p>${o.codeNote?esc(o.codeNote)+' ':''}Version HS 2007, six digits.</p><div class="scroll"><table><thead><tr><th>Code</th><th>Position</th><th>Text of the code</th></tr></thead><tbody>${o.codes.map(c=>`<tr><td>${esc(c.hs2007)}</td><td>${esc(STAGE[c.stage]||c.stage)}${c.shared==='1'?', shared code':''}</td><td>${esc(c.description)}</td></tr>`).join('')}</tbody></table></div></details>`:'';
  f.innerHTML=`<h3 id="${id}">${esc(o.title)}</h3><p class="sub">${gloss(o.sub||'')}</p>${o.legend?`<div class="lg">${o.legend.map(l=>`<span><i style="background:${l[1]}"></i>${esc(l[0])}</span>`).join('')}</div>`:''}<div class="plot" role="group" aria-labelledby="${id}"></div><figcaption>Source: ${o.link?`<a href="${esc(o.link)}">${esc(o.source)}</a>`:esc(o.source)}.</figcaption><div class="tools"><button type="button" data-a="jpg">Image (JPG)</button><button type="button" data-a="csv">Data (CSV)</button><button type="button" data-a="tab" aria-expanded="false">Show as table</button></div><div class="tb"></div><details><summary>How this chart is made</summary><p>${gloss(o.method||'')}</p></details>${cs}`;
  host.append(f);const plot=$('.plot',f),st={w:plot.clientWidth||640,paint(){plot.replaceChildren();o.draw(plot,st.w)}};figures.set(plot,st);st.paint();resize.observe(plot);
  const cols=Object.keys(o.rows[0]||{none:''}),csv=()=>d3.csvFormat(o.rows,cols)+'\n';
  $('[data-a=csv]',f).onclick=e=>trySave(e.currentTarget,`crmp-${o.file}.csv`,async()=>csv());
  $('[data-a=jpg]',f).onclick=e=>trySave(e.currentTarget,`crmp-${o.file}.jpg`,()=>jpg(o));
  $('[data-a=tab]',f).onclick=e=>{const b=$('.tb',f),on=!b.innerHTML;e.currentTarget.setAttribute('aria-expanded',on);e.currentTarget.textContent=on?'Hide the table':'Show as table';b.innerHTML=on?tableHTML(o.rows.slice(0,300),cols)+(o.rows.length>300?`<p class="small mut">First 300 of ${o.rows.length} rows. The CSV has them all.</p>`:''):''};
  return f}
const tableHTML=(R,C)=>`<div class="scroll"><table><thead><tr>${C.map(c=>`<th>${esc(c.replace(/_/g,' '))}</th>`).join('')}</tr></thead><tbody>${R.map(r=>`<tr>${C.map(c=>`<td${typeof r[c]==='number'?' class="n"':''}>${esc(typeof r[c]==='number'&&c!=='year'?r[c].toLocaleString('en-US',{maximumFractionDigits:4}):r[c])}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
/* image: the chart is drawn again at one fixed size on white, with title, source and the small CRMP mark */
let fontCSS;const font64=async()=>fontCSS??=await fetch('assets/archivo-latin-wght-normal.woff2').then(r=>r.arrayBuffer()).then(b=>{let s='';for(const c of new Uint8Array(b))s+=String.fromCharCode(c);return`@font-face{font-family:Archivo;src:url(data:font/woff2;base64,${btoa(s)}) format("woff2");font-weight:100 900}`}).catch(()=>'');
async function jpg(o){
  const W=1000,M=40,box=document.createElement('div');box.style.cssText=`position:absolute;left:-9999px;width:${W-2*M}px`;document.body.append(box);o.draw(box,W-2*M);const s=$('svg',box),vb=s.getAttribute('viewBox').split(' ').map(Number),iw=W-2*M,ih=vb[3]*iw/vb[2];
  const T=wrapText(o.title,iw,26,700),plain=(o.sub||'').replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g,(_,a,b)=>b||a),S=wrapText(plain,iw,15),cod=o.codes?.length?'HS 2007 codes: '+(o.codes.length>24?o.codes.length+' codes, listed on the platform':[...new Set(o.codes.map(c=>c.hs2007))].join(', ')):'',N=[...wrapText('Source: '+o.source+'.',iw-250,13),...(cod?wrapText(cod+'.',iw-250,13):[])];
  let y=M+22;const t=(L,z,w,c,lh)=>L.map(l=>{const r=`<text x="${M}" y="${y}" font-size="${z}" font-weight="${w}" fill="${c}">${esc(l)}</text>`;y+=lh;return r}).join('');let out=t(T,26,700,'#14172b',31);y-=4;out+=t(S,15,400,'#5b6078',20);
  if(o.legend){let x=M;y+=6;for(const l of o.legend){const w=tw(l[0],14)+38;if(x+w>W-M){x=M;y+=22}out+=`<rect x="${x}" y="${y-11}" width="12" height="12" rx="3" fill="${l[1]}"/><text x="${x+18}" y="${y}" font-size="14" fill="#14172b">${esc(l[0])}</text>`;x+=w}y+=14}
  y+=6;const inner=s.innerHTML;out+=`<svg x="${M}" y="${y}" width="${iw}" height="${ih}" viewBox="${vb.join(' ')}" overflow="visible">${inner}</svg>`;y+=ih+30;box.remove();const y0=y;out+=t(N,13,400,'#5b6078',17);const H=Math.max(y,y0+22)+M-20;
  out+=`<text x="${W-M}" y="${H-M+4}" font-size="13" font-weight="700" text-anchor="end" fill="#5b6078">CRMP</text><text x="${W-M}" y="${H-M+19}" font-size="11" text-anchor="end" fill="#5b6078">Critical Raw Materials Platform</text>`;
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><style>${await font64()}text{font-family:Archivo,Arial,sans-serif}</style><rect width="100%" height="100%" fill="#fff"/>${out}</svg>`.replace(/var\((--[\w-]+)\)/g,(_,k)=>LIGHT[k]||'#000').replace(/&nbsp;/g,'\u00a0');
  const im=new Image();im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);await im.decode();const c=document.createElement('canvas');c.width=W*2;c.height=H*2;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,0,0,c.width,c.height);return new Promise(r=>c.toBlob(r,'image/jpeg',.92))}
const svgEl=(n,W,H,label)=>d3.select(n).append('svg').attr('xmlns','http://www.w3.org/2000/svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label',label||'Chart. The same data is in the table below.');
const hover=(sel,lines)=>sel.attr('tabindex',0).attr('role','img').attr('aria-label',d=>lines(d).filter(Boolean).join('. ')).on('pointermove',(e,d)=>showTip(lines(d),e.clientX,e.clientY)).on('focus',(e,d)=>{const b=e.target.getBoundingClientRect();showTip(lines(d),b.left+b.width/2,b.top+b.height/2)}).on('pointerleave blur',hideTip);
/* bars: rows of {label,value,color,note,go} */
function bars(n,W,R,{fmt=String,max,ref,refLabel,side}={}){
  const out=d=>fmt(d.value)+(side&&side(d)?', '+side(d):''),lw=Math.min(W*.4,d3.max(R,r=>tw(r.label))+14),vw=d3.max(R,r=>tw(out(r)))+14,h=29,top=ref!=null?22:4,H=top+R.length*h+4,s=svgEl(n,W,H),x=d3.scaleLinear([0,Math.max(max||0,d3.max(R,r=>r.value)||1,ref||0)],[lw,W-vw]);
  if(ref!=null){s.append('line').attr('x1',x(ref)).attr('x2',x(ref)).attr('y1',top-4).attr('y2',H).attr('stroke','var(--ink)').attr('stroke-dasharray','3 3');s.append('text').attr('x',x(ref)).attr('y',13).attr('text-anchor',x(ref)>W*.7?'end':'middle').attr('font-size',12.5).attr('fill','var(--mut)').text(refLabel)}
  const g=s.selectAll('g').data(R).join('g').attr('transform',(d,i)=>`translate(0,${top+i*h})`);
  g.append('text').attr('x',lw-9).attr('y',h/2+4.5).attr('text-anchor','end').attr('font-size',13).attr('fill','var(--ink)').text(d=>clip(d.label,lw-12));
  const b=g.append('path').attr('fill',d=>d.color||'var(--c-brand)').attr('d',d=>{const w=Math.max(1.5,x(d.value)-lw),r=Math.min(4,w);return`M${lw},6h${w-r}q${r},0 ${r},${r}v${h-12-2*r}q0,${r} ${-r},${r}h${-(w-r)}z`});
  g.append('text').attr('x',d=>x(d.value)+7).attr('y',h/2+4.5).attr('font-size',13).attr('fill','var(--ink)').text(out);
  hover(b,d=>[d.label,fmt(d.value),d.note])}
/* lines: S = [{name,color,pts:[[x,y]],note}] */
function lines(n,W,S,{fmt=String,max,H=300}={}){
  const all=S.flatMap(s=>s.pts),lab=S.length>1,rw=lab?Math.min(W*.3,d3.max(S,s=>tw(s.name))+16):14,y=d3.scaleLinear([0,max||d3.max(all,p=>p[1])||1],[H-26,12]).nice(5),ml=d3.max(y.ticks(5),t=>tw(fmt(t),12.5))+10,x=d3.scaleLinear(d3.extent(all,p=>p[0]),[ml,W-rw]),s=svgEl(n,W,H);
  s.append('g').selectAll('line').data(y.ticks(5)).join('line').attr('x1',ml).attr('x2',W-rw).attr('y1',y).attr('y2',y).attr('stroke','var(--grid)');
  s.append('g').selectAll('text').data(y.ticks(5)).join('text').attr('x',ml-7).attr('y',d=>y(d)+4).attr('text-anchor','end').attr('font-size',12.5).attr('fill','var(--mut)').text(fmt);
  const yrs=[...new Set(all.map(p=>p[0]))].sort((a,b)=>a-b),step=Math.ceil(yrs.length/((W-ml-rw)/52)),last=yrs.at(-1);
  s.append('g').selectAll('text').data(yrs.filter(v=>(last-v)%step===0)).join('text').attr('x',x).attr('y',H-6).attr('text-anchor','middle').attr('font-size',12.5).attr('fill','var(--mut)').text(String);
  const ln=d3.line(p=>x(p[0]),p=>y(p[1])).defined(p=>p[1]!=null);
  s.append('g').selectAll('path').data(S).join('path').attr('d',d=>ln(d.pts)).attr('fill','none').attr('stroke',d=>d.color).attr('stroke-width',2.4).attr('stroke-dasharray',d=>d.dash||null).attr('stroke-linejoin','round');
  if(lab){const L=S.map(d=>({d,y:y(d.pts.at(-1)[1])})).sort((a,b)=>a.y-b.y);for(let i=1;i<L.length;i++)L[i].y=Math.max(L[i].y,L[i-1].y+16);const over=L.at(-1).y-(H-20);if(over>0)for(let i=L.length-1;i>=0;i--)L[i].y=Math.min(L[i].y,H-20-(L.length-1-i)*16);
    const g=s.append('g').selectAll('g').data(L).join('g');g.append('line').attr('x1',W-rw+1).attr('x2',W-rw+9).attr('y1',d=>y(d.d.pts.at(-1)[1])).attr('y2',d=>d.y).attr('stroke',d=>d.d.color).attr('stroke-width',1.5);g.append('text').attr('x',W-rw+12).attr('y',d=>d.y+4).attr('font-size',13).attr('fill','var(--ink)').text(d=>clip(d.d.name,rw-14))}
  s.append('g').selectAll('circle').data(S.map(d=>({c:d.color,p:d.pts.at(-1)}))).join('circle').attr('cx',d=>x(d.p[0])).attr('cy',d=>y(d.p[1])).attr('r',4).attr('fill',d=>d.c).attr('stroke','var(--bg)').attr('stroke-width',2);
  const cur=s.append('line').attr('y1',12).attr('y2',H-26).attr('stroke','var(--axis)').attr('opacity',0),bw=(x(yrs[1]??yrs[0]+1)-x(yrs[0]));
  const val=v=>S.map(q=>[q,q.pts.find(p=>p[0]===v)]).filter(q=>q[1]&&q[1][1]!=null).sort((a,b)=>b[1][1]-a[1][1]).map(([q,p])=>(lab?q.name+': ':'')+fmt(p[1])+(p[2]?', '+p[2]:''));
  const hit=s.append('g').selectAll('rect').data(yrs).join('rect').attr('x',d=>x(d)-bw/2).attr('width',bw).attr('y',0).attr('height',H-20).attr('fill','transparent');hover(hit,d=>[String(d),...val(d)]);
  hit.on('pointerenter.c focus.c',(e,d)=>cur.attr('x1',x(d)).attr('x2',x(d)).attr('opacity',1)).on('pointerleave.c blur.c',()=>cur.attr('opacity',0))}
/* world map: V = Map iso3 -> {v, lines}. Colour by value, one hue, five steps */
let WORLD;const NUM={};
const world=async()=>WORLD??=await Promise.all([fetch('assets/countries-110m.json').then(r=>r.json()),load('iso_numeric.csv')]).then(([t,k])=>{for(const r of k)NUM[r.num]=r.iso3;return topojson.feature(t,t.objects.countries).features.filter(f=>f.id!=='010').map(f=>({...f,iso:NUM[f.id]||''}))});
const RAMP=['var(--s1)','var(--s2)','var(--s3)','var(--s4)','var(--s5)'];
function scaleOf(vals){const v=vals.filter(x=>x>0).sort((a,b)=>a-b);if(!v.length)return null;const hi=v.at(-1),r=x=>{const p=10**Math.floor(Math.log10(x));const m=x/p;return(m>=5?5:m>=2?2:1)*p};let b=[r(hi/100),r(hi/25),r(hi/8),r(hi/2.5)];b=[...new Set(b)];return{b,c:x=>RAMP[d3.bisectRight(b,x)+(4-b.length)]}}
function map(n,W,feats,V,{fmt,points=[]}){
  const H=Math.round(W*.5),s=svgEl(n,W,H+34),pr=d3.geoNaturalEarth1().fitExtent([[2,2],[W-2,H-2]],{type:'FeatureCollection',features:feats}),path=d3.geoPath(pr),sc=scaleOf([...V.values()].map(d=>d.v));
  const P=s.append('g').selectAll('path').data(feats).join('path').attr('d',path).attr('fill',f=>{const d=V.get(f.iso);return d&&d.v>0&&sc?sc.c(d.v):'var(--land)'}).attr('stroke','var(--bg)').attr('stroke-width',.7);
  hover(P.filter(f=>V.has(f.iso)),f=>V.get(f.iso).lines);
  const seen=new Set(feats.map(f=>f.iso)),small=points.filter(p=>V.has(p.iso)&&!seen.has(p.iso));   // territories too small for this map
  const c=s.append('g').selectAll('circle').data(small).join('circle').attr('cx',p=>pr([p.lon,p.lat])[0]).attr('cy',p=>pr([p.lon,p.lat])[1]).attr('r',5).attr('fill',p=>sc&&V.get(p.iso).v>0?sc.c(V.get(p.iso).v):'var(--land)').attr('stroke','var(--bg)').attr('stroke-width',1.5);hover(c,p=>V.get(p.iso).lines);
  if(sc){let x=2;const L=[`up to ${fmt(sc.b[0])}`,...sc.b.map((b,i)=>sc.b[i+1]!=null?`${fmt(b)} to ${fmt(sc.b[i+1])}`:`over ${fmt(b)}`)];const wide=d3.sum(L,l=>tw(l,12.5)+34)<W;const lab=wide?L:['less',...L.slice(1,-1).map(()=>''),'more'];lab.forEach((l,i)=>{s.append('rect').attr('x',x).attr('y',H+14).attr('width',14).attr('height',14).attr('rx',3).attr('fill',RAMP[i+(4-sc.b.length)]);if(l)s.append('text').attr('x',x+19).attr('y',H+25.5).attr('font-size',12.5).attr('fill','var(--mut)').text(l);x+=(l?tw(l,12.5)+34:18)})}}
/* two columns of countries joined by bands: the largest links of a trade network */
function links(n,W,L,{fmt}){
  const top=30,gap=7,tot=k=>d3.rollups(L,v=>d3.sum(v,x=>x.v),x=>x[k]).sort((a,b)=>(a[0]==='other')-(b[0]==='other')||b[1]-a[1]),A=tot('o'),B=tot('d'),sum=d3.sum(L,x=>x.v),H=Math.max(380,Math.max(A.length,B.length)*27+top),k=(H-top-gap*(Math.max(A.length,B.length)-1))/sum,s=svgEl(n,W,H+6),lw=Math.min(W*.27,150),pos=T=>{let y=top;return new Map(T.map(([c,v])=>{const o={y,h:v*k,u:y,v};y+=v*k+gap;return[c,o]}))},pa=pos(A),pb=pos(B),nm=c=>c==='other'?'All others':cname(c);
  s.append('text').attr('x',lw).attr('y',14).attr('text-anchor','end').attr('font-size',13).attr('font-weight',650).attr('fill','var(--ink)').text('Sellers');s.append('text').attr('x',W-lw).attr('y',14).attr('font-size',13).attr('font-weight',650).attr('fill','var(--ink)').text('Buyers');
  const x0=lw+12,x1=W-lw-12,m=(x0+x1)/2,ord=[...L].sort((a,b)=>pa.get(a.o).y-pa.get(b.o).y||pb.get(a.d).y-pb.get(b.d).y);for(const l of ord){const a=pa.get(l.o);l.y0=a.u+l.v*k/2;a.u+=l.v*k}for(const l of[...ord].sort((a,b)=>pb.get(a.d).y-pb.get(b.d).y||a.y0-b.y0)){const b=pb.get(l.d);l.y1=b.u+l.v*k/2;b.u+=l.v*k}
  const p=s.append('g').attr('fill','none').selectAll('path').data(ord).join('path').attr('d',l=>`M${x0},${l.y0}C${m},${l.y0} ${m},${l.y1} ${x1},${l.y1}`).attr('stroke',l=>colour(l.o)).attr('stroke-opacity',.42).attr('stroke-width',l=>Math.max(1,l.v*k));hover(p,l=>[`${nm(l.o)} to ${nm(l.d)}`,fmt(l.v),pct(l.v/sum)+' of the total']);
  for(const[P,x,an,tx]of[[pa,x0-8,'end',lw-4],[pb,x1,'start',W-lw+4]])for(const[c,o]of P){s.append('rect').attr('x',x).attr('y',o.y).attr('width',8).attr('height',Math.max(1.5,o.h)).attr('fill',colour(c));s.append('text').attr('x',tx).attr('y',o.y+o.h/2+4.5).attr('text-anchor',an).attr('font-size',13).attr('fill','var(--ink)').text(clip(nm(c),lw-6))}}
