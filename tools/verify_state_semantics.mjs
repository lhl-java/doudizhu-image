// Native-art state semantics and exact asset references. No browser or GUI.
import assert from 'node:assert/strict';
import {readFile,writeFile,access} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import crypto from 'node:crypto';
import {renderStateArt} from '../runtime/state-art.mjs';
const root=fileURLToPath(new URL('../',import.meta.url));
const read=async f=>JSON.parse(await readFile(path.join(root,f),'utf8'));
const [art,screens,I]=await Promise.all([read('runtime/state-art.json'),read('runtime/screens.json'),read('assets/game/runtime-index.json')]);
const byId=new Map(art.states.map(s=>[s.id,s])),tests=[],refs=new Set();let rendered=0;
const render=(id,actorId='daotong',skinId='daotong_base')=>renderStateArt(byId.get(id),{index:I,url:f=>f,actorId,skinId});
function check(name,fn){try{fn();tests.push({name,passed:true});}catch(e){tests.push({name,passed:false,detail:e.message});}}
check('original_state_title_body_and_spec_preserved',()=>{
 assert.equal(art.states.length,223);
 for(const s of art.states){const p=screens.screens.find(p=>p.id===s.screen),original=p.states[s.index];assert.equal(s.title,original.title);assert.equal(s.body,original.body);assert.equal(s.interactionSpec,original.behavior);}
});
for(const s of art.states)for(const actorId of ['daotong','taohua','hulu'])for(const skinId of actorId==='daotong'?I.costumes.map(c=>c.id):[actorId]){
 const html=render(s.id,actorId,skinId);rendered++;
 if(!html.includes(`data-state-art="${s.id}"`)||/undefined|NaN/.test(html))throw Error('Invalid native state '+s.id);
 for(const m of html.matchAll(/(?:src|href)="([^"]+)"/g))refs.add(m[1]);
 for(const m of html.matchAll(/url\('([^']+)'\)/g))refs.add(m[1]);
}
for(const file of refs)await access(path.join(root,file));
check('three_actors_six_costumes_state_matrix_has_real_assets',()=>{assert.equal(rendered,1784);assert.ok(refs.size>=70);});
const labels=id=>byId.get(id).actions.map(a=>a.label);
check('room_seats_and_actions_match_readiness',()=>{
 assert.equal(byId.get('09-room-waiting.state.0').visualBinding.seatStatuses.filter(v=>v==='空座').length,1);
 assert.ok(byId.get('09-room-waiting.state.0').actions.find(a=>a.label==='开始游戏').disabled);
 assert.deepEqual(labels('09-room-waiting.state.2'),['取消准备']);
 assert.equal(byId.get('09-room-waiting.state.3').visualBinding.seatStatuses.filter(v=>v==='房主').length,1);
 assert.ok(byId.get('09-room-waiting.state.3').actions.find(a=>a.label==='开始游戏').disabled);
});
check('reserved_seat_is_not_friend_room_preparation',()=>{assert.ok(!labels('17-reconnect.state.3').some(v=>/邀请|准备/.test(v)));assert.ok(render('17-reconnect.state.3').includes('你的座位已保留'));});
check('replay_pause_and_end_controls',()=>{assert.ok(labels('22-replay-history.state.2').includes('继续播放'));assert.deepEqual(labels('22-replay-history.state.3'),['重新播放','返回列表']);assert.ok(render('22-replay-history.state.3').includes('daotong/master.png'));});
check('tournament_outcomes_have_appropriate_actions',()=>{assert.ok(byId.get('28-tournament-waiting.state.1').actions.find(a=>a.label==='进入下一轮').disabled);assert.ok(!labels('28-tournament-waiting.state.2').some(v=>/取消报名|下一轮/.test(v)));});
check('room_summary_contains_three_player_sample_totals',()=>{const h=render('20-room-summary.state.1');for(const word of ['8 / 8','玉绿道童','桃花女修','葫芦长者','+800','−300','−500'])assert.ok(h.includes(word));assert.ok(h.includes('示例积分'));});
check('named_character_and_costume_assets_match_copy',()=>{for(const id of ['33-character-select.state.0','34-character-detail.state.0','34-character-detail.state.1'])assert.ok(render(id,'hulu','hulu').includes(I.actors.taohua.master));assert.ok(render('35-wardrobe.state.2').includes('costumes/spring.png'));assert.ok(render('25-ranked-result.state.1').includes('daotong/lose.png'));});
check('rank_result_uses_points_and_zero_floor',()=>{
 const samples=[['积分增加','+30','1280 分'],['积分减少','−15','1265 分'],['升段','渡劫境','1310 分'],['积分保底','炼气境','0 分']];
 for (const [i,words] of samples.entries()) {
  const html=render('25-ranked-result.state.'+i);
  for (const word of words) assert.ok(html.includes(word),word);
  assert.ok(!/☆|星级|state-stars|保护次数/.test(html));
  if (i===1||i===3) assert.ok(html.includes('daotong/lose.png'));
 }
});
check('incomplete_progress_is_not_full_reward_state',()=>{const h=render('43-daily-missions.state.0');assert.ok(h.includes('aria-valuenow="32"'));assert.ok(h.includes('state-star-unearned'));assert.ok(byId.get('43-daily-missions.state.0').actions.every(a=>a.disabled));});
check('counter_and_multiplier_use_data_panels',()=>{const h=render('55-card-counter.state.0');assert.ok(h.includes('state-counter'));assert.ok(!h.includes('state-card-row'));assert.ok(h.includes('大小王'));assert.ok(byId.get('55-card-counter.state.1').visualBinding.hideBaseCounter);assert.ok(byId.get('55-card-counter.state.2').actions.find(a=>a.label==='启用记牌器').disabled);assert.ok(render('55-card-counter.state.3').includes('叫抢倍率'));});
check('offline_play_pause_result_use_board_and_examples',()=>{for(const i of [1,2,3]){const b=byId.get('56-offline.state.'+i).visualBinding;assert.equal(b.stageMode,'offline-table');assert.equal(b.actorId,'daotong');}assert.deepEqual(labels('56-offline.state.2'),['继续练习','重新开始','退出练习']);assert.deepEqual(labels('56-offline.state.3'),['再练一局','返回']);const h=render('56-offline.state.3','hulu','hulu');assert.ok(h.includes('daotong/master.png'));assert.ok(!/\{难度\}|\{地主\/农民\}|\{练习胜利/.test(h));assert.ok(h.includes('美术示例数据'));assert.ok(!h.includes('铜钱</b>'));});
check('components_card_samples_and_mute_are_distinct',()=>{assert.ok(render('51-common-components.state.1').includes('primary-pressed.png'));assert.ok(render('51-common-components.state.2').includes('checkbox-on.png'));assert.ok(render('51-common-components.state.4').includes('data-state-focus'));assert.ok(render('52-card-and-effects.state.4').includes('cards-source/landlord.png'));assert.ok(render('52-card-and-effects.state.1').includes('back-ivory.png'));const mute=render('53-table-chat.state.3');assert.ok(mute.includes('语音已屏蔽')&&!mute.includes('state-voice-bars'));});
check('volume_controls_expose_current_percentage',()=>{const h=render('47-settings.state.1');assert.ok(h.includes('data-volume-for="music">60%'));assert.ok(h.includes('data-volume-for="sfx">80%'));});
const evidence=[];for(const f of ['runtime/state-art.json','runtime/state-art.mjs','runtime/state-art.css','runtime/screens.json','assets/game/runtime-index.json','tools/build_state_art.py','tools/verify_state_semantics.mjs'])evidence.push({file:f,sha256:crypto.createHash('sha256').update(await readFile(path.join(root,f))).digest('hex')});
const report={schemaVersion:1,validatedAt:new Date().toISOString(),status:tests.every(t=>t.passed)?'passed_node_state_semantics':'failed_node_state_semantics',browserOrGUIUsed:false,visualPass:false,userArtApproval:false,states:art.states.length,renderedActorCostumeStates:rendered,actualAssetReferences:refs.size,tests,evidence,method:'Actual native-state renderer string output, exact source copy/spec equality and real filesystem references. No browser, layout engine, rasterization, production state machine or user approval.',limits:['Sample totals, roles, difficulty and percentages demonstrate art states only.','State buttons provide local visual feedback, not production gameplay/account actions.','Current appearance and target-client fonts/performance remain pending user review.']};
await writeFile(path.join(root,'docs/STATE_SEMANTICS_VALIDATION_20261127.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({status:report.status,states:report.states,rendered,assetReferences:refs.size,tests:tests.length,failures:tests.filter(t=>!t.passed)},null,2));
if(tests.some(t=>!t.passed))process.exitCode=1;
