"""Static source, review-link and requirement verification; no browser/GUI."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote,parse_qs
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
read=lambda f:json.loads((ROOT/f).read_text(encoding='utf-8-sig'))
status=read('docs/CURRENT_ART_STATUS.json')
errors=[];counts={}
def check(ok,kind,detail):
    counts[kind]=counts.get(kind,0)+1
    if not ok:errors.append({'check':kind,'detail':detail})
def digest(f):return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
for e in status['candidateSourceEvidence']+status['historicalEvidence']:
    check((ROOT/e['file']).is_file() and digest(e['file'])==e['sha256'],'source_hash',e['file'])
screens={s['id']:s for s in read('runtime/screens.json')['screens']}
index=read('assets/game/runtime-index.json');deep_states=set();deep_bases=set();actions=set();fx=set();gallery=set()
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for key in ['href','src','poster']:
            if key in a:self.refs.append((tag,a[key]))
parser=Links();parser.refs=[]
page=ROOT/status['reviewPage'];parser.feed(page.read_text(encoding='utf-8'))
for tag,href in parser.refs:
    u=urlsplit(href)
    if u.scheme or u.netloc or not u.path:continue
    target=(page.parent/unquote(u.path)).resolve()
    check(target.is_relative_to(ROOT) and target.is_file(),'local_review_link',href)
    if target==ROOT/'runtime/art-preview.html':
        p=parse_qs(u.query);sid=p.get('screen',[''])[0];aspect=p.get('aspect',['wide'])[0]
        valid=sid in screens and aspect in ['wide','standard'];check(valid,'deep_link_page',href)
        if not valid:continue
        if 'state' in p:
            value=p['state'][0];ok=value.isdigit() and int(value)<len(screens[sid]['states']);check(ok,'deep_link_state',href)
            if ok:deep_states.add((sid,int(value),aspect))
        elif 'action' not in p and 'fx' not in p:deep_bases.add((sid,aspect))
        if 'action' in p:
            actor=p.get('actor',['daotong'])[0];skin=p.get('skin',['base'])[0];action=p['action'][0]
            check(actor in index['actors'] and action in ['idle','think','play','win','lose'],'deep_link_motion',href)
            if skin!='base':check(any(c['id']==skin for c in index['costumes']),'deep_link_skin',href)
            actions.add((actor,skin,action))
        if 'fx' in p:fx.add(p['fx'][0]);check(any(f['id']==p['fx'][0] for f in index['fx']),'deep_link_fx',href)
    elif tag=='img' and target.suffix=='.png':gallery.add(target.relative_to(ROOT).as_posix())
check(len(deep_states)==446,'full_state_review_links',len(deep_states))
check(len(deep_bases)==120,'full_screen_review_links',len(deep_bases))
check(len(actions)==45,'motion_review_links',len(actions))
check(len(fx)==12,'fx_review_links',len(fx))
adopted=read('assets/game/manifest.json')['assets']
check(gallery=={a['file'] for a in adopted},'complete_adopted_art_gallery',len(gallery))
font=read('assets/game/font-requirements.json')
for e in font['inputEvidence']+[font['css'],font['characterSet']]:check(digest(e['file'])==e['sha256'],'font_requirement_hash',e['file'])
check(not font['targetGlyphCoverageVerified'] and not font['downloadedFonts'],'font_acceptance_boundary','actual device still requires review')
for file,key,value in [('docs/RUNTIME_INTEGRATION_VALIDATION.json','status','passed_static_and_mock_execution'),('docs/CHARACTER_PLAYER_VALIDATION_20261127.json','status','passed_node_lifecycle_checks'),('docs/STATE_SEMANTICS_VALIDATION_20261127.json','status','passed_node_state_semantics')]:
    r=read(file);check(r[key]==value,'current_simulation_report',file)
check(status['userArtApproval'] is False and status['productionRuntimeVerified'] is False and status['wholeGameArtCompletion'] is False,'approval_boundary','no synthetic visual/client approval')
scope=status['deliveryScope']
check(scope['userClarification']=='不用管客户端' and scope['clientIntegrationInScope'] is False and scope['targetClientAcceptanceRequiredForThisDelivery'] is False and scope['exactReferenceClientVersionRequiredForThisDelivery'] is False and scope['artFileSetComplete'] is True,'user_art_delivery_scope','Client integration is excluded by explicit user clarification, while human art approval remains pending.')
runtime_report=read('docs/RUNTIME_INTEGRATION_VALIDATION.json')
for kind,expected in [('state-picker-roundtrip',60),('custom-row-feedback',6),('event-banner-description',3)]:
    check(sum(x['kind']==kind and x['passed'] for x in runtime_report['findings'])==expected,'preview_interaction_regression',kind)
native=read('preview/native-playback-20261128/manifest.json')
check(native['counts']=={'uniqueClips':40,'reviewCases':45,'rawFrames':1568,'nativePngKeys':120},'native_offline_coverage',native['counts'])
for e in native['inputEvidence']+native['artifacts']+[native['player'],native['renderScript'],native['packScript'],native['keySourceAuditScript']]:check(digest(e['file'])==e['sha256'],'native_evidence_hash',e['file'])
key_sources=read(native['keySourceReport']['file']);key_cases={c['id']:c for c in key_sources['cases']}
check(key_sources['keysChecked']==120 and key_sources['status']=='passed_exact_key_source_checks_pending_user_review','native_key_source_audit',key_sources['status'])
for c in native['cases']:
    for name,key in c['keyframes'].items():
        derived=read(key['derivation']);expected=key_cases[c['id']]['keyframes'][name]['rasterInputFiles']
        check(sorted(x['file'] for x in derived['rasterInputs'])==sorted(expected),'per_image_actual_sources',key['file'])
check(native['userArtApproval'] is False and native['browserOrGuiUsed'] is False and native['wallClockPlaybackMeasured'] is False,'native_acceptance_boundary','offline pixels are not browser/real-speed/user acceptance')
native_page=ROOT/'preview/native-playback-20261128/index.html';native_links=Links();native_links.refs=[];native_links.feed(native_page.read_text(encoding='utf-8'))
for tag,href in native_links.refs:
    u=urlsplit(href)
    if u.scheme or u.netloc or not u.path:continue
    p=(native_page.parent/unquote(u.path)).resolve();check(p.is_relative_to(ROOT) and p.is_file(),'native_gallery_link',href)
applicability=read('docs/EVIDENCE_APPLICABILITY_20261128.json')
check(not applicability['historicalMotion']['artifactErrors'] and applicability['userArtApproval'] is False,'historical_evidence_boundary','original versions only, no current display approval')
coverage=read('docs/ART_REFERENCE_COVERAGE_20261128.json')
check(coverage['status']=='passed_recorded_reference_coverage_pending_user_visual_review' and not coverage['issues'],'recorded_reference_coverage',coverage['counts'])
for e in coverage['inputEvidence']:check(digest(e['file'])==e['sha256'],'reference_dependency_hash',e['file'])
check(digest(coverage['tool'])==coverage['toolSha256'],'reference_audit_script_hash',coverage['tool'])
for scope,expected in [('adopted',{a['file'] for a in adopted}),('screen-design',{s['referenceDesign'] for s in screens.values()})]:
    entries=[a for a in coverage['artifacts'] if a['scope']==scope]
    check({a['file'] for a in entries}==expected and all(a['recordedPrimaryStyleChainPassed'] for a in entries),'complete_reference_coverage',scope)
check(coverage['userArtApproval'] is False and coverage['productionRuntimeVerified'] is False and coverage['wholeGameArtCompletion'] is False and coverage['browserOrGuiUsed'] is False,'reference_acceptance_boundary','saved records do not constitute visual or target-client approval')
reference_page=ROOT/coverage['galleryValidation']['file'];reference_links=Links();reference_links.refs=[];reference_links.feed(reference_page.read_text(encoding='utf-8'))
for tag,href in reference_links.refs:
    u=urlsplit(href)
    if u.scheme or u.netloc or not u.path:continue
    p=(reference_page.parent/unquote(u.path)).resolve();check(p.is_relative_to(ROOT) and p.is_file(),'reference_gallery_link',href)
report={'schemaVersion':1,'validatedAt':datetime.now(timezone.utc).isoformat(),'status':'passed_static_checks_pending_user_visual_review' if not errors else 'failed_static_checks','browserOrGuiUsed':False,'visualPass':False,'userArtApproval':False,'targetClientVerified':False,'checks':counts,'errors':errors,'reviewCoverage':{'screens':len(deep_bases),'states':len(deep_states),'motionLinks':len(actions),'fxLinks':len(fx),'adoptedArtFiles':len(gallery)},'method':'Current source SHA256, local HTML links and exact query targets, adopted asset set equality, font requirement hashes and existing deterministic Node reports. No browser/layout/rasterization/real-time or client approval.'}
(ROOT/'docs/CURRENT_ART_STATIC_VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
