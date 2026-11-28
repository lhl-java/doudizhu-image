"""Build the current art review from adopted files; file operations only, no GUI."""
from pathlib import Path
from html import escape
from urllib.parse import urlencode
import json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'preview/review-20261128'
OUT.mkdir(parents=True,exist_ok=True)
read=lambda f:json.loads((ROOT/f).read_text(encoding='utf-8-sig'))
screens=read('runtime/screens.json')['screens']
assets=read('assets/game/manifest.json')['assets']
index=read('assets/game/runtime-index.json')
def runtime(label,**query):
    return '<a target="_blank" rel="noopener" href="../../runtime/art-preview.html?'+escape(urlencode(query),quote=True)+'">'+escape(label)+'</a>'
css='''body{font:16px/1.7 "Microsoft YaHei",sans-serif;color:#173f32;background:#f5efe1;margin:0}main{max-width:1300px;margin:auto;padding:24px}a{color:#216345}h1{font-size:30px}h2{font-size:23px}section{padding:20px;border:1px solid #cfbd91;border-radius:12px;background:#fffcf4;margin:22px 0}.notice{padding:16px;border:2px solid #b99c57;background:#fff7de;border-radius:10px}.links{display:flex;gap:8px;flex-wrap:wrap}.links a,.state-links a{padding:4px 10px;border:1px solid #c5b180;border-radius:5px;text-decoration:none;background:#fff9ec}.screen{padding:12px 0;border-bottom:1px solid #e0d4b6}.state-links{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0;font-size:14px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px}figure{margin:0;padding:10px;border:1px solid #dacba6;background:#f7f0dd;border-radius:8px;min-width:0}.art{height:210px;display:flex;align-items:center;justify-content:center;background:repeating-conic-gradient(#e9e6db 0 25%,#fff9ee 0 50%) 0/20px 20px}.art img{max-height:100%;max-width:100%;object-fit:contain}.dark .art{background:#172820}.dark{color:#e9efd9;background:#20382c}figcaption{font-size:13px;overflow-wrap:anywhere;margin-top:6px}small{color:#64735f}button{font:inherit;padding:5px 12px;color:#173f32;border:1px solid #b6a16c;background:#fff7e5;border-radius:6px}summary{cursor:pointer}input{font:inherit;padding:8px;max-width:95%}.motion a{margin:5px;display:inline-block}.muted{color:#716b59}@media(max-width:650px){main{padding:12px}section{padding:12px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}'''
parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>道友请出牌 · 2026-11-28 美术审核</title><style>'+css+'</style><main>',
 '<h1>请审核这一批</h1><p>《道友请出牌》 · 2026-11-28 阶段候选</p><div class="notice">本批补齐现用播放器直接导出的透明像素帧与动画文件，并核对历史证据适用版本。它们是离线渲染预览，不能代替浏览器显示、实速测量或目标客户端终验。全部当前视觉效果仍待你审核。</div>',
 '<p>功能参照为手机端《欢乐斗地主》，美术统一为道家Q版。用户已明确“不用管客户端”，本次交付只涵盖整套美术资源、来源与预览；画面与动作仍待你审核。</p>',
 '<nav class="links"><a href="../native-playback-20261128/index.html">当前播放器离线动画与透明帧</a><a href="../reference-coverage-20261128/index.html">逐图参考：道家Q版来源</a><a href="#priority">重点审核</a><a href="#screens">60界面 / 223状态</a><a href="#motion">角色 / 服装 / 12FX</a><a href="#assets">全部采用素材</a><a href="../review-20261111/motion/index.html">历史实速录像</a><a href="../../docs/EVIDENCE_APPLICABILITY_20261128.json">证据版本对照</a></nav>',
 '<section id="priority"><h2>本批优先审核</h2><ol><li>27/37详情和40资料：头像/商品完整，说明与末行可滚动查看。</li><li>角色卡页与匹配页：底部角色名、状态不被按钮遮住。</li><li>35装扮页：动作停住后换装立刻更新；加载期间快速换装保持最后选择；选中卡与服装一致。</li><li>三角色动作在大画面中保持清晰；快速切页、切动作后无旧角色触发的残留特效。</li><li>09准备/房主、17保座、20总分、22回放结束、28赛事结果、55记牌器/倍率、56单机练习的图片、按钮与文案对应。单机状态展示三人牌桌；金额、积分和难度均为美术示例。</li><li>两种横屏比例下内容完整；音量滑块显示当前百分比，12种特效首次加载也能看到开头。</li></ol><div class="links">']
for n in ['05','09','27','33','34','35','37','40','55']:
    p=next(p for p in screens if p['id'].startswith(n+'-'))
    parts.append(runtime(n+' '+p['title'],screen=p['id']))
