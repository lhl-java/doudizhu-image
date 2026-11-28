"""Package existing native-Canvas pixels for manual review; no GUI or image model."""
from pathlib import Path
from datetime import datetime,timezone
from html import escape
from PIL import Image, __version__ as pillow_version
import hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'.work/native-playback-20261128/render-report.json'
OUT=ROOT/'preview/native-playback-20261128'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:p.relative_to(ROOT).as_posix()
def record(p):return {'file':rel(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def write(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def inside(f):
    p=(ROOT/f).resolve()
    if not p.is_relative_to(ROOT):raise ValueError('Outside project: '+f)
    return p

def main():
    report=read(SOURCE)
    key_audit=read(SOURCE.parent/'key-source-report.json');key_sources={c['id']:c['keyframes'] for c in key_audit['cases']}
    assert key_audit['status']=='passed_exact_key_source_checks_pending_user_review' and key_audit['keysChecked']==120
    assert report['status']=='exported_current_player_pixels_pending_user_review'
    assert len(report['cases'])==40 and len(report['aliases'])==45
    for e in report['inputEvidence']:assert sha(inside(e['file']))==e['sha256'],e['file']
    OUT.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(SOURCE,OUT/'render-report.original.json')
    shutil.copyfile(SOURCE.parent/'key-source-report.json',OUT/'key-source-report.original.json')
    packaged=[];copied_pngs=0
    for case in report['cases']:
        assert case['status']=='passed_offline_raster_checks_pending_user_review'
        folder=OUT/'clips'/case['id'];folder.mkdir(parents=True,exist_ok=True)
        frames=[]
        for frame in case['frames']:
            p=inside(frame['file']);assert sha(p)==frame['sha256']
            with Image.open(p) as image:
                assert image.size==(case['width'],case['height']) and image.mode=='RGBA'
                frames.append(image.copy())
        durations=[f['durationMs'] for f in case['frames']]
        assert sum(durations)==case['durationMs']
        animation=folder/'animation.webp'
        previous=read(folder/'animation.webp.derivation.json') if (folder/'animation.webp.derivation.json').is_file() else {}
        reusable=animation.is_file() and previous.get('sha256')==sha(animation) and previous.get('sourceFrameMetadata')==case['frames']
        if not reusable:frames[0].save(animation,format='WEBP',save_all=True,append_images=frames[1:],duration=durations,loop=0 if case['loop'] else 1,quality=88,method=4,exact=True,minimize_size=True)
        for frame in frames:frame.close()
        with Image.open(animation) as image:
            decoded_count=image.n_frames;decoded_duration=0;loop=image.info.get('loop')
            for i in range(decoded_count):image.seek(i);image.load();decoded_duration+=image.info['duration']
            assert decoded_duration==case['durationMs'] and loop==(0 if case['loop'] else 1)
        references=[]
        for source in case['rasterInputs']:
            p=inside(source['file']);assert sha(p)==source['sha256']
            references.append({**source,'purpose':'Actually drawn source PNG in the current player; not a new image-generation reference input.','sourceRecordSha256':sha(inside(source['record'])) if source.get('record') else None})
        common={'route':'derived-offline-native-canvas','newGeneratedArtwork':False,'newImageModelCall':False,'actualModel':None,'actualQuality':None,'modelQualityBoundary':'No image model used for this derived preview. Original model/quality evidence remains in original source records.','sourceCommit':report['sourceCommit'],'backend':report['backend'],'player':report['player'],'renderScript':report['script'],'rasterInputs':references,'newSharedStyleReferencesUsed':[],'imageReferenceBoundary':'Original adopted artwork only. Shared reference candidates were not used for generation in this batch. Raster input absolute paths and source records are listed per output.','alphaChecks':case['alphaChecks'],'visualPass':False,'userArtApproval':False,'targetClientVerified':False,'realSpeedPlaybackVerified':False,'browserOrGuiUsed':False}
        derivation={**common,'file':rel(animation),'sha256':sha(animation),'width':case['width'],'height':case['height'],'format':'WEBP','encoding':{'library':'Pillow','version':pillow_version,'quality':88,'method':4,'lossless':False,'exact':True,'minimize_size':True,'resize':False},'operation':'Native Canvas actual player PNG samples encoded as an animated WebP; lossy preview, not a source-art replacement.','sourceFrameMetadata':case['frames'],'durationMs':case['durationMs'],'loop':case['loop'],'decodedFrames':decoded_count,'decodedDurationMs':decoded_duration,'timingBoundary':'25fps sample timestamps and decoded animation duration; no wall-clock playback measurement.'}
        write(folder/'animation.webp.derivation.json',derivation)
        keys={}
        for label,key in case['keyframes'].items():
            source=inside(key['file']);dest=folder/(label+'.png');shutil.copyfile(source,dest)
            assert sha(dest)==key['sha256'];copied_pngs+=1
            with Image.open(dest) as image:assert image.size==(case['width'],case['height']) and image.mode=='RGBA'
            exact_key=key_sources[case['id']][label]
            assert exact_key['pixelSha256']==key['pixelSha256'] and exact_key['pixelsMatchOriginalExport']
            specific_refs=[source for source in references if source['file'] in exact_key['rasterInputFiles']]
            assert len(specific_refs)==len(exact_key['rasterInputFiles'])
            write(folder/(label+'.png.derivation.json'),{**common,'rasterInputs':specific_refs,'file':rel(dest),'sha256':sha(dest),'width':case['width'],'height':case['height'],'format':'PNG','pixelMode':'RGBA','operation':'Byte-identical copy of actual native-Canvas output; no crop, resize or AI edit.','sourceFrame':key,'atMs':key['atMs'],'exactDrawSourceCheck':exact_key,'sourceAuditScript':key_audit['script']})
            keys[label]={**record(dest),'atMs':key['atMs'],'derivation':rel(folder/(label+'.png.derivation.json'))}
        packaged.append({'id':case['id'],'actor':case['actor'],'skin':case['skin'],'action':case['action'],'reviewStatus':'pending_user_review','animation':{**record(animation),'derivation':rel(folder/'animation.webp.derivation.json')},'durationMs':case['durationMs'],'loop':case['loop'],'width':case['width'],'height':case['height'],'sourceFrames':case['frameCount'],'decodedFrames':decoded_count,'decodedDurationMs':decoded_duration,'keyframes':keys,'rasterInputs':references,'alphaChecks':case['alphaChecks']})
        print(json.dumps({'packaged':case['id'],'webpBytes':animation.stat().st_size,'decodedFrames':decoded_count,'durationMs':decoded_duration}),flush=True)
    names={'daotong':'玉绿道童','taohua':'桃花女修','hulu':'葫芦长者','daotong_base':'青云衣','daotong_spring':'桃花春衣','daotong_ink':'暮色墨衣','daotong_moon':'桂月金衣','daotong_snow':'雪色白衣','daotong_festival':'庆典红衣'}
    actions={'idle':'待机','think':'思考','play':'出牌','win':'胜利','lose':'失败'}
    html=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>现用角色播放器 · 离线像素审核</title><style>body{font:16px/1.7 "Microsoft YaHei",sans-serif;margin:0;background:#f5f0e2;color:#173f32}main{max-width:1280px;margin:auto;padding:24px}a{color:#216345}.notice{padding:16px;border:2px solid #bb9c53;border-radius:10px;background:#fff8e5}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}article{border:1px solid #cdbb8c;border-radius:8px;background:#fffcf4;padding:12px;min-width:0}.preview{width:100%;aspect-ratio:4/5;object-fit:contain;background:repeating-conic-gradient(#e7e3d8 0 25%,#fffaf0 0 50%) 0/20px 20px}.dark .preview{background:#172820}.keys{display:flex;gap:6px}.keys img{width:100%;background:#e9e8dd}.keys a{flex:1;min-width:0;font-size:12px}.links{display:flex;flex-wrap:wrap;gap:10px}button,input{font:inherit;padding:6px}h2{font-size:19px}small{color:#687461}</style><main>',
          '<h1>请审核这一批：当前播放器像素</h1><div class="notice">2026-11-28阶段候选。现用播放器直接执行于原生Canvas，导出40组透明动画、120张原样关键帧，覆盖45个角色/服装查看组合。本页可直接打开，无需本地服务器；动画编码时序不等于实际实速测量，未完成浏览器/CSS/客户端终验。</div>',
          '<p>这是已有独立静态姿势切换及整体变换，不是骨骼动画或AI视频。原画、原模型来源和质量记录保持不变。WebP为有损88质量预览；下方PNG是原样透明像素，可检查边界和细节。</p><p class="links"><a href="../review-current.html">整套美术审核</a><a href="manifest.json">来源与检查清单</a><a href="render-report.original.json">原生逐帧报告</a><button id="background">切换深浅底</button></p><label>筛选角色、服装或动作 <input id="filter" placeholder="例如 胜利、春衣、葫芦"></label><p>重点看：服装在胜负姿势中是否一致，手脚与饰物是否完整，透明边缘是否干净，动作开始/中段/结束是否自然。请按片段名反馈；全部状态仍为待用户审核。</p><div class="grid" id="clips">']
    for c in packaged:
        label=names.get(c['skin'],names[c['actor']])+' · '+actions[c['action']]
        html.append('<article data-search="'+escape(label+' '+c['id'],quote=True)+'"><h2>'+escape(label)+'</h2><img class="preview" loading="lazy" src="clips/'+escape(c['id'],quote=True)+'/animation.webp" alt="'+escape(label,quote=True)+'"><p>'+str(c['durationMs'])+'ms · '+('循环' if c['loop'] else '单次')+' · 480×600</p><p><button data-replay="'+escape(c['id'],quote=True)+'">重新播放</button> <a href="clips/'+escape(c['id'],quote=True)+'/animation.webp.derivation.json">逐图来源</a></p><div class="keys">')
        for key,text in [('start','起点'),('middle','中段'),('end','终点')]:html.append('<a href="clips/'+c['id']+'/'+key+'.png"><img loading="lazy" src="clips/'+c['id']+'/'+key+'.png" alt="'+text+'透明PNG">'+text+' '+str(c['keyframes'][key]['atMs'])+'ms</a>')
        html.append('</div><small>待用户审核 · 非浏览器或实机验收</small></article>')
    html.append('</div></main><script>document.querySelector("#filter").oninput=e=>document.querySelectorAll("article").forEach(a=>a.hidden=!a.dataset.search.includes(e.target.value));document.querySelector("#background").onclick=()=>document.querySelector("#clips").classList.toggle("dark");document.querySelectorAll("[data-replay]").forEach(b=>b.onclick=()=>{b.closest("article").querySelector(".preview").src="clips/"+b.dataset.replay+"/animation.webp?replay="+Date.now()});</script></html>')
    (OUT/'index.html').write_text('\n'.join(html),encoding='utf-8')
    artifacts=[record(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name not in ['manifest.json','validation.json']]
    manifest={'schemaVersion':1,'createdAt':datetime.now(timezone.utc).isoformat(),'status':'offline_pixels_pending_user_review','userArtApproval':False,'visualPass':False,'targetClientVerified':False,'browserOrGuiUsed':False,'wallClockPlaybackMeasured':False,'newImageGenerationCalls':0,'sourceCommit':report['sourceCommit'],'backend':report['backend'],'player':report['player'],'renderScript':report['script'],'packScript':record(Path(__file__)),'keySourceAuditScript':key_audit['script'],'inputEvidence':report['inputEvidence'],'aliases':report['aliases'],'counts':{'uniqueClips':len(packaged),'reviewCases':len(report['aliases']),'rawFrames':report['totalFrames'],'nativePngKeys':copied_pngs},'cases':packaged,'artifacts':artifacts,'originalRenderReport':record(OUT/'render-report.original.json'),'keySourceReport':record(OUT/'key-source-report.original.json'),'limits':report['limits']+['Raw full frame PNG sequence remains in the project .work folder, not in the public package; reproducible with the recorded renderer and exact input hashes.','WebP animation is a lossy preview at declared timings, not real-speed browser or target-client acceptance.']}
    write(OUT/'manifest.json',manifest)
    for a in artifacts:assert sha(inside(a['file']))==a['sha256']
    validation={'schemaVersion':1,'status':'passed_offline_package_checks_pending_user_review','browserOrGuiUsed':False,'visualPass':False,'userArtApproval':False,'uniqueClips':40,'reviewCases':45,'rawFrames':report['totalFrames'],'nativePngKeys':copied_pngs,'artifactHashesChecked':len(artifacts),'timingAndDecodeChecks':len(packaged),'errors':[],'totalBytes':sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())}
    write(OUT/'validation.json',validation)
    print(json.dumps(validation,ensure_ascii=False),flush=True)

if __name__=='__main__':main()
