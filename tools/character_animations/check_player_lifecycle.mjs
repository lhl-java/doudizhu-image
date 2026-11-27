// Deterministic Node lifecycle/source-selection check. No browser or rasterization.
import assert from 'node:assert/strict';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {fileURLToPath,pathToFileURL} from 'node:url';
import path from 'node:path';
import crypto from 'node:crypto';

const root=path.resolve(fileURLToPath(new URL('../../',import.meta.url)));
const playerFile=path.join(root,'assets/animations/characters/player.mjs');
const reportArg=process.argv.find(a=>a.startsWith('--report='))?.slice(9);
const reportFile=path.resolve(root,reportArg||'.work/character-player-lifecycle/result.json');
if(!reportFile.startsWith(root+path.sep))throw Error('Report must remain in this project.');
let clock=0,rafId=0,raf=new Map(),pendingImages=new Map(),heldImages=new Set();
const imageRequests=new Map(),failNextImages=new Set();
const observers=[],fetches=new Set(),imageFiles=new Set(),results=[];
globalThis.performance={now:()=>clock};
globalThis.devicePixelRatio=1;
globalThis.requestAnimationFrame=callback=>{raf.set(++rafId,callback);return rafId;};
globalThis.cancelAnimationFrame=id=>raf.delete(id);
globalThis.fetch=async input=>{
 const filename=fileURLToPath(input);fetches.add(filename);
 return {json:async()=>JSON.parse(await readFile(filename,'utf8'))};
};
globalThis.Image=class {
 set src(value){this.file=value;imageFiles.add(fileURLToPath(value));imageRequests.set(value,(imageRequests.get(value)||0)+1);this.width=this.naturalWidth=1024;this.height=this.naturalHeight=1024;
  if(failNextImages.delete(value)){queueMicrotask(()=>this.onerror(new Error('Deliberate mock image failure')));return;}
  if(heldImages.has(value))pendingImages.set(value,()=>this.onload());else queueMicrotask(()=>this.onload());
 }
};
globalThis.ResizeObserver=class {
 constructor(callback){this.callback=callback;this.disconnected=false;observers.push(this);}
 observe(target){this.target=target;}
 disconnect(){this.disconnected=true;}
};
function makeCanvas(width=320,height=400){
 const draws=[],drawnImages=[],transforms=[];let rect={width,height};
 const ctx={clearRect(){draws.length=0;drawnImages.length=0;},save(){},restore(){},translate(){},rotate(){},scale(x,y){transforms.push([x,y]);},drawImage(im){draws.push(im.file);drawnImages.push(im);},imageSmoothingEnabled:false,imageSmoothingQuality:'low'};
 return {width:0,height:0,draws,drawnImages,transforms,context:ctx,getContext:()=>ctx,getBoundingClientRect:()=>rect,setRect(w,h){rect={width:w,height:h};}};
}
const sourceFor=file=>pathToFileURL(path.join(root,file)).href;
const lastActorSource=canvas=>canvas.draws.find(f=>/\/assets\/characters\/.+\/(?:master|win|lose|costumes\/[^/]+(?:-poses\/[^/]+)?)\.png$/.test(f));
async function step(ms){clock+=ms;const callbacks=[...raf.values()];raf.clear();for(const callback of callbacks)callback(clock);await Promise.resolve();}
const {createActorPlayer}=await import(pathToFileURL(playerFile));
async function check(name,body){
 const active=[];const create=async(canvas,options={})=>{const p=await createActorPlayer(canvas,options);active.push(p);return p;};
 try{await body(create);results.push({name,status:'passed'});}
 catch(error){results.push({name,status:'failed',error:error.message});}
 finally{for(const p of active)p.destroy();heldImages.clear();pendingImages.clear();failNextImages.clear();raf.clear();globalThis.devicePixelRatio=1;}
}