parts.append('</div><p>大厅八个入口已按明确页面绑定；请点击经典、好友同玩、排位、赛事、残局、单机、商城、活动核对页面。状态选择器现有“基础画面”，关闭任一状态后可以直接重选第0态；资料/投票行的查看反馈与当前行对应，活动横幅描述随图片更新。全部243张采用PNG和60张当前设计稿的参考链可在逐图来源页复核。</p><p>请反馈“页号 / 状态 / 问题”；当前画面和动作未审核项保持待确认；客户端接入不在本轮范围。</p></section>')
parts.append('<section id="screens"><h2>全部界面与状态</h2><label>筛选页号或名称 <input id="find" placeholder="例如35、装扮、结算"></label>')
for p in screens:
    parts.append('<details class="screen" data-search="'+escape(p['id']+' '+p['title'],quote=True)+'"><summary>'+escape(p['id']+' '+p['title'])+' · '+str(len(p['states']))+'状态</summary><div class="state-links">'+runtime('基础宽屏',screen=p['id'],aspect='wide')+runtime('基础16:9',screen=p['id'],aspect='standard')+'</div><div class="state-links">')
    for i,s in enumerate(p['states']):
        for aspect,label in [('wide','宽屏'),('standard','16:9')]:parts.append(runtime(f'{i} {s["name"]} · {label}',screen=p['id'],state=i,aspect=aspect))
    parts.append('</div></details>')
parts.append('</section><section id="motion"><h2>当前动作、服装与特效</h2><p>点击后由你查看当前播放器。动作采用独立静态姿势切换与整体关键帧变换，不是骨骼关节动画或AI视频。</p>')
labels={'idle':'待机','think':'思考','play':'出牌','win':'胜利','lose':'失败'}
for actor,a in index['actors'].items():
    parts.append('<h3>'+escape(a['name'])+'</h3><div class="links motion">')
    parts.extend(runtime(label,screen='02-lobby',actor=actor,action=action) for action,label in labels.items())
    parts.append('</div>')
for c in index['costumes']:
    parts.append('<h3>'+escape(c['name'])+'</h3><div class="links motion">')
    parts.extend(runtime(label,screen='35-wardrobe',actor='daotong',skin=c['id'],action=action) for action,label in labels.items())
    parts.append('</div>')
parts.append('<h3>12种特效</h3><div class="links motion">')
parts.extend(runtime(f['id'],screen='14-play-turn',fx=f['id']) for f in index['fx'])
parts.append('</div><p class="muted">旧录像保留旧版来源；最新播放器与状态仍须你实际审核。</p></section><section id="assets"><h2>全部采用素材</h2><p>直接显示当前独立原文件，透明底可切换。预览图板只用于低分辨率参考，不当作高清角色素材。</p><button id="background" type="button">切换深浅背景</button><div id="art-list">')
for kind in dict.fromkeys(a['kind'] for a in assets):
    group=[a for a in assets if a['kind']==kind]
    parts.append('<details open><summary>'+escape(kind)+f' · {len(group)}</summary><div class="grid">')
    for a in group:
        f='../../'+a['file'];rec='../../'+a['record']
        parts.append('<figure><a class="art" target="_blank" href="'+escape(f,quote=True)+'"><img loading="lazy" src="'+escape(f,quote=True)+'" alt="'+escape(a['id'],quote=True)+'"></a><figcaption>'+escape(a['id'])+f'<br>{a["width"]} × {a["height"]} · '+escape(a.get('pixelMode','PNG'))+'<br><a href="'+escape(rec,quote=True)+'" target="_blank">来源记录</a></figcaption></figure>')
    parts.append('</div></details>')
parts.append('</div></section><p><a href="../../docs/CURRENT_ART_STATUS.json">当前交接与验收边界</a> · <a href="../../assets/game/README.md">引擎接入说明</a></p></main><script>document.querySelector("#find").oninput=e=>{const q=e.target.value;document.querySelectorAll(".screen").forEach(el=>{el.hidden=!el.dataset.search.includes(q)})};document.querySelector("#background").onclick=()=>document.querySelector("#art-list").classList.toggle("dark");</script></html>')
(OUT/'index.html').write_text('\n'.join(parts),encoding='utf-8')
(ROOT/'preview/review-current.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>道友请出牌 · 审核入口</title><meta http-equiv="refresh" content="0;url=review-20261128/index.html"><p><a href="review-20261128/index.html">请审核这一批：2026-11-28阶段候选</a></p></html>\n',encoding='utf-8')
print(json.dumps({'entry':str(OUT.relative_to(ROOT)/'index.html'),'screens':len(screens),'states':sum(len(p['states']) for p in screens),'adoptedAssets':len(assets)},ensure_ascii=False))
