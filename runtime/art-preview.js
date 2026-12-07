import {createActorPlayer} from '../assets/animations/characters/player.mjs';
import {renderStateArt} from './state-art.mjs';
import {renderTableArt} from './table-art.mjs';
const $=s=>document.querySelector(s), E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url=p=>'../'+p.split('/').map(encodeURIComponent).join('/'), json=async p=>{const r=await fetch(url(p));if(!r.ok)throw new Error(p+' '+r.status);return r.json();};
const [S,I,STATE_ART,puzzleTower]=await Promise.all([json('runtime/screens.json'),json('assets/game/runtime-index.json'),json('runtime/state-art.json'),json('assets/game/puzzle-tower.json')]);
const initialView=new URLSearchParams(globalThis.location?.search||'');
const pages=S.screens;let page=pages.find(p=>p.id===initialView.get('screen'))||pages.find(p=>p.id==='02-lobby'),selected=new Set(),timers=[],anim=null,actorPlayer=null,animationTicket=0,activeSkin='daotong_base',fxTicket=0,fxAnimation=null;
const actor=id=>I.actors[id||$('#actor').value], icon=id=>I.icons[id], art=(f,attrs='')=>f?'<img src="'+url(f)+'" '+attrs+'>':'';
function b(t,secondary=false,extra=''){return '<button class="artbutton '+(secondary?'secondary':'')+'" '+extra+'>'+E(t)+'</button>';}
function skin(f){return 'url("'+url(f)+'")';}const stage=$('#stage');stage.style.setProperty('--panel',skin(I.controls.panel));stage.style.setProperty('--primary',skin(I.controls['primary-normal']));stage.style.setProperty('--secondary',skin(I.controls['secondary-normal']));stage.style.setProperty('--disabled',skin(I.controls['primary-disabled']));stage.style.setProperty('--title',skin(I.controls['title-primary']));
stage.style.setProperty('--row',skin(I.skins['list-row-normal']));
stage.style.setProperty('--item',skin(I.skins['item-normal']));
stage.style.setProperty('--selected-item',skin(I.skins['item-selected']));
stage.style.setProperty('--card-selection',skin('assets/ui/cards-source/selection.png'));
const metricPanel=I.metrics.find(x=>x.id==='panel'),metricRow=I.metrics.find(x=>x.id==='list-row-normal');
if(metricPanel?.nineSliceInsets)stage.style.setProperty('--panel-insets',Object.values(metricPanel.nineSliceInsets).slice(0,4).join(' '));
if(metricRow?.nineSliceInsets){const m=metricRow.nineSliceInsets;stage.style.setProperty('--row-insets',[m.top,m.right,m.bottom,m.left].join(' '));}