await check('paused_pose_repaints_after_skin_change',async create=>{
 const canvas=makeCanvas(),p=await create(canvas);p.play('win');p.seek(480);
 await p.setSkin('daotong_spring');
 assert.match(lastActorSource(canvas),/costumes\/spring-poses\/win\.png$/);
 assert.equal(p.skin,'daotong_spring');
});
await check('completed_one_shot_repaints_without_restart',async create=>{
 const events=[],canvas=makeCanvas(),p=await create(canvas,{onEvent:e=>events.push(e)});
 p.play('lose');await step(1800);const before=events.length;
 await p.setSkin('daotong_ink');
 assert.match(lastActorSource(canvas),/costumes\/ink\.png$/);
 await step(200);assert.equal(events.length,before);
});
await check('latest_async_skin_wins',async create=>{
 const canvas=makeCanvas(),p=await create(canvas);p.seek(400);
 const delayed=sourceFor('assets/characters/daotong/costumes/moon.png');heldImages.add(delayed);
 const old=p.setSkin('daotong_moon');await Promise.resolve();
 await p.setSkin('daotong_snow');assert.equal(p.skin,'daotong_snow');
 assert.ok(pendingImages.has(delayed),'Expected a deliberately delayed source image');pendingImages.get(delayed)();await old;
 assert.equal(p.skin,'daotong_snow');assert.match(lastActorSource(canvas),/costumes\/snow\.png$/);
});
await check('destroy_invalidates_pending_skin_load',async create=>{
 const canvas=makeCanvas(),p=await create(canvas);p.seek(480);
 const delayed=sourceFor('assets/characters/daotong/costumes/festival.png');heldImages.add(delayed);
 const old=p.setSkin('daotong_festival');await Promise.resolve();const before=canvas.draws.slice(),skin=p.skin;p.destroy();
 assert.ok(pendingImages.has(delayed),'Expected a deliberately delayed source image');pendingImages.get(delayed)();await old;
 assert.equal(p.skin,skin);assert.deepEqual(canvas.draws,before);
});
await check('destroy_rejects_already_dequeued_frame',async create=>{
 const events=[],canvas=makeCanvas(),p=await create(canvas,{onEvent:e=>events.push(e)});p.play('play');
 const callbacks=[...raf.values()];raf.clear();assert.ok(callbacks.length);const before=canvas.draws.slice();p.destroy();clock+=300;
 for(const callback of callbacks)callback(clock);
 assert.equal(events.length,0);assert.deepEqual(canvas.draws,before);assert.equal(raf.size,0);
});
await check('destroy_during_event_does_not_draw_or_reschedule',async create=>{
 let p,eventCount=0;const canvas=makeCanvas();p=await create(canvas,{onEvent:()=>{eventCount++;p.destroy();}});p.play('play');
 const before=canvas.draws.slice();await step(300);assert.ok(eventCount>0);
 assert.deepEqual(canvas.draws,before);assert.equal(raf.size,0);
});
await check('destroy_disconnects_resize_and_blocks_public_mutation',async create=>{
 const canvas=makeCanvas(),p=await create(canvas);p.seek(480);const before=canvas.draws.slice(),ownObserver=observers.at(-1);p.destroy();
 p.play('win');p.seek(480);await p.setSkin('daotong_snow');
 assert.deepEqual(canvas.draws,before);assert.equal(raf.size,0);assert.equal(p.skin,'daotong_base');
 assert.ok(ownObserver?.disconnected,'Resize observer must be disconnected');
});
await check('hd_backing_tracks_css_size_and_device_pixel_ratio',async create=>{
 const canvas=makeCanvas(480,600),p=await create(canvas);p.seek(480);
 assert.ok(canvas.width>=480&&canvas.height>=600,'HD CSS dimensions should not upscale a 320x400 backing buffer');
 const first=canvas.height;globalThis.devicePixelRatio=2;await step(16);
 const observer=observers.at(-1);observer.callback([]);
 assert.ok(canvas.height>first,'DPR change should increase backing resolution up to native source limit');
 assert.equal(canvas.context.imageSmoothingEnabled,true);assert.equal(canvas.context.imageSmoothingQuality,'high');
});
await check('paused_resize_repaints_and_caps_native_sampling',async create=>{
 const canvas=makeCanvas(),p=await create(canvas);p.play('win');p.seek(480);canvas.setRect(4000,5000);globalThis.devicePixelRatio=3;
 const observer=observers.at(-1);assert.ok(observer,'Resize observer missing');observer.callback([]);
 const scaleX=canvas.width/320,scaleY=canvas.height/400;
 assert.ok(scaleX*.34*1.015<=1+1e-9&&scaleY*.34*1.015<=1+1e-9,'Backing sampling must not magnify native source pixels');
 assert.match(lastActorSource(canvas),/daotong\/win\.png$/);assert.equal(raf.size,0);
});
await check('all_three_actors_and_six_costumes_keep_pose_matrix',async create=>{
 for(const actor of ['daotong','taohua','hulu']){
  const canvas=makeCanvas(),p=await create(canvas,{actor});
  for(const action of ['idle','think','play','win','lose']){p.play(action);const sample=p.seek(480);assert.equal(sample.pose,['win','lose'].includes(action)?action:'master');}
  if(actor==='daotong')for(const skin of ['base','spring','ink','moon','snow','festival']){
   await p.setSkin('daotong_'+skin);
   for(const action of ['win','lose']){p.play(action);p.seek(480);const suffix=skin==='base'?`daotong/${action}.png`:`costumes/${skin}-poses/${action}.png`;assert.ok(lastActorSource(canvas).endsWith(suffix));}
  }
 }
});
await check('shared_cache_evicts_old_entries_without_losing_active_sources',async create=>{
 const keeperCanvas=makeCanvas(),keeper=await create(keeperCanvas,{actor:'taohua'});keeper.play('win');keeper.seek(480);
 const heldImage=keeperCanvas.drawnImages[0],file=sourceFor('assets/characters/taohua/win.png'),before=imageRequests.get(file)||0;
 const worker=await create(makeCanvas());
 for(const skin of ['spring','ink','moon','snow','festival'])await worker.setSkin('daotong_'+skin);
 keeper.seek(480);assert.equal(keeperCanvas.drawnImages[0],heldImage,'Cache eviction must preserve the image directly held by a live player');
 const later=await create(makeCanvas(),{actor:'taohua'});later.seek(480);
 assert.ok(imageRequests.get(file)>before,'Old source should have been evicted and requested again, rather than retained forever');
});
await check('failed_image_promise_is_removed_and_can_be_retried',async create=>{
 // Churn beyond the eight-entry cache so this target is not a prior cache hit.
 const worker=await create(makeCanvas());for(const skin of ['spring','ink','moon','snow','festival'])await worker.setSkin('daotong_'+skin);
 const file=sourceFor('assets/characters/hulu/master.png'),before=imageRequests.get(file)||0;failNextImages.add(file);
 await assert.rejects(()=>createActorPlayer(makeCanvas(),{actor:'hulu'}),/Deliberate mock image failure/);
 const p=await create(makeCanvas(),{actor:'hulu'});p.seek(480);
 assert.equal(imageRequests.get(file),before+2,'A rejected cache entry must not poison a later retry');
});

