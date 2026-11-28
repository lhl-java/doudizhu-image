// Execute the actual current actor player on native Canvas, without a browser/GUI.
// This produces offline raster evidence for user review, not real-speed/client approval.
const fs=require('node:fs/promises');
const path=require('node:path');
const crypto=require('node:crypto');
const {fileURLToPath,pathToFileURL}=require('node:url');
const {createRequire}=require('node:module');
const {execFileSync}=require('node:child_process');
const ROOT=path.resolve(__dirname,'..');
const OUTPUT=path.join(ROOT,'.work/native-playback-20261128');
const MODULE=process.env.NATIVE_CANVAS_PATH||'C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@napi-rs/canvas';
const api=require(MODULE);
const moduleRequire=createRequire(require.resolve(MODULE));
const backendVersion=moduleRequire('./package.json').version;
const read=async file=>JSON.parse(await fs.readFile(path.join(ROOT,file),'utf8'));
const digest=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const rel=file=>path.relative(ROOT,file).replaceAll('\\','/');
const inside=file=>{const p=path.resolve(file);if(p!==ROOT&&!p.startsWith(ROOT+path.sep))throw Error('Outside project: '+p);return p;};
const usedFiles=new Set(),imageFiles=new WeakMap();
let usedByFrame=null;
globalThis.Image=class extends api.Image{
 set src(value){const file=inside(fileURLToPath(value));usedFiles.add(file);imageFiles.set(this,file);super.src=file;}
};
globalThis.fetch=async value=>{
 const file=inside(fileURLToPath(value));usedFiles.add(file);
 return {ok:true,json:async()=>JSON.parse(await fs.readFile(file,'utf8'))};
};
globalThis.requestAnimationFrame=()=>1;
globalThis.cancelAnimationFrame=()=>{};
globalThis.devicePixelRatio=1;

