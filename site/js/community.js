/* Comments and likes. Four states, and the page always says which one it is in:
   1. inside Claude: people signed in to Claude, with access to this page, can write. Names come from their Claude profile.
   2. on a public host with giscus filled in (config.js): GitHub Discussions, with a GitHub account.
   3. on a host with the log in of this site (folder server/api, config.js): accounts of the site itself. See account.js.
   4. none of them: nothing is shown as working. */
'use strict';
const community={mode:'loading',me:null,docs:new Map(),names:{},owner:false,listeners:new Set(),write:null,db:null,user:null};
/* one question to the log in server. GET when there is nothing to send */
async function api(action,send,query={}){const r=await fetch(CONFIG.api+'?'+new URLSearchParams({a:action,...query}),send?{method:'POST',headers:{'Content-Type':'application/json','X-CRMP':'1'},body:JSON.stringify(send)}:{});let j;try{j=await r.json()}catch{throw Error('no answer')}if(!j.ok){if(r.status===401&&community.person){community.person=null;drawWho()}throw Object.assign(Error(j.error),{plain:j.error})}return j}
/* the link beside the menu, only where the log in is open */
function drawWho(){const w=$('#who');w.hidden=community.mode!=='api';w.innerHTML=community.person?`<a href="#account">${esc(community.person.name)}</a>`:'<a href="#account">Log in</a>'}
const emit=()=>community.listeners.forEach(f=>f());
community.start=(async()=>{
  if(!inClaude()&&CONFIG.api){const r=await api('session').catch(()=>null);if(r?.open){Object.assign(community,{mode:'api',site:r,person:r.user});drawWho();return emit()}community.mode='off';drawWho();return emit()}
  if(!inClaude()){community.mode=CONFIG.giscus.repo&&CONFIG.giscus.repoId?'giscus':'off';return emit()}
  setTimeout(()=>{if(community.mode==='loading'){community.mode='off';emit()}},12e3);          // a late answer still opens the comments
  const [db,user]=await Promise.all([window.claude.use('db'),window.claude.use('user')]);
  const me=user?await user.id():null;if(!db||!me){community.mode='off';return emit()}
  Object.assign(community,{db,user,me,mode:'claude',owner:await user.isOwner(),write:await user.can('data.write')});
  db.collection('people').onSnapshot(async s=>{community.docs=new Map(s.docs.map(d=>[d.id,d.data()]));community.ready=!s.metadata?.fromCache;try{community.names=await user.profiles([...community.docs.keys()])}catch{}emit()},()=>{community.mode='off';emit()});emit()})().catch(()=>{community.mode='off';emit()});
/* the server gives the comments page by page */
const loadTopic=async t=>{const r=await api('comments',null,t?{topic:t}:{});community.docs.set('api:'+t,r);emit()};
const allComments=()=>community.mode==='api'?(community.docs.get('api:')?.comments||[]):claudeComments();
const topicState=t=>{if(community.mode==='api'){const r=community.docs.get('api:'+t);return{L:r?.comments||[],n:r?.likes||0,mine:!!r?.liked,wait:!r}}return{L:claudeComments().filter(c=>c.topic===t),n:likes(t),mine:(community.docs.get(community.me)?.likes||[]).includes(t)}};
const act={
  post:async(topic,text)=>{if(community.mode==='api'){const r=await api('comment',{topic,text});await loadTopic(topic);if(community.docs.has('api:'))await loadTopic('');return r.waiting?'Thank you. Your first comment appears after the owner of the site approves it.':'Posted.'}await change(d=>d.comments.push({id:Date.now().toString(36)+Math.random().toString(36).slice(2,6),topic,text,at:Date.now()}));return'Posted.'},
  like:async(topic,on)=>{if(community.mode==='api'){await api('like',{topic,on});return loadTopic(topic)}return change(d=>{d.likes=on?[...d.likes.filter(x=>x!==topic),topic]:d.likes.filter(x=>x!==topic)})},
  del:async(topic,id)=>{if(community.mode==='api'){await api('uncomment',{id:+id});return loadTopic(topic)}return change(d=>{d.comments=d.comments.filter(c=>c.id!==id)})}};