function listPages(){const q=$('#search').value;$('#pages').innerHTML=pages.filter(p=>!q||p.title.includes(q)||p.id.includes(q)).map(p=>'<button data-page="'+p.id+'" class="'+(p.id===page.id?'selected':'')+'">'+E(p.id+' '+p.title)+'</button>').join('');}
function itemGrid(items=page.items){return '<div class="grid">'+items.map((v,i)=>'<button class="item '+(i===0?'selected':'')+'" '+(v.target?'data-go="'+E(v.target)+'"':'data-item="'+i+'"')+'>'+art(icon(v.icon),'alt=""')+'<b>'+E(v.label)+'</b></button>').join('')+'</div>';}
function rows(items=page.items){return '<div class="rows">'+items.map((v,i)=>'<div class="row">'+art(icon(v.icon),'alt=""')+'<b>'+E(v.label)+'</b>'+b(/任务|成长/.test(page.title)?'领取':'查看',i>0,'data-item-label="'+E(v.label)+'"')+'</div>').join('')+'</div>';}
function bodyPanel(content,style=''){return '<div class="panel" style="left:6%;right:6%;top:19%;bottom:16%;'+style+'">'+content+'</div>';}
function splitPanel(image,content,columns='35% minmax(0,1fr)'){
 return '<div class="panel-split" style="grid-template-columns:'+columns+'">'+image+'<div class="panel-detail">'+content+'</div></div>';
}
const actorImg=(id,pose='master',cl='actor-image')=>art(actor(id)?.[pose]||actor(id)?.master,'class="'+cl+'" data-actor="'+id+'" alt="'+E(actor(id)?.name||id)+'"');
function table(){
  return renderTableArt(page, {I, actorId:$('#actor').value, tableSkin:$('#tableSkin').value, art, actorImg, button:b, escape:E, puzzleTower});
}
function updateHand(){
  const cards = [...$('#canvas').querySelectorAll('[data-card]')];
  cards.forEach((card,i) => card.style.setProperty('--position', cards.length > 1 ? i / (cards.length - 1) : .5));
  $('#canvas #handCount').textContent = cards.length;
  $('#canvas #tableSelection').textContent = '已选 ' + selected.size + ' 张';
  $('#canvas [data-action="出牌"]').disabled = selected.size === 0;
}
function characters(){return '<div class="character-cards">'+Object.entries(I.actors).map(([id,a])=>'<button class="character-card" data-character="'+id+'">'+art(a.master,'alt="'+E(a.name)+'"')+'<b>'+E(a.name)+'</b><span>'+(id===$('#actor').value?'使用中':'查看角色')+'</span></button>').join('')+'</div>';}
function render(){
clearFx();
stage.classList.toggle('counter-unavailable',false);
if(page.template==='wardrobe'){$('#actor').value='daotong';if(!activeSkin.startsWith('daotong_'))activeSkin='daotong_base';}
timers.forEach(clearTimeout);timers=[];selected.clear();$('#stateLayer').innerHTML='';$('#feedback').textContent='';listPages();
$('#state').innerHTML='<option value="">基础画面</option>'+page.states.map((s,i)=>'<option value="'+i+'">'+E(s.name)+'</option>').join('');$('#state').value='';$('#reference').href=url(page.referenceDesign);
const tablePage = ['table','replay','chat','vote','counter'].includes(page.template);
$('#tableScene').disabled = !tablePage;
$('#tableSkin').disabled = !tablePage;
$('#scene').style.backgroundImage = skin(I.scenes[tablePage ? $('#tableScene').value : page.art.scene] || I.scenes.lobby);
stage.classList.toggle('table-stage', tablePage);
stage.classList.toggle('puzzle-stage', page.id === '31-puzzle-play');
stage.classList.toggle('standard-stage', $('#aspect').value === 'standard');
let h='<div class="game-header">'+b('返回',true,'data-go="02-lobby"')+'<div class="title" style="--title-length:'+page.title.length+'">'+E(page.title)+'</div><span class="badge">铜钱 12,800　玉牌 120</span></div>';
const type=page.template;let hasBottom=true;if(['login','lobby'].includes(type))h+=art(I.brand.title,'style="position:absolute;left:4%;top:17%;height:13%;width:25%;object-fit:contain" alt="'+E(I.branding?.displayName||'斗地主')+'标识"');
if(['table','replay','chat','vote','counter'].includes(type)){h+=table();hasBottom=false;if(type==='counter')h+=bodyPanel('<div class="small-title">记牌器 · 含自己与对手未出牌</div><div class="rows">'+['A','2','K','Q','J','10','9','8','7','6','5','4','3'].map(r=>'<div class="row"><b>'+r+'</b><span>♠ 1　♥ 1　♣ 1　♦ 1</span></div>').join('')+'</div>','left:30%;right:15%;top:22%;bottom:32%');if(type==='chat')h+=bodyPanel('<div class="small-title">选择表情</div><div class="grid">'+Object.entries(actor().expressions).map(([k,f])=>'<button class="item" data-emotion="'+k+'">'+art(f,'alt="'+E(k)+'"')+'</button>').join('')+'</div>','left:34%;right:13%;top:21%;bottom:32%');if(type==='vote')h+=bodyPanel('<div class="small-title">是否同意解散房间？</div>'+rows([{label:'青云小道 · 已同意',icon:'check'},{label:'桃花牌友 · 待确认',icon:'friends'},{label:'葫芦长者 · 待确认',icon:'friends'}]),'left:31%;right:18%;top:23%;bottom:36%');
}else if(type==='login'){h+=actorImg('daotong')+bodyPanel('<div class="small-title">欢迎道友</div><div class="row">'+art(icon('profile'))+'<b>本地美术预览</b></div><label class="row"><input type="checkbox" id="agreement">已阅读并同意游戏协议</label>'+b('进入游戏',false,'data-go="02-lobby"'),'left:47%;right:10%;top:24%;bottom:25%');
}else if(type==='lobby'){h+=actorImg($('#actor').value)+'<div class="content lobby-grid">'+itemGrid([{label:'经典模式',icon:'classic',target:'03-classic-select'},{label:'好友同玩',icon:'friend-room',target:'06-friend-room-entry'},{label:'排位赛',icon:'rank',target:'23-ranked-lobby'},{label:'赛事',icon:'tournament',target:'26-tournament-lobby'},{label:'残局',icon:'puzzle',target:'30-puzzle-select'},{label:'单机练习',icon:'practice',target:'56-offline'},{label:'商城',icon:'shop',target:'36-shop'},{label:'任务活动',icon:'events',target:'45-events'}])+'</div>';
}else if(type==='characters'){h+='<div class="content">'+characters()+'</div>';
}else if(type==='character-detail'){h+=actorImg($('#actor').value)+bodyPanel('<div class="small-title">'+E(actor().name)+'</div><p>清风入扇，笑看牌局。原创道家 Q 版角色。</p><div class="grid">'+Object.entries(actor().expressions).slice(0,4).map(([k,f])=>'<button class="item" data-emotion="'+k+'">'+art(f,'alt="'+E(k)+'"')+'</button>').join('')+'</div>','left:46%;right:7%;top:23%;bottom:21%');
}else if(type==='wardrobe'){h+=actorImg('daotong')+bodyPanel('<div class="grid">'+I.costumes.map(c=>'<button class="item '+(c.id===activeSkin?'selected':'')+'" data-costume="'+c.id+'" aria-pressed="'+(c.id===activeSkin)+'">'+art(c.file,'style="height:5em;width:100%" alt="'+E(c.name)+'"')+'<b>'+E(c.name)+'</b></button>').join('')+'</div>','left:40%;right:5%;top:21%;bottom:20%');
}else if(type==='result'){const lost=page.id==='19-round-loss';h+='<div class="content">'+actorImg($('#actor').value,lost?'lose':'win','result-image')+'<div class="result-body"><div class="big-result">'+(lost?'再接再厉':'恭喜获胜')+'</div><div class="star">★ ★ ★</div><div class="row"><b>'+E(actor().name)+'</b><span>'+(lost?'−400':'+800')+' 铜钱</span></div><div class="row">本局统计　底分100　倍数×4</div></div></div>';
}else if(type==='matching'){h+=bodyPanel('<div class="small-title">正在等待牌友…</div>'+characters()+'<div class="progress-track"><i></i></div>','left:25%;right:25%;top:22%;bottom:23%');
}else if(type==='room'){h+='<div class="content">'+characters()+'</div><span class="badge" style="position:absolute;top:17%;left:43%">房号 123456 · 3局</span>';
}else if(type==='keypad'){h+=bodyPanel('<input class="code-input" id="roomcode" maxlength="6" placeholder="输入六位房号"><div class="keys">'+['1','2','3','4','5','6','7','8','9','清空','0','删除'].map(t=>b(t,true,'data-key="'+t+'"')).join('')+'</div>','left:26%;right:26%;top:20%;bottom:19%');
}else if(type==='settings'){h+=bodyPanel('<div class="rows">'+['音乐','音效','震动','快捷语','画面质量'].map(t=>'<div class="row"><b>'+t+'</b><button class="toggle">开启</button></div>').join('')+'</div>');
}else if(type==='form'||type==='account'){h+=bodyPanel('<div class="form">'+page.items.map(v=>'<label class="field">'+E(v.label)+'<input value="'+E(v.label.split('：')[1]||'')+'"></label>').join('')+'</div>');
}else if(type==='events'){h+=bodyPanel(art(I.events['spring-festival'],'class="event-banner" alt="春节活动"')+'<div class="rows">'+['春节纳福','元宵灯会','中秋团圆'].map((t,i)=>'<button class="row" data-banner="'+['spring-festival','lantern-festival','midautumn-festival'][i]+'"><b>'+t+'</b><span>查看详情</span></button>').join('')+'</div>');
}else if(type==='mail'){h+=bodyPanel('<div style="display:grid;grid-template-columns:35% 1fr;gap:4%;height:100%"><div class="rows">'+['活动奖励','系统通知','好友邀请'].map(t=>'<button class="row" data-mail="'+t+'">'+art(icon('mail'))+'<b>'+t+'</b></button>').join('')+'</div><div><div class="small-title" id="mailtitle">活动奖励</div><p>亲爱的道友，感谢参与本次牌局，奖励已放入附件。</p>'+art(icon('gift'),'style="height:5em" alt="附件"')+'<p>铜钱 ×1000</p></div></div>');
}else if(type==='signin'){h+=bodyPanel('<div class="grid" style="grid-template-columns:repeat(7,1fr)">'+page.items.map((v,i)=>'<button class="item" data-action="签到">'+art(icon(i===6?'gift':'coin'))+'<b>'+E(v.label)+'</b><small>×'+(i+1)*100+'</small></button>').join('')+'</div>');
}else if(type==='profile'){h+=bodyPanel(splitPanel(art(actor().expressions.smile,'alt="个人头像"'),'<h2>云游小道</h2><p>ID 10026　称号：青云牌友</p>'+rows([{label:'总局数 128',icon:'classic'},{label:'胜利 72',icon:'trophy'},{label:'胜率 56.3%',icon:'rank'}]),'32% minmax(0,1fr)'));
}else if(type==='rank'||type==='progress'){h+=bodyPanel('<div class="small-title">青云段位 · 本赛季</div><div class="star">★ ★ ★</div><div class="progress-track"><i></i></div>'+rows(page.items.slice(0,3)),'left:22%;right:22%;top:22%;bottom:21%');
}else if(type==='kit'){h+=bodyPanel('<div class="grid" style="grid-template-columns:repeat(8,1fr)">'+Object.entries(I.icons).slice(0,16).map(([k,f])=>'<div class="item">'+art(f,'alt="'+k+'"')+'<small>'+k+'</small></div>').join('')+'</div>');
}else if(['list','leaderboard','tasks','rules','notices'].includes(type)){h+=bodyPanel(rows());
}else if(type==='detail'){h+=bodyPanel(splitPanel(art(icon('gift'),'alt="商品"'),'<h2>'+E(page.title)+'</h2>'+rows(page.items.slice(0,3))+'<p>铜钱 / 玉牌 · 数量与价格按产品配置</p>'));
}else{h+=bodyPanel(itemGrid());}
if(hasBottom)h+='<div class="actions">'+page.actions.map((t,i)=>b(t,i<page.actions.length-1,'data-action="'+E(t)+'"')).join('')+'</div>';
$('#canvas').innerHTML=h;$('#legend').textContent='页面 '+page.id+' · '+page.controls.length+' 个语义控件绑定 · 背景/角色/图标/皮肤为独立生成资源，文字和数据为原生层。此处展示美术接入与本地交互，不连接真实账号、支付或服务端。';
stage.classList.toggle('dark',$('#dark').checked);$('#action').value=type==='result'?(page.id==='19-round-loss'?'lose':'win'):'idle';animateActor();
}
function clearState(){
 $('#state').value='';$('#stateLayer').innerHTML='';stage.classList.toggle('counter-unavailable',false);stage.classList.toggle('table-stage',['table','replay','chat','vote','counter'].includes(page.template));
}
function state(){
 const value=$('#state').value;if(value===''){clearState();return;}
 const i=Number(value),s=STATE_ART.states.find(s=>s.screen===page.id&&s.index===i);if(!s)return;
 const binding=s.visualBinding||{},offline=binding.stageMode==='offline-table';
 stage.classList.toggle('counter-unavailable',!!binding.hideBaseCounter);
 stage.classList.toggle('table-stage',offline||['table','replay','chat','vote','counter'].includes(page.template));
 let board='';
 if(offline){
  const sample={...page,id:'56-offline-playing',actions:['提示','出牌','暂停']};
  board='<div class="offline-art-board"><div class="scene" style="background-image:'+E(skin(I.scenes.day))+'"></div><div class="canvas"><div class="game-header"><div class="title">单机练习</div><span class="badge">无需网络 · 入门 · 美术示例</span></div>'+renderTableArt(sample,{I,actorId:binding.actorId||$('#actor').value,tableSkin:$('#tableSkin').value,art,actorImg,button:b,escape:E})+'</div></div>';
 }
 $('#stateLayer').innerHTML=board+renderStateArt(s,{index:I,url,actorId:$('#actor').value,skinId:activeSkin});
 if(s.layout==='components'&&s.name==='焦点')$('#stateLayer input[data-state-focus]')?.focus({preventScroll:true});
}
// A new play or page render owns the effect layer, including pending JSON loads.
function clearFx(){fxTicket++;if(fxAnimation)fxAnimation.cancel();fxAnimation=null;$('#effectLayer').replaceChildren();}
async function playFx(id){clearFx();const ticket=fxTicket,f=I.fx.find(x=>x.id===id)||I.fx[0];if(!f)return;const [timeline,frames]=await Promise.all([json(f.timeline),json(f.frames)]);if(ticket!==fxTicket)return;const el=document.createElement('img');el.src=url(f.file);if(typeof el.decode==='function'){try{await el.decode();}catch(error){if(ticket===fxTicket)$('#feedback').textContent='特效资源加载失败，请重试。';return;}}if(ticket!==fxTicket)return;el.className='effect';el.alt=f.id;const displayScale=Math.min(1,(stage.clientWidth||1932)/1932),base=(frames.baseSpriteSize||300)*displayScale;el.style.width=base+'px';el.style.height=base+'px';el.style.left='calc(50% - '+base/2+'px)';el.style.top='calc(50% - '+base/2+'px)';el.style.mixBlendMode=f.blend==='screen'?'screen':'normal';$('#effectLayer').replaceChildren(el);const unit=(timeline.translationUnit==='fraction-of-384px-frame'?384:1)*displayScale;const keys=timeline.keyframes.map(k=>({offset:(k.timeMs??k.atMs??k.t??0)/(timeline.durationMs||f.durationMs),opacity:k.opacity??k.alpha??1,transform:'translate('+((k.x??k.translateX??0)*unit)+'px,'+((k.y??k.translateY??0)*unit)+'px) scale('+(k.scale??k.scaleX??1)+','+(k.scale??k.scaleY??1)+') rotate('+(k.rotationDeg??k.rotation??0)+'deg)'}));const a=fxAnimation=el.animate(keys,{duration:timeline.durationMs||f.durationMs,iterations:timeline.loop?Infinity:1,easing:'linear'});if(!timeline.loop)a.onfinish=()=>{el.remove();if(fxAnimation===a)fxAnimation=null;};}
function action(label){$('#feedback').textContent='本地美术演示：'+label+'。';if(label==='出牌'&&selected.size){[...selected].sort((a,b)=>b-a).forEach(i=>$('#canvas [data-card="'+i+'"]')?.remove());selected.clear();updateHand();$('#action').value='play';animateActor();}else if(/返回/.test(label)){page=pages.find(p=>p.id==='02-lobby');render();}else if(/快速|开始匹配/.test(label)){page=pages.find(p=>p.id==='05-matchmaking');render();}else if(/保存|领取|确认|兑换|使用|报名/.test(label)){$('#stateLayer').innerHTML='<div class="dialog-veil"><div class="state-panel"><h2>'+E(label)+'</h2><p>操作完成的视觉反馈</p><div class="state-actions">'+b('确定',false,'data-stateaction="确定"')+'</div></div></div>';}else if(/提示/.test(label)){$('#action').value='think';animateActor();}}
$('#canvas').onclick=ev=>{const t=ev.target.closest('button,[data-card]');if(!t)return;if(t.dataset.go){page=pages.find(p=>p.id===t.dataset.go);render();return;}if(t.dataset.card!==undefined){const i=Number(t.dataset.card);selected.has(i)?selected.delete(i):selected.add(i);t.classList.toggle('picked',selected.has(i));t.setAttribute('aria-pressed',String(selected.has(i)));updateHand();return;}if(t.dataset.character){$('#actor').value=t.dataset.character;render();return;}if(t.dataset.costume){const c=I.costumes.find(c=>c.id===t.dataset.costume),el=$('#canvas .actor-image');if(c&&el){activeSkin=c.id;$('#canvas').querySelectorAll('[data-costume]').forEach(b=>{const chosen=b.dataset.costume===c.id;b.classList.toggle('selected',chosen);b.setAttribute('aria-pressed',String(chosen));});if(actorPlayer)actorPlayer.setSkin(c.id).catch(error=>{$('#feedback').textContent='装扮资源加载失败，请重试。';console.error(error);});else animateActor();}return;}if(t.dataset.banner){const image=$('#canvas .event-banner');image.src=url(I.events[t.dataset.banner]);image.alt=({'spring-festival':'春节活动','lantern-festival':'元宵活动','midautumn-festival':'中秋活动'})[t.dataset.banner]||'活动横幅';return;}if(t.dataset.mail){$('#mailtitle').textContent=t.dataset.mail;return;}if(t.dataset.key){const f=$('#roomcode');f.value=t.dataset.key==='清空'?'':t.dataset.key==='删除'?f.value.slice(0,-1):(f.value+t.dataset.key).slice(0,6);return;}if(t.dataset.emotion){$('#feedback').textContent='表情：'+t.dataset.emotion;return;}if(t.classList.contains('toggle')){t.textContent=t.textContent==='开启'?'关闭':'开启';return;}if(t.dataset.itemLabel!==undefined||t.dataset.item!==undefined){const label=t.dataset.itemLabel??page.items[Number(t.dataset.item)]?.label;const target=pages.find(p=>label&&p.id!==page.id&&(p.title.includes(label)||label.includes(p.title)));if(target){page=target;render();}else action(label||'查看');return;}if(t.dataset.action)action(t.dataset.action);};
$('#stateLayer').onclick=ev=>{if(ev.target.closest('[data-stateaction]')){clearState();$('#feedback').textContent='本地状态演示已关闭；未执行真实牌局、联网或账户操作。';}};
$('#stateLayer').onchange=ev=>{if(ev.target.matches?.('[data-state-consent]'))$('#stateLayer').querySelectorAll('[data-login-button]').forEach(b=>b.disabled=!ev.target.checked);};
$('#stateLayer').oninput=ev=>{const id=ev.target.dataset?.volume;if(['music','sfx'].includes(id)){const output=$('#stateLayer [data-volume-for="'+id+'"]');if(output)output.textContent=ev.target.value+'%';}};
$('#pages').onclick=ev=>{const t=ev.target.closest('[data-page]');if(t){page=pages.find(p=>p.id===t.dataset.page);render();}};$('#search').oninput=listPages;$('#state').onchange=state;$('#actor').onchange=()=>{activeSkin=$('#actor').value==='daotong'?'daotong_base':$('#actor').value;render();};$('#tableSkin').onchange=render;$('#tableScene').onchange=render;$('#aspect').onchange=()=>stage.classList.toggle('standard-stage',$('#aspect').value==='standard');$('#action').onchange=animateActor;$('#dark').onchange=()=>stage.classList.toggle('dark',$('#dark').checked);$('#playfx').onclick=()=>playFx($('#fx').value);
$('#fx').innerHTML=I.fx.map(f=>'<option value="'+E(f.id)+'">'+E(f.id)+'</option>').join('');
async function animateActor(){
 const ticket=++animationTicket;
 if(actorPlayer){actorPlayer.destroy();actorPlayer=null;}
 if(anim)anim.cancel();
 const id=$('#actor').value,el=$('#canvas .self[data-actor="'+id+'"]')||$('#canvas [data-actor="'+id+'"]');
 if(!el)return;
 const canvas=document.createElement('canvas');canvas.className=el.className;canvas.dataset.actor=id;
 canvas.setAttribute('aria-label',actor(id).name+'角色动画');el.replaceWith(canvas);
 try{
  const player=await createActorPlayer(canvas,{actor:id,skin:activeSkin,onEvent:event=>{
   if(ticket!==animationTicket||canvas.isConnected===false)return;
   if(event.name==='play_card'||event.type==='play_card'||event.type==='card_flight_visual')playFx('play-glow');
  }});
  if(ticket!==animationTicket){player.destroy();return;}
  actorPlayer=player;
  if(id==='daotong'&&player.skin!==activeSkin)await player.setSkin(activeSkin);
  if(ticket!==animationTicket){player.destroy();return;}
  player.play($('#action').value);
 }catch(error){if(ticket===animationTicket)$('#feedback').textContent='角色资源加载失败，请刷新重试。';console.error(error);}
}
$('#summary').textContent=pages.length+' 页绑定 · '+I.assetCount+' 美术资源';
$('#assetCounts').textContent='独立文件、来源记录、图集坐标与动画索引均在 assets/game/manifest.json。';
$('#assetStrip').innerHTML=I.previewAssets.map(a=>'<figure>'+art(a.file,'loading="lazy" alt="'+E(a.id)+'"')+'<figcaption>'+E(a.kind+' · '+a.id)+'</figcaption></figure>').join('');
window.ART_PREVIEW={actorPlayer:()=>actorPlayer,page:()=>page.id,selectedCount:()=>selected.size,screenCount:pages.length,assetIndex:I};
for(const [id,values] of Object.entries({actor:['daotong','taohua','hulu'],aspect:['wide','standard'],tableScene:['day','night'],tableSkin:['jade','peach']}))if(values.includes(initialView.get(id)))$('#'+id).value=initialView.get(id);
if($('#actor').value==='daotong'&&I.costumes.some(c=>c.id===initialView.get('skin')))activeSkin=initialView.get('skin');
render();
const initialState=initialView.get('state');
if(initialState!==null&&/^\d+$/.test(initialState)&&Number(initialState)<page.states.length){$('#state').value=initialState;state();}
if(['idle','think','play','win','lose'].includes(initialView.get('action'))){$('#action').value=initialView.get('action');animateActor();}
if(I.fx.some(f=>f.id===initialView.get('fx'))){$('#fx').value=initialView.get('fx');playFx($('#fx').value);}

