"""Export the adopted font stacks and required character set without font downloads."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
contract_file='assets/ui/runtime-kit/font-contract.json'
contract=json.loads((ROOT/contract_file).read_text(encoding='utf-8-sig'))
sources=[contract_file,'runtime/screens.json','runtime/copy.zh-CN.json','runtime/state-art.json','runtime/art-preview.js','runtime/state-art.mjs','runtime/table-art.mjs','assets/ui/runtime-kit/extended-mode-bindings.json']
css=['/* Derived from assets/ui/runtime-kit/font-contract.json. No font bytes bundled. */',':root{']
for role,stack in contract['stacks'].items():
    fonts=','.join(v if v in ['serif','sans-serif','monospace'] else json.dumps(v,ensure_ascii=False) for v in stack)
    css.append('--art-font-'+role+':'+fonts+';')
css+=['}','body{font-family:var(--art-font-body)}','.title,.big-result,.state-art h2{font-family:var(--art-font-heading)}','.badge,.table-clock,.round-timer,.state-rank-loss{font-family:var(--art-font-numeric);font-variant-numeric:tabular-nums}']
css_file='runtime/font-contract.css'
(ROOT/css_file).write_text('\n'.join(css)+'\n',encoding='utf-8')
characters=set()
for f in sources:
    characters.update(c for c in (ROOT/f).read_text(encoding='utf-8-sig') if not c.isspace() and ord(c)>=32)
ordered=''.join(sorted(characters,key=ord))
charset_file='assets/game/font-characters.txt'
(ROOT/charset_file).write_text(ordered+'\n',encoding='utf-8')
evidence=lambda f:{'file':f,'sha256':hashlib.sha256((ROOT/f).read_bytes()).hexdigest()}
report={'schemaVersion':1,'status':'exported_requirements_pending_target_font_review','source':contract_file,'stacks':contract['stacks'],'bundledFontFiles':[],'downloadedFonts':False,'css':evidence(css_file),'characterSet':{**evidence(charset_file),'uniqueCodepoints':len(characters),'method':'Superset of UTF-8 JSON and source text codepoints, including source punctuation. Not a font glyph-coverage pass.'},'inputEvidence':[evidence(f) for f in sources],'targetOperatingSystem':None,'installedTargetFontResolved':False,'targetGlyphCoverageVerified':False,'userArtApproval':False,'validationRequired':contract['validationRequired'],'limits':['Actual Android/iOS font availability, glyph shapes and line breaking require target-client review.','No native font files are bundled or downloaded.','Font sizes retain current preview layout; font-contract logical sizes remain client-integration guidance.']}
(ROOT/'assets/game/font-requirements.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'uniqueCodepoints':len(characters),'css':css_file,'characterSet':charset_file}))