const claudeComments=()=>[...community.docs].flatMap(([by,d])=>(d.comments||[]).map(c=>({...c,by}))).sort((a,b)=>b.at-a.at);
const likes=t=>[...community.docs.values()].filter(d=>(d.likes||[]).includes(t)).length;
let busy=Promise.resolve();
const change=f=>busy=busy.catch(()=>{}).then(async()=>{const ref=community.db.doc('people/'+community.me),s=await ref.get();if(s.metadata?.fromCache)throw Error('offline');const d=s.exists?JSON.parse(JSON.stringify(s.data())):{comments:[],likes:[]};d.comments||=[];d.likes||=[];f(d);await ref.set(d)});
const drafts={};
function commentHTML(c,topic){const site=community.mode==='api',mine=site?c.mine:c.by===community.me,name=site?c.name:community.names[c.by]?.name||'Someone';return`<div class="cmt"><b>${esc(name)}</b> <span class="mut small">${new Date(site?c.at.replace(' ','T')+'Z':c.at).toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})}${topic?` on <a href="#${esc(c.topic)}">${esc(topicName(c.topic))}</a>`:''}${c.waiting?'. Waiting for approval, only you see it':''}</span><p>${esc(c.text)}</p>${topic?'':mine?`<button class="link" type="button" data-del="${esc(c.id)}">Delete my comment</button>`:site&&community.person?`<button class="link" type="button" data-rep="${esc(c.id)}">Report</button>`:''}</div>`}
const topicName=t=>t.startsWith('material-')?DB.by.get(t.slice(9))?.name||t:t==='forum'?'the forum':t.charAt(0).toUpperCase()+t.slice(1).replace(/-/g,' ');
/* a block for one page. topic is the address of the page */
function discuss(host,topic,title='Discussion'){
  const el=document.createElement('section');el.className='band';el.innerHTML=`<h2>${esc(title)}</h2><div class="d"></div>`;host.append(el);const box=$('.d',el),id='c-'+topic;
  const draw=()=>{if(!el.isConnected&&el.parentNode===null)return community.listeners.delete(draw);
    const m=community.mode;if(m==='loading'){box.innerHTML='<p class="mut">Checking whether comments are open here.</p>';return}
    if(m==='off'){box.innerHTML='<div class="empty"><p>Comments are not open in this copy of the site. They need a log in, and it opens when the site runs on its own server. <a href="#forum">What works today, and what is missing</a></p></div>';return}
    if(m==='giscus'){if(box.dataset.g)return;box.dataset.g=1;box.innerHTML='<p class="small mut">Comments and likes use GitHub Discussions. You need a free GitHub account.</p>';const s=document.createElement('script'),g=CONFIG.giscus;Object.entries({src:'https://giscus.app/client.js',crossorigin:'anonymous','data-repo':g.repo,'data-repo-id':g.repoId,'data-category':g.category,'data-category-id':g.categoryId,'data-mapping':'specific','data-term':topic,'data-reactions-enabled':'1','data-theme':'preferred_color_scheme','data-lang':'en'}).forEach(([k,v])=>s.setAttribute(k,v));box.append(s);return}
    const active=document.activeElement?.id===id;if(!$('.list',box))box.innerHTML=`<div class="row"><button type="button" class="btn alt like"></button></div><form style="margin-top:16px;max-width:760px"><label class="f" for="${id}">Your comment<textarea id="${id}" maxlength="3000" placeholder="A correction, a source, a question"></textarea></label><p class="small mut" style="margin-top:8px">${m==='api'?'Everyone can read your name and comment.':'People with access to this page see your name and comment.'} Add a link when you correct a number.</p><button class="btn" type="submit">Post comment</button> <span class="msg" role="status"></span></form><div class="list" style="margin-top:20px;max-width:760px"></div>`;
    const ta=$('textarea',box),form=$('form',box),lk=$('.like',box),{L,n,mine,wait}=topicState(topic),site=m==='api',shut=site?!community.person:community.write===false;form.hidden=shut;$('.ro',box)?.remove();if(shut)lk.insertAdjacentHTML('afterend',site?'<p class="small ro"><a href="#account">Log in</a> or <a href="#account-new">create an account</a> to comment and like. Reading and saving data need no account.</p>':'<p class="mut small ro">You can read comments. To write, ask the owner of the page for the right to interact.</p>');lk.disabled=shut;if(site&&wait&&!box.dataset.l){box.dataset.l=1;loadTopic(topic).catch(()=>{$('.list',box).innerHTML='<p class="mut">The comments could not be loaded.</p>'})}
    if(!ta.dataset.on){ta.dataset.on=1;ta.value=drafts[topic]||'';ta.oninput=()=>drafts[topic]=ta.value;
      form.onsubmit=async e=>{e.preventDefault();const t=ta.value.trim(),msg=$('.msg',box),b=$('[type=submit]',box);if(!t){msg.textContent='Write something first.';return}b.disabled=true;msg.textContent='Posting';try{const said=await act.post(topic,t);ta.value='';drafts[topic]='';msg.textContent=said}catch(x){msg.textContent=(x.plain||'It could not be posted.')+' Your text is still here, so you can try again.'}b.disabled=false};
      lk.onclick=async()=>{lk.disabled=true;try{await act.like(topic,!topicState(topic).mine)}catch{$('.msg',box).textContent='The like could not be saved.'}lk.disabled=false};
      $('.list',box).onclick=e=>{const k=e.target.dataset?.del;if(k){e.target.disabled=true;act.del(topic,k).catch(()=>{e.target.disabled=false;e.target.textContent='Could not delete. Try again'})}const p=e.target.dataset?.rep;if(p){e.target.disabled=true;api('report',{id:+p}).then(()=>e.target.textContent='Reported. The owner will look at it').catch(x=>{e.target.disabled=false;e.target.textContent=x.plain||'Try again'})}}}
    lk.setAttribute('aria-pressed',mine);lk.textContent=(mine?'You like this page':'Like this page')+(n?` (${n})`:'');
    $('.list',box).innerHTML=wait&&site?'<p class="mut">Loading comments.</p>':L.length?L.map(c=>commentHTML(c)).join(''):'<p class="mut">No comments yet.</p>';if(active)ta.focus()};
  community.listeners.add(draw);draw();return el}
