// Existing-art UI actor player. Canvas transforms rigid stills; no video/rig claim.
const projectRoot = new URL('../../../', import.meta.url);
const images = new Map();
const IMAGE_CACHE_LIMIT = 8;
async function bitmap(file) {
  if(images.has(file)) {
    const cached=images.get(file);images.delete(file);images.set(file,cached);
    return cached;
  }
  let resolveImage,rejectImage;
  const pending=new Promise((resolve,reject)=>{resolveImage=resolve;rejectImage=reject;});
  images.set(file,pending);
  // Evict shared entries only: active players retain their own loaded image objects.
  // Count in-flight entries as well, so a burst of requests cannot grow this map.
  while(images.size>IMAGE_CACHE_LIMIT)images.delete(images.keys().next().value);
  const fail=error=>{if(images.get(file)===pending)images.delete(file);rejectImage(error);};
  try {
    const im=new Image();im.onload=()=>resolveImage(im);im.onerror=fail;
    im.src=new URL(file,projectRoot).href;
  }catch(error){fail(error);}
  return pending;
}
export function sampleKeys(keys,t) {
  let a=keys[0],b=keys.at(-1);
  for (const k of keys) {if(k.atMs<=t)a=k;else {b=k;break;}}
  let u=b.atMs===a.atMs?0:Math.max(0,Math.min(1,(t-a.atMs)/(b.atMs-a.atMs)));
  u=u*u*(3-2*u); const out={pose:a.pose};
  for(const k of ['x','y','scaleX','scaleY','rotationDeg','hudOpacity'])out[k]=a[k]+(b[k]-a[k])*u;
  return out;
}
export async function createActorPlayer(canvas,{actor='daotong',onEvent=()=>{},skin='daotong_base'}={}) {
  const manifest=await fetch(new URL('manifest.json',import.meta.url)).then(r=>r.json());
  const character=await fetch(new URL(`assets/characters/${actor}/character.json`,projectRoot)).then(r=>r.json());
  const clips=new Map(await Promise.all(manifest.clips.filter(c=>c.actor===actor).map(async e=>[e.action,await fetch(new URL(e.file,projectRoot)).then(r=>r.json())])));
  const sourceImages={}; for(const [pose,file] of Object.entries(character.poses))sourceImages[pose]=await bitmap(file);
  let thought=await bitmap(character.expressions.thinking),ring=await bitmap('assets/ui/controls/avatar-frame.png'),card=await bitmap('assets/ui/cards-source/back-jade.png');
  let selectedSkin=skin,skinImage=null,skinPoses={},skinTicket=0,clip=clips.get('idle'),started=performance.now(),previous=-1,cycle=0,playing=true,handle=null;
  let destroyed=false,ready=false,currentTime=0,playbackTicket=0,resizeObserver=null;
  const ctx=canvas.getContext('2d'),viewWidth=320,viewHeight=400,sourceScale=.34;
  // Preserve the original virtual geometry while sampling the original PNGs for HD.
  // Cap backing density before any keyframe would magnify a native source pixel.
  const maxPoseScale=Math.max(1,...[...clips.values()].flatMap(c=>c.keyframes.flatMap(k=>[Math.abs(k.scaleX),Math.abs(k.scaleY)])));
  const maxBackingScale=1/(sourceScale*maxPoseScale);
  function syncResolution() {
    const rect=canvas.getBoundingClientRect?.(),dpr=Number(globalThis.devicePixelRatio)||1;
    const requested=rect?.width>0&&rect?.height>0?Math.max(rect.width/viewWidth,rect.height/viewHeight)*dpr:1;
    const density=Math.min(maxBackingScale,Math.max(1,requested));
    const width=Math.floor(viewWidth*density),height=Math.floor(viewHeight*density);
    if(canvas.width!==width)canvas.width=width;
    if(canvas.height!==height)canvas.height=height;
    ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
  }
  async function setSkin(id) {
    if(destroyed)return false;
    const ticket=++skinTicket;
    const found=character.costumes?.find(c=>c.id===id);
    if(id!=='daotong_base'&&found) {
      const pairs=await Promise.all(Object.entries(found.poses||{master:found.file}).map(async([pose,file])=>[pose,await bitmap(file)]));
      if(destroyed||ticket!==skinTicket)return false;
      skinPoses=Object.fromEntries(pairs);skinImage=skinPoses.master;selectedSkin=id;
    }
    else {skinImage=null;skinPoses={};selectedSkin=actor==='daotong'?'daotong_base':actor;}
    // A seek or completed one-shot has no future frame to apply the new skin.
    if(ready)render(currentTime);
    return true;
  }
  await setSkin(skin);
  function cardAt(progress,alpha) {
    if(progress<0||progress>=1)return;
    const u=1-progress,x=u*u*640+2*u*progress*800+progress*progress*900;
    const y=u*u*560+2*u*progress*350+progress*progress*440;
    ctx.save();ctx.globalAlpha=alpha*(progress>.8?(1-progress)/.2:1);
    ctx.translate(160+(x-512)*.34,360+(y-920)*.34);
    ctx.rotate((-18+30*progress)*Math.PI/180);ctx.drawImage(card,-15,-19,30,38);ctx.restore();
  }
  function render(t) {
    if(destroyed)return;
    currentTime=t;syncResolution();
    const state=sampleKeys(clip.keyframes,t);ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.save();ctx.scale(canvas.width/viewWidth,canvas.height/viewHeight);
    ctx.save();ctx.translate(160+state.x*.34,360+state.y*.34);
    ctx.rotate(state.rotationDeg*Math.PI/180);ctx.scale(.34*state.scaleX,.34*state.scaleY);
    ctx.drawImage(skinImage?(skinPoses[state.pose]||skinImage):sourceImages[state.pose],-512,-920);ctx.restore();
    if(clip.action==='think'&&state.hudOpacity>0&&!skinImage) {
      ctx.save();ctx.globalAlpha=state.hudOpacity;
      ctx.drawImage(thought,234,22,72,72);ctx.drawImage(ring,226,20,88,75);ctx.restore();
    }
    if(clip.action==='play'&&t>=240&&t<660) {
      cardAt((t-312)/420,.08);cardAt((t-276)/420,.2);cardAt((t-240)/420,1);
    }
    ctx.restore();return state;
  }
  function emitBetween(from,to,activeClip,ticket) {
    for(const event of activeClip.events) {
      if(destroyed||!playing||ticket!==playbackTicket)return false;
      if(event.atMs>from&&event.atMs<=to)onEvent({...event,clipId:activeClip.id,cycle});
    }
    return !destroyed&&playing&&ticket===playbackTicket;
  }
  function schedule(){if(!destroyed&&playing&&handle===null)handle=requestAnimationFrame(tick);}
  function tick(now) {
    handle=null;
    if(destroyed||!playing)return;
    const ticket=playbackTicket,activeClip=clip;
    if(playing) {
      let elapsed=now-started;
      if(clip.loop) {
        const nextCycle=Math.floor(elapsed/clip.durationMs);
        if(nextCycle!==cycle) {if(!emitBetween(previous,clip.durationMs,activeClip,ticket))return;cycle=nextCycle;previous=-1;}
        elapsed%=clip.durationMs;
      } else elapsed=Math.min(clip.durationMs,elapsed);
      if(!emitBetween(previous,elapsed,activeClip,ticket))return;
      previous=elapsed;render(elapsed);
      if(!clip.loop&&elapsed===clip.durationMs)playing=false;
    }
    schedule();
  }
  ready=true;render(0);
  if(typeof globalThis.ResizeObserver==='function') {
    resizeObserver=new globalThis.ResizeObserver(()=>{if(!destroyed)render(currentTime);});
    resizeObserver.observe(canvas);
  }
  schedule();
  return {
    play(action) {if(destroyed)return false;if(!clips.has(action))throw new Error(`Unknown action ${action}`);clip=clips.get(action);started=performance.now();previous=-1;cycle=0;playing=true;playbackTicket++;render(0);schedule();return true;},
    seek(ms) {if(destroyed)return;playing=false;playbackTicket++;if(handle!==null)cancelAnimationFrame(handle);handle=null;return render(Math.max(0,Math.min(clip.durationMs,ms)));},
    setSkin,
    destroy(){if(destroyed)return;destroyed=true;playing=false;skinTicket++;playbackTicket++;if(handle!==null)cancelAnimationFrame(handle);handle=null;resizeObserver?.disconnect();for(const pose of Object.keys(sourceImages))delete sourceImages[pose];skinImage=null;skinPoses={};thought=ring=card=null;},
    get actor(){return actor;},get skin(){return selectedSkin;}
  };
}
