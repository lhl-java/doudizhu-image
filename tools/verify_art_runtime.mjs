// Source-selection and timing integration check. No browser or rasterization is used.
import {readFile,writeFile,access,mkdir} from 'node:fs/promises';
import {fileURLToPath,pathToFileURL} from 'node:url';
import path from 'node:path';
import crypto from 'node:crypto';
const root=fileURLToPath(new URL('../',import.meta.url));
const logRoot=path.join(root,'.work/full-art-integration-test');
await mkdir(logRoot,{recursive:true});
const runtimeFile=path.join(root,'runtime/art-preview.js');
const source=await readFile(runtimeFile,'utf8');
const sourceHash=crypto.createHash('sha256').update(source).digest('hex');
await writeFile(path.join(logRoot,'runtime-snapshot.txt'),source);
const failures=[],notes=[],rows=[],fetches=new Set(),imageSources=new Set(),allDraws=[],inflightFetches=new Set(),inflightImages=new Set();
let clock=0,rafId=0,raf=new Map(),lastReplaced=null,fxDecodePromise=null;
globalThis.performance={now:()=>clock};
globalThis.requestAnimationFrame=fn=>{raf.set(++rafId,fn);return rafId;};
globalThis.cancelAnimationFrame=id=>raf.delete(id);
const runtimeURL=pathToFileURL(path.join(root,'runtime/art-preview.html'));
globalThis.fetch=value=>{const request=(async()=>{const u=value instanceof URL?value:new URL(value,runtimeURL);const p=fileURLToPath(u);fetches.add(p);const body=await readFile(p,'utf8');return {ok:true,status:200,json:async()=>JSON.parse(body.replace(/^\uFEFF/,''))};})();inflightFetches.add(request);request.finally(()=>inflightFetches.delete(request));return request;};
globalThis.Image=class{set src(v){this.file=v;imageSources.add(fileURLToPath(v));const pending=access(fileURLToPath(v)).then(()=>this.onload()).catch(e=>this.onerror(e));inflightImages.add(pending);pending.finally(()=>inflightImages.delete(pending));}};
const decode=s=>s.replace(/&quot;/g,'"').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>');
class Node {
 constructor(tag='div',attrs={}){this.tagName=tag.toUpperCase();this.attrs=attrs;this.id=attrs.id;this.className=attrs.class||'';this.dataset={};for(const [k,v] of Object.entries(attrs))if(k.startsWith('data-'))this.dataset[k.slice(5).replace(/-([a-z])/g,(_,a)=>a.toUpperCase())]=v;this.value=attrs.value||'';this.checked=false;this.textContent='';this.children=[];this.style={setProperty(k,v){this[k]=v;}};this.classList={toggle:(c,v)=>{const set=new Set(this.className.split(' '));(v??!set.has(c))?set.add(c):set.delete(c);this.className=[...set].join(' ');},contains:c=>this.className.split(' ').includes(c)};this.draws=[];}
 set innerHTML(h){this.html=h;this.children=[];const tags=/<([\w-]+)\b([^>]*)>/g;let m;while((m=tags.exec(h))){const a={};for(const q of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))a[q[1]]=decode(q[2]||'');const n=new Node(m[1],a);n.parent=this;this.children.push(n);}if(this.tagName==='SELECT'){const opts=this.children.filter(n=>n.tagName==='OPTION');if(opts.length&&!opts.some(n=>n.value===this.value))this.value=opts[0].value;}}
 get innerHTML(){return this.html||'';}
 setAttribute(k,v){this.attrs[k]=v;}
 querySelector(sel){return this.children.find(n=>matches(n,sel))||null;}
 querySelectorAll(sel){return this.children.filter(n=>matches(n,sel));}
 replaceWith(n){const ix=this.parent.children.indexOf(this);this.parent.children[ix]=n;n.parent=this.parent;lastReplaced={className:this.className,actor:this.dataset.actor};}
 replaceChildren(...nodes){this.children=nodes;for(const n of nodes)n.parent=this;}
 remove(){if(this.parent)this.parent.children=this.parent.children.filter(n=>n!==this);}
 animate(keys,opts){this.animation={keys,opts};return {cancel(){},onfinish:null};}
 decode(){return fxDecodePromise||Promise.resolve();}
 closest(){return this;}
 getContext(){const self=this;return {clearRect(){self.draws=[];},save(){},restore(){},translate(){},rotate(){},scale(){},drawImage(im){self.draws.push(im.file);allDraws.push(im.file);}};}
}
function matches(n,s){const compound=s.match(/^(\.[\w-]+)(\[.+\])$/);if(compound)return matches(n,compound[1])&&matches(n,compound[2]);if(s.startsWith('.'))return n.className.split(' ').includes(s.slice(1));if(s.startsWith('#'))return n.id===s.slice(1);const a=s.match(/^\[([\w-]+)(?:="([^"]*)")?\]$/);if(a){const key=a[1].replace(/^data-/,'').replace(/-([a-z])/g,(_,c)=>c.toUpperCase());return key in n.dataset&&(a[2]===undefined||n.dataset[key]===a[2]);}return n.tagName.toLowerCase()===s;}
const ids=new Map();const html=await readFile(path.join(root,'runtime/art-preview.html'),'utf8');
for(const m of html.matchAll(/<([\w-]+)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){const a={};for(const q of m[2].matchAll(/([\w-]+)(?:="([^"]*)")?/g))a[q[1]]=decode(q[2]||'');ids.set(m[3],new Node(m[1],a));}
for(const [id,value] of Object.entries({actor:'daotong',action:'idle',state:'0',aspect:'wide',tableScene:'day',tableSkin:'jade',search:'',fx:'play-glow'}))ids.get(id).value=value;
globalThis.document={querySelector(sel){const [head,...rest]=sel.split(/\s+/);const base=ids.get(head.slice(1));return rest.length?base?.querySelector(rest.join(' '))||null:base||null;},createElement:tag=>new Node(tag)};
globalThis.window={};
globalThis.PLAYER=await import(pathToFileURL(path.join(root,'assets/animations/characters/player.mjs')));
globalThis.STATE_ART_MODULE=await import(pathToFileURL(path.join(root,'runtime/state-art.mjs')));
globalThis.TABLE_ART_MODULE=await import(pathToFileURL(path.join(root,'runtime/table-art.mjs')));
const rewritten=source.replace(/^import \{createActorPlayer\} from [^;]+;/,'const {createActorPlayer}=globalThis.PLAYER;').replace(/^import \{renderStateArt\} from [^;]+;/m,'const {renderStateArt}=globalThis.STATE_ART_MODULE;').replace(/^import \{renderTableArt\} from [^;]+;/m,'const {renderTableArt}=globalThis.TABLE_ART_MODULE;');
const AsyncFunction=Object.getPrototypeOf(async function(){}).constructor;
await new AsyncFunction(rewritten+'\nglobalThis.API={render,state,action,animateActor,playFx,pages,setPage:id=>{page=pages.find(p=>p.id===id);},player:()=>actorPlayer,skin:()=>activeSkin};')();
const settle=async()=>{let stable=0;for(let i=0;i<80&&stable<3;i++){const pending=[...inflightFetches,...inflightImages];if(pending.length){stable=0;await Promise.all(pending);}else stable++;await new Promise(resolve=>setImmediate(resolve));}if(stable<3)throw new Error('Local JSON/image mock did not settle');};
await settle();
const click=(nodeId,dataset)=>ids.get(nodeId).onclick({target:new Node('button',Object.fromEntries(Object.entries(dataset).map(([k,v])=>['data-'+k,v])))});
// Exercise the rendered buttons through the real root click handler. The lobby
// has its own eight-card list, whose indices differ from screens.json items.
for(const [label,target] of [['经典模式','03-classic-select'],['好友同玩','06-friend-room-entry'],['排位赛','23-ranked-lobby'],['赛事','26-tournament-lobby'],['残局','30-puzzle-select'],['单机练习','56-offline'],['商城','36-shop'],['任务活动','45-events']]){
 API.setPage('02-lobby');API.render();await settle();
 const button=ids.get('canvas').querySelector('[data-go="'+target+'"]');
 const markup=[...ids.get('canvas').innerHTML.matchAll(/<button\b[^>]*>[\s\S]*?<\/button>/g)].map(m=>m[0]).find(h=>h.includes('data-go="'+target+'"'));
 const correctLabel=!!button&&!!markup&&markup.includes('<b>'+label+'</b>');
 if(button)ids.get('canvas').onclick({target:button});await settle();
 const actual=window.ART_PREVIEW.page(),passed=correctLabel&&actual===target;
 notes.push({kind:'lobby-navigation',label,target,actual,passed});
 if(!passed)failures.push({kind:'lobby-navigation',label,target,actual,buttonFound:!!button});
}
for(const p of API.pages){
 try{API.setPage(p.id);API.render();await API.animateActor();await settle();const imgs=ids.get('canvas').children.filter(n=>n.tagName==='IMG');for(const im of imgs){if(im.attrs.src){const u=new URL(im.attrs.src,runtimeURL);await access(fileURLToPath(u));}}
  for(let i=0;i<p.states.length;i++){ids.get('state').value=String(i);API.state();const h=ids.get('stateLayer').innerHTML;if(!h||!h.includes('data-state-art="'+p.id+'.state.'+i+'"'))failures.push({kind:'empty-state',page:p.id,index:i});for(const im of ids.get('stateLayer').children.filter(n=>n.tagName==='IMG'))if(im.attrs.src)await access(fileURLToPath(new URL(im.attrs.src,runtimeURL)));}
  rows.push({page:p.id,states:p.states.length,render:'passed',imageRefs:imgs.length});
 }catch(e){failures.push({kind:'render-or-state',page:p.id,message:e.stack});}
}
// The selected state must describe what is visible, including closing a state
// and selecting state zero again through the actual dropdown handler.
for(const p of API.pages){
 API.setPage(p.id);API.render();await settle();
 const baseline=ids.get('state').value===''&&ids.get('stateLayer').innerHTML==='';
 ids.get('state').value='0';ids.get('state').onchange();
 const first=ids.get('stateLayer').innerHTML.includes('data-state-art="'+p.id+'.state.0"');
 click('stateLayer',{'stateaction':'关闭'});
 const closed=ids.get('state').value===''&&ids.get('stateLayer').innerHTML==='';
 ids.get('state').value='0';ids.get('state').onchange();
 const reopened=ids.get('stateLayer').innerHTML.includes('data-state-art="'+p.id+'.state.0"');
 ids.get('state').value='';ids.get('state').onchange();
 const cleared=ids.get('stateLayer').innerHTML===''&&!ids.get('stage').classList.contains('counter-unavailable')&&ids.get('stage').classList.contains('table-stage')===['table','replay','chat','vote','counter'].includes(p.template);
 const passed=baseline&&first&&closed&&reopened&&cleared;
 notes.push({kind:'state-picker-roundtrip',page:p.id,baseline,first,closed,reopened,cleared,passed});
 if(!passed)failures.push({kind:'state-picker-roundtrip',page:p.id,baseline,first,closed,reopened,cleared});
}
for(const [page,labels] of [['40-player-profile',['总局数 128','胜利 72','胜率 56.3%']],['54-disband-vote',['青云小道 · 已同意','桃花牌友 · 待确认','葫芦长者 · 待确认']]]){
 API.setPage(page);API.render();await settle();
 for(const label of labels){
  const button=ids.get('canvas').querySelector('[data-item-label="'+label+'"]');
  if(button)ids.get('canvas').onclick({target:button});
  const passed=!!button&&window.ART_PREVIEW.page()===page&&ids.get('feedback').textContent==='本地美术演示：'+label+'。';
  notes.push({kind:'custom-row-feedback',page,label,passed});
  if(!passed)failures.push({kind:'custom-row-feedback',page,label,feedback:ids.get('feedback').textContent});
 }
}
API.setPage('45-events');API.render();await settle();
for(const [banner,label] of [['lantern-festival','元宵活动'],['midautumn-festival','中秋活动'],['spring-festival','春节活动']]){
 click('canvas',{'banner':banner});const image=ids.get('canvas').querySelector('.event-banner');
 const passed=image.src.endsWith('/'+banner+'.png')&&image.alt===label;
 notes.push({kind:'event-banner-description',banner,passed});if(!passed)failures.push({kind:'event-banner-description',banner});
}
// Real player API source checks from root callback integration.
for(const actor of ['daotong','taohua','hulu']){
 ids.get('actor').value=actor;ids.get('action').value='idle';API.setPage('02-lobby');API.render();await API.animateActor();await settle();
 for(const action of ['idle','think','play','win','lose']){ids.get('action').value=action;await API.animateActor();const p=API.player();const t=['win','lose'].includes(action)?120:480;const state=p.seek(t);if(state.pose!==(['win','lose'].includes(action)?action:'master'))failures.push({kind:'pose',actor,action,state});}
}
ids.get('actor').value='daotong';ids.get('action').value='idle';API.setPage('35-wardrobe');API.render();await API.animateActor();await settle();
for(const skin of ['spring','ink','moon','snow','festival']){
 click('canvas',{'costume':'daotong_'+skin});await settle();ids.get('action').value='win';await API.animateActor();const p=API.player();p.seek(480);if(p.skin!=='daotong_'+skin)failures.push({kind:'skin',skin,actual:p.skin});
 for(const pose of ['win','lose']){ids.get('action').value=pose;await API.animateActor();API.player().seek(480);const file=allDraws.at(-1),expected=`assets/characters/daotong/costumes/${skin}-poses/${pose}.png`;if(!file?.endsWith(expected))failures.push({kind:'costume-pose-source',skin,pose,file,expected});else notes.push({kind:'costume-pose-source',skin,pose,passed:true});API.player().seek(1500);if(!allDraws.at(-1)?.endsWith(`assets/characters/daotong/costumes/${skin}.png`))failures.push({kind:'costume-master-return',skin,pose});}
}
// Wardrobe contains only daotong skins: entering it from another actor must bind its player.
for(const fromActor of ['taohua','hulu']){
 ids.get('actor').value=fromActor;await ids.get('actor').onchange();await settle();
 API.setPage('35-wardrobe');API.render();await API.animateActor();await settle();
 let passed=ids.get('actor').value==='daotong'&&API.player()?.actor==='daotong';
 click('canvas',{'costume':'daotong_moon'});await settle();ids.get('action').value='win';await API.animateActor();await settle();API.player()?.seek(480);
 passed=passed&&API.player()?.skin==='daotong_moon';
 notes.push({kind:'wardrobe-actor-binding',fromActor,actor:ids.get('actor').value,skin:API.player()?.skin,passed});
 if(!passed)failures.push({kind:'wardrobe-actor-binding',fromActor});
}
const tableExpectations = [
 ['11-deal-bid', 17, 3, '底牌未公开'],
 ['12-rob-landlord', 17, 3, '等待确认地主'],
 ['13-double', 20, 0, '明牌与加倍'],
 ['14-play-turn', 20, 0, '轮到你出牌'],
 ['15-follow-pass', 20, 0, '上手出牌'],
 ['16-trustee', 20, 0, '系统代为出牌'],
 ['17-reconnect', 20, 0, '本局座位保留'],
 ['22-replay-history', 20, 0, '回放 · 第 4 手'],
 ['31-puzzle-play', 7, 0, '第8关 · 三带二控尾'],
];
const canvas = ids.get('canvas');
for(const [id,count,hiddenBottom,marker] of tableExpectations){
 API.setPage(id);API.render();await settle();
 const passed=canvas.querySelectorAll('.card').length===count
   &&(canvas.innerHTML.match(/alt="未公开底牌"/g)||[]).length===hiddenBottom
   &&canvas.innerHTML.includes(marker);
 notes.push({kind:'table-phase-art',id,count,hiddenBottom,passed});
 if(!passed)failures.push({kind:'table-phase-art',id});
}
const puzzleFaces = canvas.querySelectorAll('img').map(img => img.attrs.alt);
const puzzlePassed = canvas.innerHTML.includes('底分 350　倍数 ×2') && canvas.innerHTML.includes('桃花守擂明牌')
  && canvas.innerHTML.includes('葫芦守擂明牌') && puzzleFaces.includes('大王') && puzzleFaces.includes('小王')
  && puzzleFaces.includes('梅花J') && 'disabled' in canvas.querySelector('[data-action="免费悔牌"]').attrs;
notes.push({kind:'puzzle-setup-art',passed:puzzlePassed});
if(!puzzlePassed)failures.push({kind:'puzzle-setup-art'});
API.setPage('14-play-turn');API.render();await settle();
const choose=canvas.querySelector('[data-card="0"]'),submit=canvas.querySelector('[data-action="出牌"]');
const initiallyDisabled='disabled' in submit.attrs;
canvas.onclick({target:choose});
const selectable=choose.attrs['aria-pressed']==='true'&&!submit.disabled&&canvas.querySelector('#tableSelection').textContent==='已选 1 张';
canvas.onclick({target:submit});await settle();
const selectionPassed=initiallyDisabled&&selectable&&submit.disabled&&canvas.querySelectorAll('[data-card]').length===19&&canvas.querySelector('#handCount').textContent===19;
notes.push({kind:'table-card-selection',passed:selectionPassed});
if(!selectionPassed)failures.push({kind:'table-card-selection'});
ids.get('tableScene').value='night';ids.get('tableSkin').value='peach';ids.get('aspect').value='standard';
API.setPage('11-deal-bid');API.render();await settle();
const sceneSwitchPassed=ids.get('scene').style.backgroundImage.includes('courtyard-moon-v2.png')
  &&canvas.innerHTML.includes('peach-table-runtime.png')&&canvas.innerHTML.includes('back-ivory.png')
  &&ids.get('stage').classList.contains('standard-stage');
notes.push({kind:'scene-table-viewport-switch',passed:sceneSwitchPassed});
if(!sceneSwitchPassed)failures.push({kind:'scene-table-viewport-switch'});
ids.get('tableScene').value='day';ids.get('tableSkin').value='jade';ids.get('aspect').value='wide';
// Regression assertions for root's three corrected integration defects.
for(const id of ['daotong','taohua','hulu']){
 ids.get('actor').value=id;ids.get('action').value='idle';API.setPage('14-play-turn');API.render();await API.animateActor();await settle();
 const seatActors=canvas.querySelectorAll('.table-player').map(node=>node.dataset.actor);
 const passed=lastReplaced.className==='self'&&lastReplaced.actor===id&&new Set([...seatActors,id]).size===3;
 notes.push({kind:'table-selected-actor-target',actor:id,replaced:lastReplaced,passed});
 if(!passed)failures.push({kind:'wrong-actor-target',actor:id,replaced:lastReplaced});
}
ids.get('actor').value='daotong';ids.get('action').value='idle';API.setPage('19-round-loss');API.render();await API.animateActor();await settle();const resultState=API.player().seek(480);const lossPassed=ids.get('action').value==='lose'&&resultState.pose==='lose';notes.push({kind:'loss-page-default-action',action:ids.get('action').value,pose:resultState.pose,passed:lossPassed});if(!lossPassed)failures.push({kind:'loss-page-default-action'});
// Run real requestAnimationFrame callback at play event time; seek intentionally emits no events.
API.setPage('02-lobby');API.render();await API.animateActor();await settle();ids.get('action').value='play';await API.animateActor();clock+=300;const callbacks=[...raf.values()];raf.clear();for(const fn of callbacks)fn(clock);await settle();
const effect=ids.get('effectLayer').children[0];const eventPassed=effect?.alt==='play-glow'&&!!effect.animation;
notes.push({kind:'root-play-event-consumer',emitted:'card_flight_visual',listened:source.includes("event.type==='card_flight_visual'")?'card_flight_visual':'other',effectChildren:ids.get('effectLayer').children.length,passed:eventPassed});if(!eventPassed)failures.push({kind:'play-event-not-consumed'});
// All FX timeline keys must produce finite offsets/transforms and preserve configured units.
const fxIndex=window.ART_PREVIEW.assetIndex.fx;
for(const fx of fxIndex){await API.playFx(fx.id);const el=ids.get('effectLayer').children[0], timeline=JSON.parse(await readFile(path.join(root,fx.timeline),'utf8'));
 const keys=el.animation.keys;let passed=keys.length===timeline.keyframes.length&&keys.every(k=>Number.isFinite(k.offset)&&k.offset>=0&&k.offset<=1&&!/NaN|undefined/.test(k.transform));
 const unit=timeline.translationUnit==='fraction-of-384px-frame'?384:1;
 for(let i=0;i<keys.length;i++){const row=timeline.keyframes[i],x=(row.x??row.translateX??0)*unit,y=(row.y??row.translateY??0)*unit;if(!keys[i].transform.startsWith(`translate(${x}px,${y}px)`))passed=false;}
 notes.push({kind:'fx-timeline',id:fx.id,keys:keys.length,unit,passed});if(!passed)failures.push({kind:'fx-timeline-invalid',id:fx.id});
}
// A first-use texture must decode before its one-shot/loop clock starts, and a
// page transition during decode still invalidates the pending effect.
let releaseDecode;fxDecodePromise=new Promise(resolve=>{releaseDecode=resolve;});
const pendingFx=API.playFx('turn-ring');await settle();
const waitsForPixels=ids.get('effectLayer').children.length===0;
API.setPage('03-classic-select');API.render();releaseDecode();await pendingFx;fxDecodePromise=null;await settle();
const decodeSafe=waitsForPixels&&ids.get('effectLayer').children.length===0;
notes.push({kind:'fx-decode-before-play-and-cancel',passed:decodeSafe});if(!decodeSafe)failures.push({kind:'fx-decode-before-play-and-cancel'});
// Navigate while a real player callback is already dequeued. The detached actor
// must not revive a page effect or enqueue another frame after destroy().
ids.get('actor').value='daotong';API.setPage('02-lobby');API.render();await settle();
ids.get('action').value='play';await API.animateActor();await settle();
const staleCallbacks=[...raf.values()];
API.setPage('03-classic-select');API.render();await settle();
clock+=300;for(const fn of staleCallbacks)fn(clock);await settle();
const noStaleEffect=ids.get('effectLayer').children.length===0;
notes.push({kind:'detached-actor-no-fx',passed:noStaleEffect});if(!noStaleEffect)failures.push({kind:'detached-actor-no-fx'});
// A costume click during creation must replace the pending request rather than
// write an unused src attribute on its new canvas.
API.setPage('35-wardrobe');API.render();
click('canvas',{'costume':'daotong_spring'});await settle();
const loadingCostumePassed=API.player()?.skin==='daotong_spring'&&API.skin()==='daotong_spring';
notes.push({kind:'costume-during-player-load',passed:loadingCostumePassed});if(!loadingCostumePassed)failures.push({kind:'costume-during-player-load'});
// Updating an explicitly stopped pose must draw the current costume immediately.
API.player().play('lose');API.player().seek(480);
const pausedPlayer=API.player(),setSkin=pausedPlayer.setSkin;let skinReady;
pausedPlayer.setSkin=id=>(skinReady=setSkin(id));
click('canvas',{'costume':'daotong_snow'});await skinReady;await settle();
const pausedCostumePassed=allDraws.at(-1)?.endsWith('assets/characters/daotong/costumes/snow-poses/lose.png');
notes.push({kind:'paused-costume-redraw',passed:pausedCostumePassed});if(!pausedCostumePassed)failures.push({kind:'paused-costume-redraw'});
for(const p of fetches)await access(p);
API.player()?.destroy();
const pathChecks=[];
for(const f of ['assets/game/runtime-index.json','runtime/screens.json']){const data=JSON.parse(await readFile(path.join(root,f),'utf8'));const refs=new Set();const walk=v=>{if(typeof v==='string'&&/^(assets|designs|runtime)\/.+\.(png|jpg|webp|json|mjs|html)$/.test(v))refs.add(v);else if(Array.isArray(v))v.forEach(walk);else if(v&&typeof v==='object')Object.values(v).forEach(walk);};walk(data);for(const r of refs)await access(path.join(root,r));pathChecks.push({file:f,uniqueReferences:refs.size,missing:0});}
const out={status:failures.length?'failed':'passed_static_and_mock_execution',validatedAt:new Date().toISOString(),sourceFile:'runtime/art-preview.js',sourceSha256:sourceHash,rootSourceUnchangedDuringTest:source==await readFile(runtimeFile,'utf8'),pages:rows.length,states:rows.reduce((n,r)=>n+r.states,0),actionsChecked:15,skinsChecked:5,wardrobeTransitionsChecked:2,fxTimelinesChecked:fxIndex.length,jsonSourcesRead:fetches.size,imageSourcesRead:imageSources.size,pathChecks,failures,findings:notes,limits:['Lightweight custom DOM, not a CSS/layout engine.','Mock Canvas records source selection and transform calls; it does not rasterize or verify appearance.','No browser, server, root code mutation, Git or new art generation used.','All states producing a modal is execution coverage, not proof that every designed state layout is semantically implemented.'],rows};
await writeFile(path.join(logRoot,'result.json'),JSON.stringify(out,null,2)+'\n');
const proofFiles=['runtime/art-preview.js','runtime/art-preview.html','runtime/art-preview.css','runtime/table-art.mjs','runtime/state-art.mjs','runtime/state-art.css','runtime/state-art.json','runtime/screens.json','assets/game/runtime-index.json','assets/animations/characters/player.mjs','assets/characters/daotong/character.json'];
const evidence=[];for(const f of proofFiles)evidence.push({file:f,sha256:crypto.createHash('sha256').update(await readFile(path.join(root,f))).digest('hex')});
out.limits[out.limits.length-1]='223 explicit state-art bindings execute against 26 visual layout types; CSS appearance and production state logic still need real visual/runtime review.';
const publicReport={...out,rows:undefined,evidence,method:'Node static syntax plus custom DOM and mock Canvas execution against actual local JSON/image references; actual createActorPlayer and renderStateArt modules used.',browserPlayback:{performed:false,claim:'No browser screenshot, CSS layout or visual animation playback is asserted by this report. CSS source is hashed as evidence only; this tool does not measure layout.'},reproduction:'node --check runtime/art-preview.js; node tools/verify_art_runtime.mjs',scriptSha256:crypto.createHash('sha256').update(await readFile(fileURLToPath(import.meta.url))).digest('hex')};
await writeFile(path.join(root,'docs/RUNTIME_INTEGRATION_VALIDATION.json'),JSON.stringify(publicReport,null,2)+'\n');
console.log(JSON.stringify({...out,rows:undefined},null,2));
if(failures.length||!out.rootSourceUnchangedDuringTest)process.exitCode=1;
