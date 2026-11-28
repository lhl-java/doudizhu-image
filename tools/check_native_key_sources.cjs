// Re-render only key timestamps with the actual player; no browser/GUI.
const fs=require('node:fs/promises'),path=require('node:path'),crypto=require('node:crypto');
const {fileURLToPath,pathToFileURL}=require('node:url');
const ROOT=path.resolve(__dirname,'..'),OUTPUT=path.join(ROOT,'.work/native-playback-20261128');
const api=require(process.env.NATIVE_CANVAS_PATH||'C:/Users/luyua/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@napi-rs/canvas');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const rel=p=>path.relative(ROOT,p).replaceAll('\\','/');
const imageFiles=new WeakMap();let drawn=null;
function local(value){const p=fileURLToPath(value);if(!p.startsWith(ROOT+path.sep))throw Error('Outside project');return p;}
globalThis.Image=class extends api.Image{set src(value){const p=local(value);imageFiles.set(this,p);super.src=p;}};
globalThis.fetch=async value=>({json:async()=>JSON.parse(await fs.readFile(local(value),'utf8'))});
globalThis.requestAnimationFrame=()=>1;globalThis.cancelAnimationFrame=()=>{};globalThis.devicePixelRatio=1;
(async()=>{
 const report=JSON.parse(await fs.readFile(path.join(OUTPUT,'render-report.json'),'utf8'));
 const playerFile='assets/animations/characters/player.mjs';
 if(hash(await fs.readFile(path.join(ROOT,playerFile)))!==report.player.sha256)throw Error('Player source changed');
 const {createActorPlayer}=await import(pathToFileURL(path.join(ROOT,playerFile)));
 const cases=[];
 for(const c of report.cases){
  const canvas=api.createCanvas(480,600);canvas.getBoundingClientRect=()=>({width:480,height:600});
  const ctx=canvas.getContext('2d'),original=ctx.drawImage.bind(ctx);
  ctx.drawImage=(image,...args)=>{if(drawn)drawn.add(imageFiles.get(image));return original(image,...args);};
  const player=await createActorPlayer(canvas,{actor:c.actor,skin:c.skin});player.play(c.action);const keyframes={};
  try{for(const [name,key] of Object.entries(c.keyframes)){
   drawn=new Set();player.seek(key.atMs);
   const actualPixelSha=hash(ctx.getImageData(0,0,canvas.width,canvas.height).data);
   if(actualPixelSha!==key.pixelSha256)throw Error('Key pixels no longer match: '+c.id+'/'+name);
   const files=[...drawn].map(rel).sort();if(!files.length)throw Error('No source image');
   keyframes[name]={atMs:key.atMs,pixelSha256:actualPixelSha,pixelsMatchOriginalExport:true,rasterInputFiles:files};drawn=null;
  }}finally{player.destroy();}
  cases.push({id:c.id,keyframes});
 }
 const result={schemaVersion:1,status:'passed_exact_key_source_checks_pending_user_review',browserOrGuiUsed:false,visualPass:false,userArtApproval:false,sourceCommit:report.sourceCommit,player:report.player,script:{file:rel(__filename),sha256:hash(await fs.readFile(__filename))},keysChecked:cases.reduce((n,c)=>n+Object.keys(c.keyframes).length,0),cases,method:'Actual current player re-rendered at each exact PNG key timestamp; RGBA pixel hashes matched the original native export and drawImage inputs were recorded for that single image.'};
 await fs.writeFile(path.join(OUTPUT,'key-source-report.json'),JSON.stringify(result,null,2)+'\n');
 console.log(JSON.stringify({status:result.status,keysChecked:result.keysChecked}));
})().catch(e=>{console.error(e);process.exitCode=1});