const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const evidence=[];for(const filename of new Set([playerFile,fileURLToPath(import.meta.url),...fetches,...imageFiles]))evidence.push({file:path.relative(root,filename).replaceAll('\\','/'),sha256:hash(await readFile(filename))});
const report={schemaVersion:1,validatedAt:new Date().toISOString(),status:results.every(r=>r.status==='passed')?'passed_node_lifecycle_checks':'failed_node_lifecycle_checks',browserOrGUIUsed:false,visualPass:false,userArtApproval:false,method:'Actual player module and actual project JSON, with controlled Node clock, RAF queue, Image completion and mock Canvas draw-call recording. No browser, rasterization, real-speed playback or human layout approval.',cachePolicy:{sharedEntryLimit:8,countsPendingAndResolved:true,eviction:'Least recently used shared promise entry only. Live players keep their direct image references.',failedRequest:'Rejected promise is evicted to permit retry.',destroy:'Invalidates pending work, clears player source/skin/HUD image references and disconnects resize observer.',memoryMeasured:false},results,evidence,limits:['Draw-call source/transform and lifecycle behavior only.','Adaptive resolution policy is verified mathematically; final visual appearance remains pending user review.','Image request counts and object identity prove cache eviction/retry and active-source continuity, not actual decoded memory usage.','Animation remains rigid still-pose UI transforms, not skeleton or AI video.']};
await mkdir(path.dirname(reportFile),{recursive:true});await writeFile(reportFile,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({status:report.status,checks:results.length,failures:results.filter(r=>r.status==='failed'),report:path.relative(root,reportFile)},null,2));
if(results.some(r=>r.status==='failed'))process.exitCode=1;
