"""Compare frozen historical rendering evidence to current source bytes; no GUI."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
read=lambda f:json.loads((ROOT/f).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compare(rows):
    out=[]
    for row in rows:
        p=(ROOT/row['file']).resolve()
        if not p.is_relative_to(ROOT):raise ValueError('Outside project')
        actual=sha(p) if p.is_file() else None
        out.append({'file':row['file'],'recordedSha256':row['sha256'],'currentSha256':actual,'matchesCurrent':actual==row['sha256']})
    return out
baseline=read('preview/review-20261111/evidence/browser-baseline.json')
motion=read('preview/review-20261111/motion/manifest.json')
initial=compare(baseline['sourceEvidence']);final=compare(baseline['sourceEvidenceAfter'])
media_errors=[];package=ROOT/'preview/review-20261111/motion'
for row in motion['artifactFiles']:
    p=(package/row['file']).resolve()
    if not p.is_relative_to(ROOT):raise ValueError('Outside project')
    if not p.is_file() or sha(p)!=row['sha256'] or p.stat().st_size!=row['bytes']:media_errors.append(row['file'])
cases=[]
for row in motion['cases']:
    sources=compare([{'file':f,'sha256':h} for f,h in row['fixedServedSourceHashes'].items()])
    cases.append({'id':row['id'],'group':row['group'],'recordedSources':len(sources),'sameCurrentSources':sum(x['matchesCurrent'] for x in sources),'changedSources':[x for x in sources if not x['matchesCurrent']],'canRepresentWholeCurrentRuntime':bool(sources) and all(x['matchesCurrent'] for x in sources),'visualApproval':False})
doc={'schemaVersion':1,'checkedAt':datetime.now(timezone.utc).isoformat(),'sourceCommit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),'status':'historical_versions_audited_current_visual_review_pending' if not media_errors else 'historical_artifact_errors','browserOrGuiUsed':False,'userArtApproval':False,'targetClientVerified':False,'wholeGameArtCompletion':False,'historicalBrowserBaseline':{'file':'preview/review-20261111/evidence/browser-baseline.json','captureConditions':baseline['summary']['captureCount'],'sourceChangedDuringOriginalRun':baseline['summary']['sourceChanged'],'initialSourceComparison':initial,'finalSourceComparison':final,'applicability':'Frozen historical conditions only. A mixed-source baseline is not a current-version browser display pass.'},'historicalMotion':{'manifest':'preview/review-20261111/motion/manifest.json','cases':len(cases),'fullyMatchingCurrentRuntimeCases':sum(c['canRepresentWholeCurrentRuntime'] for c in cases),'publishedArtifactsChecked':len(motion['artifactFiles']),'artifactErrors':media_errors,'caseComparison':cases,'applicability':'Original WebM/WebP/keyframes remain historical, byte-verified evidence for their recorded inputs. Changed JS/player/CSS prevents treating them as current-runtime acceptance.'},'currentEvidence':{'staticReferences':'docs/CURRENT_ART_STATIC_VALIDATION.json','nodeLifecycle':'docs/CHARACTER_PLAYER_VALIDATION_20261127.json','nodeStateSemantics':'docs/STATE_SEMANTICS_VALIDATION_20261127.json','nativePixelExport':'preview/native-playback-20261128/manifest.json','nativePixelBoundary':'Offline actual player pixels only. Native Canvas is not browser CSS or target-engine rendering; encoded frame times are not wall-clock playback measurements.'},'remaining':['User visual/animation review of current complete batch.','Actual target-client project/platform, fonts, safe area, import and performance acceptance.','Exact mobile source-client version/build if source comparison is required.']}
(ROOT/'docs/EVIDENCE_APPLICABILITY_20261128.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':doc['status'],'baselineConditions':doc['historicalBrowserBaseline']['captureConditions'],'motionCases':len(cases),'fullyMatchingCurrentRuntimeCases':doc['historicalMotion']['fullyMatchingCurrentRuntimeCases'],'publishedArtifactsChecked':len(motion['artifactFiles']),'artifactErrors':media_errors}))
raise SystemExit(bool(media_errors))
