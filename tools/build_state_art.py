"""Create explicit art layouts for every existing screen state, without changing historical design records."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib,json
r=Path(__file__).resolve().parents[1]
s=json.loads((r/'runtime/screens.json').read_text(encoding='utf-8-sig'))
# One entry per state in the adopted state specifications, in their original order.
plans={
'01':['login','login','loading','error'],'02':['inline','badge','loading'],
'03':['selection','locked','rules'],'04':['inline','resource','selection'],
'05':['loading','inline','error'],'06':['inline','empty'],
'07':['selection','inline','error'],'08':['form','error','error','error'],
'09':['seats','seats','seats','seats'],'10':['list','list','empty'],
'11':['table','table','table','table'],'12':['table','table','table','table'],
'13':['table','table','table','table'],'14':['table','table','table','table'],
'15':['table','table','table','table'],'16':['table','table','table'],
'17':['loading','error','inline','seats'],'18':['result','result','result','result'],
'19':['result','result','resource'],'20':['result','result','confirm'],
'21':['settings','confirm','cards'],'22':['empty','table','table','result'],
'23':['inline','reward','locked'],'24':['progress','progress','locked','reward'],
'25':['result','result','result','result'],'26':['list','locked','list','locked'],
'27':['inline','resource','inline'],'28':['loading','result','result','confirm'],
'29':['reward','reward','empty'],'30':['selection','locked','selection'],
'31':['table','table','table'],'32':['result','result','result'],
'33':['selection','locked','selection'],'34':['selection','selection','locked'],
'35':['locked','selection','costume','costume'],'36':['list','locked','list','selection'],
'37':['resource','resource','confirm','reward'],'38':['resource','resource','confirm','reward'],
'39':['list','empty','locked','inline'],'40':['profile','profile','form','inline'],
'41':['list','list','empty','list'],'42':['list','empty','loading'],
'43':['progress','reward','reward','empty'],'44':['reward','reward','locked','confirm'],
'45':['list','reward','reward','locked'],'46':['mail','reward','mail','locked','empty'],
'47':['settings','settings','inline','confirm'],'48':['rules','rules','rules'],
'49':['rules','form','inline','empty'],'50':['confirm','confirm','error','reward','empty'],
'51':['components','components','components','components','components'],
'52':['cards','cards','cards','cards','cards','cards'],
'53':['chat','chat','voice','voice'],'54':['seats','inline','inline','error'],
'55':['cards','locked','resource','rules'],'56':['inline','table','confirm','result'],
'57':['selection','locked','selection','rules'],'58':['resource','resource','reward','locked'],
'59':['progress','reward','reward','progress'],'60':['confirm','error','loading','error']}
actions={'empty':['返回'],'loading':['取消'],'error':['重试','返回'],'confirm':['取消','确认'],'rules':['关闭'],'locked':['返回'],'reward':['领取'],'resource':['取消','确认'],'seats':['邀请好友','准备'],'form':['取消','保存'],'voice':['关闭'],'inline':['关闭'],'badge':['关闭'],'selection':['使用'],'login':['进入游戏'],'costume':['保存装扮'],'profile':['关闭'],'settings':['保存设置'],'list':['查看'],'cards':['关闭'],'progress':['查看奖励'],'result':['返回大厅','再来一局'],'table':['不出','提示','出牌'],'chat':['发送'],'mail':['领取附件'],'components':['关闭']}
# Bind named examples to their actual adopted assets. The historical copy remains exact.
visual_bindings={
    '09-room-waiting.state.0':dict(seatStatuses=['房主','已准备','空座']),
    '09-room-waiting.state.1':dict(seatStatuses=['未准备','已准备','已准备']),
    '09-room-waiting.state.2':dict(seatStatuses=['已准备','已准备','已准备']),
    '09-room-waiting.state.3':dict(seatStatuses=['房主','未准备','已准备']),
    '17-reconnect.state.3':dict(seatVariant='reserved',seatStatuses=['你的座位已保留','牌友已入座','牌友已入座']),
    '20-room-summary.state.0':dict(pose='master',summaryRounds='3 / 8'),
    '20-room-summary.state.1':dict(pose='master',summaryRounds='8 / 8'),
    '22-replay-history.state.3':dict(pose='master',replayEnded=True),
    '25-ranked-result.state.1':dict(pose='lose'),
    '25-ranked-result.state.3':dict(pose='lose'),
    '33-character-select.state.0':dict(actorId='taohua'),
    '33-character-select.state.2':dict(actorId='daotong',skinId='daotong_base'),
    '34-character-detail.state.0':dict(actorId='taohua'),
    '34-character-detail.state.1':dict(actorId='taohua'),
    '35-wardrobe.state.1':dict(actorId='daotong',skinId='daotong_ink'),
    '35-wardrobe.state.2':dict(actorId='daotong',skinId='daotong_spring'),
    '35-wardrobe.state.3':dict(actorId='daotong',skinId='daotong_base'),
    '36-shop.state.3':dict(actorId='hulu',expressionId='smile'),
    '43-daily-missions.state.0':dict(progressPercent=32,earnedStars=1),
    '53-table-chat.state.0':dict(chatVariant='phrases'),
    '53-table-chat.state.1':dict(chatVariant='expressions'),
    '53-table-chat.state.2':dict(voiceMuted=False),
    '53-table-chat.state.3':dict(voiceMuted=True),
    '54-disband-vote.state.0':dict(seatVariant='vote'),
    '57-hero-skills.state.0':dict(actorId='taohua'),
    '57-hero-skills.state.2':dict(actorId='daotong',skinId='daotong_base'),
    '59-achievements-growth.state.0':dict(progressPercent=32,earnedStars=1),
    '55-card-counter.state.0':dict(cardsVariant='counter'),
    '55-card-counter.state.1':dict(hideBaseCounter=True),
    '55-card-counter.state.2':dict(hideBaseCounter=True),
    '55-card-counter.state.3':dict(multiplierDetails=True),
    '56-offline.state.1':dict(actorId='daotong',skinId='daotong_base',stageMode='offline-table',exampleValues={'{入门/进阶/挑战}':'入门'}),
    '56-offline.state.2':dict(actorId='daotong',skinId='daotong_base',stageMode='offline-table'),
    '56-offline.state.3':dict(actorId='daotong',skinId='daotong_base',stageMode='offline-table',pose='master',exampleValues={'{练习胜利 / 再接再厉}':'练习胜利','{难度}':'入门','{地主/农民}':'地主'}),
}
action_overrides={
    '09-room-waiting.state.0':[('邀请好友',False),('开始游戏',True)],
    '09-room-waiting.state.1':[('准备',False)],
    '09-room-waiting.state.2':[('取消准备',False)],
    '09-room-waiting.state.3':[('离开房间',False),('开始游戏',True)],
    '17-reconnect.state.3':[('重连',False),('返回大厅',False)],
    '20-room-summary.state.2':[('返回大厅',False)],
    '22-replay-history.state.2':[('继续播放',False),('下一手',False)],
    '22-replay-history.state.3':[('重新播放',False),('返回列表',False)],
    '28-tournament-waiting.state.1':[('进入下一轮',True),('查看赛程',False)],
    '28-tournament-waiting.state.2':[('查看赛事结算',False),('返回赛事',False)],
    '55-card-counter.state.1':[('启用记牌器',False),('关闭',False)],
    '55-card-counter.state.2':[('启用记牌器',True),('关闭',False)],
    '56-offline.state.1':[('提示',False),('出牌',True),('暂停',False)],
    '56-offline.state.2':[('继续练习',False),('重新开始',False),('退出练习',False)],
    '56-offline.state.3':[('再练一局',False),('返回',False)],
}
for i,state in enumerate(['normal','pressed','selected','disabled','focus']):
    visual_bindings[f'51-common-components.state.{i}']=dict(controlState=state)
for i,variant in enumerate(['faces','backs','selection','disabled','identities','static-fx']):
    visual_bindings[f'52-card-and-effects.state.{i}']=dict(cardsVariant=variant)
allstates=[]
for p in s['screens']:
    nums=p['id'][:2];kinds=plans[nums]
    if len(kinds)!=len(p['states']):raise ValueError('State count differs '+p['id'])
    for i,(st,kind) in enumerate(zip(p['states'],kinds)):
        name=st['name'];text=st['body'];disabled=list(st['disabledReasons'])
        unavailable=kind=='locked' or name in ['未到','售罄','过期','已领取','已领','已兑','已使用','已邀请','已报名','已签','使用中','已选','未完成','未达','要不起','不合法牌型','未选','条件不足','余额不足','资源不足','不足','用尽','未拥有','未解锁']
        if unavailable and not disabled:disabled=[name]
        cta=st['buttons'] or (p['actions'] if kind in ['inline','selection','costume','table','resource','result','list','progress','login'] else actions[kind])
        if nums=='54':
            # A vote uses the existing vote choices, never friend-room preparation labels.
            cta=[['拒绝','同意'],['查看战绩','关闭'],['返回牌局'],['关闭']][i]
        # These are art-preview action labels, never a success/payment/gameplay claim.
        cta=[dict(label=t,disabled=unavailable and t not in ['返回','返回大厅','关闭','取消','查看','查看详情','提示','重试','不出','还原']) for t in cta]
        state_id=p['id']+'.state.'+str(i)
        if state_id in action_overrides:cta=[dict(label=t,disabled=disabled) for t,disabled in action_overrides[state_id]]
        if state_id=='28-tournament-waiting.state.1':disabled.append('等待下一轮就绪；美术示例不代表服务器已允许进入。')
        entry=dict(id=p['id']+'.state.'+str(i),screen=p['id'],index=i,name=name,title=st['title'],body=text,layout=kind,scene=p['art']['scene'],icon={'empty':'mail' if nums=='46' else 'inventory','locked':'lock','loading':'refresh','reward':'gift','error':'network','resource':'coin','result':'trophy','seats':'friends','progress':'star','voice':'voice'}.get(kind,'help'),actions=cta,disabledReasons=disabled,interactionSpec=st['behavior'],visualReview='pending_browser_visual_review')
        if entry['id'] in visual_bindings:entry['visualBinding']=visual_bindings[entry['id']]
        allstates.append(entry)
doc=dict(schemaVersion=1,updatedAt=datetime.now(timezone.utc).isoformat(),source='runtime/screens.json',sourceSha256=hashlib.sha256((r/'runtime/screens.json').read_bytes()).hexdigest(),scope='223 native art-state layouts with exact source copy and disabled reasons; local visual feedback only',states=allstates,counts=dict(total=len(allstates),layouts=dict(Counter(x['layout'] for x in allstates))),browserVisualReviewPassed=False)
(r/'runtime/state-art.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(doc['counts']))