function pixels(canvas){
 const d=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
 let minX=canvas.width,minY=canvas.height,maxX=-1,maxY=-1,edge=0,visible=0;
 for(let y=0;y<canvas.height;y++)for(let x=0;x<canvas.width;x++){
  const a=d[(y*canvas.width+x)*4+3];if(a<=16)continue;
  visible++;minX=Math.min(minX,x);minY=Math.min(minY,y);maxX=Math.max(maxX,x);maxY=Math.max(maxY,y);
  if(x===0||y===0||x===canvas.width-1||y===canvas.height-1)edge++;
 }
 return {pixelSha256:digest(d),visiblePixelsAbove16:visible,edgePixelsAbove16:edge,boundsAbove16:visible?[minX,minY,maxX+1,maxY+1]:null};
}
async function savePng(canvas,file,atMs,pose){
 const bytes=canvas.toBuffer('image/png');await fs.writeFile(file,bytes);
 return {file:rel(file),atMs,sha256:digest(bytes),pose,...pixels(canvas)};
}
async function main(){
 await fs.mkdir(OUTPUT,{recursive:true});
 const index=await read('assets/game/runtime-index.json'),manifest=await read('assets/animations/characters/manifest.json');
 const art=await read('assets/game/manifest.json'),registry=new Map(art.assets.map(a=>[a.file,a]));
 const playerFile='assets/animations/characters/player.mjs';
 const {createActorPlayer}=await import(pathToFileURL(path.join(ROOT,playerFile)));
 const variants=[...['daotong','taohua','hulu'].map(actor=>({actor,skin:actor==='daotong'?'daotong_base':actor})),...index.costumes.filter(c=>c.id!=='daotong_base').map(c=>({actor:'daotong',skin:c.id}))];
 const cases=[],aliases=[];
 for(const actor of Object.keys(index.actors))for(const action of ['idle','think','play','win','lose'])aliases.push({role:'actor',actor,skin:actor==='daotong'?'daotong_base':actor,action,clipId:`${actor}-${actor==='daotong'?'daotong_base':actor}-${action}`});
 for(const c of index.costumes)for(const action of ['idle','think','play','win','lose'])aliases.push({role:'costume',actor:'daotong',skin:c.id,action,clipId:`daotong-${c.id}-${action}`});
 for(const {actor,skin} of variants){
  const canvas=api.createCanvas(480,600);canvas.getBoundingClientRect=()=>({width:480,height:600});
  const ctx=canvas.getContext('2d'),draw=ctx.drawImage.bind(ctx);
  ctx.drawImage=(image,...args)=>{const source=imageFiles.get(image);if(source&&usedByFrame)usedByFrame.add(source);return draw(image,...args);};
  const player=await createActorPlayer(canvas,{actor,skin});
  try{
   for(const action of ['idle','think','play','win','lose']){
    const clip=manifest.clips.find(c=>c.actor===actor&&c.action===action),id=`${actor}-${skin}-${action}`;
    if(clip.durationMs%40)throw Error('Non-exact 25fps timing: '+id);
    const directory=inside(path.join(OUTPUT,'cases',id));await fs.mkdir(path.join(directory,'frames'),{recursive:true});
    player.play(action);const frames=[],actualSources=new Set();let edgePixels=0,minAlphaArea=Infinity;
    for(let t=0;t<clip.durationMs;t+=40){
     usedByFrame=new Set();const state=player.seek(t);for(const f of usedByFrame)actualSources.add(f);
     const row=await savePng(canvas,path.join(directory,'frames',String(frames.length).padStart(3,'0')+'.png'),t,state.pose);
     edgePixels+=row.edgePixelsAbove16;minAlphaArea=Math.min(minAlphaArea,row.visiblePixelsAbove16);
     frames.push({...row,durationMs:40});
    }
    const keyframes={};
    const times={start:0,middle:['win','lose'].includes(action)?480:Math.floor(clip.durationMs/80)*40,end:clip.durationMs};
    for(const [label,time] of Object.entries(times)){usedByFrame=new Set();const state=player.seek(time);for(const f of usedByFrame)actualSources.add(f);keyframes[label]=await savePng(canvas,path.join(directory,label+'.png'),time,state.pose);}
    const rasterInputs=[];
    for(const file of actualSources){const f=rel(file);rasterInputs.push({file:f,absolutePath:file,sha256:digest(await fs.readFile(file)),record:registry.get(f)?.record||null});}
    const loopsMatch=!clip.loop||keyframes.start.pixelSha256===keyframes.end.pixelSha256;
    const alphaChecks={frameCount:frames.length,noSignificantEdgeClipping:edgePixels===0,edgePixelsAbove16:edgePixels,allFramesVisible:minAlphaArea>0,loopEndpointMatchesStart:loopsMatch};
    const pass=edgePixels===0&&minAlphaArea>0&&loopsMatch;
    const row={id,actor,skin,action,width:canvas.width,height:canvas.height,durationMs:clip.durationMs,loop:clip.loop,frameCount:frames.length,frames,keyframes,rasterInputs,alphaChecks,status:pass?'passed_offline_raster_checks_pending_user_review':'failed_offline_raster_checks',visualPass:false};
    await fs.writeFile(path.join(directory,'result.json'),JSON.stringify(row,null,2)+'\n');cases.push(row);
    console.log(JSON.stringify({clip:id,frames:frames.length,status:row.status,edgePixels,loopEndpointMatchesStart:loopsMatch}));
   }
  }finally{player.destroy();}
 }
 usedByFrame=null;
 for(const f of [__filename,path.join(ROOT,playerFile),path.join(ROOT,'assets/game/runtime-index.json'),path.join(ROOT,'assets/game/manifest.json')])usedFiles.add(f);
 const inputEvidence=[];for(const file of [...usedFiles].sort())inputEvidence.push({file:rel(file),sha256:digest(await fs.readFile(file))});
 const report={schemaVersion:1,createdAt:new Date().toISOString(),status:cases.every(c=>c.status.startsWith('passed'))?'exported_current_player_pixels_pending_user_review':'offline_raster_issues_found',sourceCommit:execFileSync('git',['rev-parse','HEAD'],{cwd:ROOT,encoding:'utf8'}).trim(),backend:{name:'@napi-rs/canvas',version:backendVersion},player:{file:playerFile,sha256:digest(await fs.readFile(path.join(ROOT,playerFile)))},script:{file:rel(__filename),sha256:digest(await fs.readFile(__filename))},inputEvidence,aliases,cases,uniqueClips:cases.length,reviewCases:aliases.length,totalFrames:cases.reduce((n,c)=>n+c.frameCount,0),method:'Actual unchanged createActorPlayer module, local Image/JSON adapters and native Canvas rasterization at exact 40ms samples. No browser/GUI, CSS layout, wall-clock/real-speed playback or target-client approval.',visualPass:false,userArtApproval:false,targetClientVerified:false,newGeneratedArtwork:false,limits:['Rigid existing still-pose transforms and real static pose switches; not skeletal motion or AI video.','Native Canvas can differ from a target browser/engine in resampling and blending.','Alpha-edge checks prove raster containment only, not aesthetic/identity or real-speed acceptance.']};
 await fs.writeFile(path.join(OUTPUT,'render-report.json'),JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({completed:true,status:report.status,uniqueClips:report.uniqueClips,reviewCases:report.reviewCases,totalFrames:report.totalFrames,report:rel(path.join(OUTPUT,'render-report.json'))}));
 if(cases.some(c=>c.status.startsWith('failed')))process.exitCode=1;
}
main().catch(error=>{console.error(error);process.exitCode=1});
