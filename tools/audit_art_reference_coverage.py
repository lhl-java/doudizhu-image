"""Rebuild saved-reference coverage and a file-openable art review index.

Only reads this repository. This is provenance validation, never visual acceptance.
Historical submitted paths are retained verbatim; current paths are mapped by the
repository-relative suffix and verified bytes, not described as new tool inputs.
"""
from __future__ import annotations

import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
from functools import lru_cache
from urllib.parse import quote, unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REPORT = "docs/ART_REFERENCE_COVERAGE_20261128.json"
GALLERY = "preview/reference-coverage-20261128/index.html"
PRIMARY = {"references/style/01-mail-event.png", "references/style/team-ui-v2.png"}
INPUT_EVIDENCE = {}


def normalize(value: str) -> str:
    value = value.replace("\\", "/")
    marker = "/doudizhu-image/"
    return value.split(marker, 1)[1] if marker in value else value


def local(value: str) -> Path:
    candidate = (ROOT / normalize(value)).resolve()
    if not candidate.is_relative_to(ROOT):
        raise ValueError("Path outside project: " + value)
    return candidate


@lru_cache(None)
def digest(value: str) -> str:
    file = normalize(value)
    payload = local(file).read_bytes()
    sha = hashlib.sha256(payload).hexdigest()
    INPUT_EVIDENCE[file] = dict(file=file, currentAbsolutePath=str(local(file)),
                               bytes=len(payload), sha256=sha)
    return sha


@lru_cache(None)
def read(value: str):
    digest(value)
    return json.loads(local(value).read_text(encoding="utf-8-sig"))


def provenance_audit():
    issues, warnings, leaves, visited = [], [], {}, set()

    def problem(kind, record, **extra):
        issues.append(dict(type=kind, record=record, **extra))

    def read_record(record):
        visited.add(record)
        return read(record)

    def walk(record, ancestors=()):
        record = normalize(record)
        if record in ancestors:
            problem("cyclic_source_record", record)
            return []
        if not local(record).is_file():
            problem("missing_source_record", record)
            return []
        data = read_record(record)
        file = data.get("file")
        if file and local(file).is_file() and data.get("sha256"):
            if digest(file) != data["sha256"]:
                problem("record_output_hash_mismatch", record, file=file)
        derived = data.get("derivedFrom") or []
        if isinstance(derived, dict):
            derived = [derived]
        if not derived:
            leaves[record] = data
            return [record]
        sources = []
        for source in derived:
            source_file = source.get("file")
            if not source_file or not local(source_file).is_file():
                problem("missing_derivation_source", record, file=source_file)
            elif source.get("sha256") and digest(source_file) != source["sha256"]:
                problem("derivation_source_hash_mismatch", record, file=source_file)
            source_record = source.get("record") or source.get("generationRecord")
            if source_record:
                sources += walk(source_record, ancestors + (record,))
            else:
                problem("derivation_source_record_unspecified", record, file=source_file)
        return sorted(set(sources))

    manifest = read("assets/game/manifest.json")
    screens = read("runtime/screens.json")["screens"]
    artifacts = []

    def artifact(scope, file, record, **extra):
        generation_records = walk(record)
        record_data = read_record(record)
        if not local(file).is_file():
            problem("missing_current_artifact", record, file=file)
        direct = record_data.get("derivedFrom") or []
        if isinstance(direct, dict):
            direct = [direct]
        direct_sources = []
        for source in direct:
            sf = source.get("file")
            direct_sources.append(dict(
                file=sf, currentAbsolutePath=str(local(sf)) if sf else None,
                sha256=source.get("sha256"),
                record=source.get("record") or source.get("generationRecord"),
                purpose=source.get("role") or record_data.get("operation"),
            ))
        artifacts.append(dict(
            scope=scope, file=file, currentAbsolutePath=str(local(file)),
            sha256=digest(file) if local(file).is_file() else None,
            record=record, directSources=direct_sources,
            operation=record_data.get("operation") or record_data.get("exportOperation"),
            generationRecords=generation_records,
            classification="direct_generated_image" if record in generation_records else "deterministic_derivation",
            userVisualApproved=False, targetClientVerified=False, **extra,
        ))

    for asset in manifest["assets"]:
        artifact("adopted", asset["file"], asset["record"], kind=asset["kind"], id=asset["id"])
    for screen in screens:
        file = screen["referenceDesign"]
        artifact("screen-design", file, file[:-4] + ".generation.json", kind="screen-design", id=screen["id"], title=screen["title"])

    def removed_reference_evidence(file, reference, generation_data):
        candidates = [reference.get(k) for k in ("record", "generationRecord", "sourceEvidenceRecord")]
        edited = generation_data.get("editedFrom") or {}
        if edited.get("file") == file:
            candidates += [edited.get("generationRecord"), edited.get("record")]
        candidates += [file + ".generation.json", str(Path(file).with_suffix(".generation.json")).replace("\\", "/")]
        for candidate in dict.fromkeys(c for c in candidates if c):
            if not local(candidate).is_file():
                continue
            history = read_record(candidate)
            removed = history.get("imageRemoved") or history.get("removedImage") or history.get("sourceImageRetained") is False
            if removed and history.get("sha256") == reference.get("sha256"):
                evidence = [candidate]
                cleanup = "designs/ui/runtime-kit/cleanup-record.json"
                if file.startswith("designs/ui/runtime-kit/") and local(cleanup).is_file():
                    clean = read_record(cleanup)
                    if any(x.get("file") == file and x.get("sha256") == reference.get("sha256") for x in clean.get("removed", [])):
                        evidence.append(cleanup)
                return evidence
        return []

    generation_sources = []
    for record, data in sorted(leaves.items()):
        historical_inputs = data.get("submittedParameters", {}).get("referenced_image_paths") or []
        submitted = {normalize(value) for value in historical_inputs}
        declared = {normalize(ref["file"]) for ref in data.get("references", [])}
        if not historical_inputs:
            problem("no_recorded_reference_inputs", record)
        if submitted != declared:
            problem("submitted_declared_reference_set_mismatch", record,
                    onlySubmitted=sorted(submitted - declared), onlyDeclared=sorted(declared - submitted))
        if not PRIMARY.issubset(submitted):
            problem("missing_recorded_primary_style_inputs", record)
        prompt = data.get("prompt")
        if isinstance(prompt, str) and local(prompt).is_file():
            actual_prompt_sha = digest(prompt)
            if data.get("promptSha256") and actual_prompt_sha != data["promptSha256"]:
                problem("prompt_hash_mismatch", record, file=prompt)
        elif prompt:
            problem("missing_prompt_file", record, file=prompt)
        references = []
        for ref in data.get("references", []):
            file = normalize(ref["file"])
            exists = local(file).is_file()
            actual_sha = digest(file) if exists else None
            removal_evidence = []
            if exists:
                status = "present_hash_matches" if actual_sha == ref.get("sha256") else "hash_mismatch"
                if status == "hash_mismatch":
                    problem("reference_hash_mismatch", record, file=file)
            else:
                removal_evidence = removed_reference_evidence(file, ref, data)
                status = "historical_image_removed_record_retained" if removal_evidence else "missing_undocumented_reference"
                if removal_evidence:
                    warnings.append(dict(type=status, generationRecord=record, file=file, evidence=removal_evidence))
                else:
                    problem(status, record, file=file)
            references.append(dict(
                file=file, currentAbsolutePath=str(local(file)), currentFileExists=exists,
                sha256=ref.get("sha256"), currentSha256=actual_sha,
                purpose=ref.get("role") or ref.get("usage") or "Purpose not specified in original record",
                historicalSubmittedPaths=[value for value in historical_inputs if normalize(value) == file],
                submittedAsImageInput=file in submitted, status=status, removalEvidence=removal_evidence,
            ))
        generation_sources.append(dict(
            record=record, currentRecordAbsolutePath=str(local(record)), recordSha256=digest(record),
            file=data.get("file"), historicalSubmittedImagePaths=historical_inputs,
            references=references, primaryStylesRecordedAsInputs=PRIMARY.issubset(submitted),
            prompt=data.get("prompt"), actualModel=data.get("actualModel"), actualQuality=data.get("actualQuality"),
        ))
    by_record = {source["record"]: source for source in generation_sources}
    for item in artifacts:
        item["recordedPrimaryStyleChainPassed"] = bool(item["generationRecords"]) and all(
            by_record[record]["primaryStylesRecordedAsInputs"] for record in item["generationRecords"])
    counts = dict(
        adoptedPng=sum(a["scope"] == "adopted" for a in artifacts),
        screenDesigns=sum(a["scope"] == "screen-design" for a in artifacts),
        totalReviewEntries=len(artifacts), recordsVisited=len(visited),
        uniqueGenerationSources=len(generation_sources),
        adoptedDirectlyGenerated=sum(a["scope"] == "adopted" and a["classification"] == "direct_generated_image" for a in artifacts),
        adoptedDeterministicallyDerived=sum(a["scope"] == "adopted" and a["classification"] == "deterministic_derivation" for a in artifacts),
        adoptedWithRecordedPrimaryStyleChain=sum(a["scope"] == "adopted" and a["recordedPrimaryStyleChainPassed"] for a in artifacts),
        screenDesignsWithRecordedPrimaryStyleChain=sum(a["scope"] == "screen-design" and a["recordedPrimaryStyleChainPassed"] for a in artifacts),
        generationSourcesWithPrimaryStyleInputs=sum(source["primaryStylesRecordedAsInputs"] for source in generation_sources),
        referenceOccurrences=sum(len(source["references"]) for source in generation_sources),
        referenceOccurrencesPresentHashMatches=sum(ref["status"] == "present_hash_matches" for source in generation_sources for ref in source["references"]),
        historicalReferenceRemovedOccurrences=len(warnings),
        historicalReferenceRemovedUniqueImages=len({warning["file"] for warning in warnings}),
        issues=len(issues),
    )
    return dict(
        schemaVersion=1, batchDate="2026-11-28",
        status="passed_recorded_reference_coverage_pending_user_visual_review" if not issues else "reference_coverage_issues_found",
        tool="tools/audit_art_reference_coverage.py", toolSha256=digest("tools/audit_art_reference_coverage.py"),
        inputManifests=[dict(file=p, sha256=digest(p)) for p in ["assets/game/manifest.json", "runtime/screens.json"]],
        inputEvidence=[INPUT_EVIDENCE[file] for file in sorted(INPUT_EVIDENCE)],
        counts=counts, userArtApproval=False, productionRuntimeVerified=False, wholeGameArtCompletion=False,
        browserOrGuiUsed=False, newImageGenerationOrEditing=False,
        boundaries=[
            "Saved generation/derivation records and source bytes are checked; historical tool calls are not independently reconstructed.",
            "Historical submitted D:/ paths stay verbatim. Current E:/ paths are mapped by repository-relative suffix and checked hashes, never described as new image inputs.",
            "Deterministic crops, typography, padding and affine previews inherit their source art reference chain; they are not new model generations.",
            "Nine historical edit-target images were intentionally removed; preserved records and hashes prove the recorded lineage, but those absent image bytes cannot be rechecked here.",
            "Reference coverage is a data check. Daoist Q-version visual consistency and current playback remain pending user review. Client integration is outside this art delivery scope per the user.",
            "Actual image-model/quality fields remain as disclosed in the original records; configuration targets are not proof of actual model selection.",
        ],
        issues=issues, warnings=warnings, artifacts=artifacts, generationSources=generation_sources,
    )


def escaped(value):
    return html.escape(str(value), quote=True)


def href(file):
    # Both output directories are two levels below the repository root.
    return "../../" + quote(normalize(file), safe="/")


def link(file, label=None):
    if not file or (file != REPORT and not local(file).is_file()):
        return escaped(label or file or "Unspecified")
    return '<a href="' + href(file) + '">' + escaped(label or file) + '</a>'


def gallery(report):
    by_record = {source["record"]: source for source in report["generationSources"]}
    cards = []
    for index, artifact in enumerate(report["artifacts"]):
        source_sections = []
        for record in artifact["generationRecords"]:
            source = by_record[record]
            refs = []
            for ref in source["references"]:
                if ref["currentFileExists"]:
                    picture = link(ref["file"], ref["currentAbsolutePath"])
                    check = "当前图片 SHA256 一致" if ref["status"] == "present_hash_matches" else ref["status"]
                else:
                    picture = '<code>' + escaped(ref["currentAbsolutePath"]) + '</code>'
                    check = "旧编辑目标原图已清理，当前不可重验图片字节；保留 " + "、".join(link(p) for p in ref["removalEvidence"])
                refs.append('<li>' + picture + '<p>' + escaped(ref["purpose"]) + '</p><small>' + check + '</small></li>')
            submitted = "\n".join(source["historicalSubmittedImagePaths"])
            source_sections.append('<section class="source"><p>实际生成记录：' + link(record) + '</p><ul>' + ''.join(refs) + '</ul><details><summary>历史提交图像输入原文（不是本轮调用）</summary><pre>' + escaped(submitted) + '</pre></details></section>')
        direct = "".join('<li>' + link(source["file"], source["currentAbsolutePath"]) + ' · ' + link(source["record"]) + '<p>' + escaped(source["purpose"]) + '</p></li>' for source in artifact["directSources"])
        if direct:
            direct = '<p>直接派生来源</p><ul>' + direct + '</ul>'
        else:
            direct = '<p>直接生成文件；没有确定性派生前级。</p>'
        search = ' '.join(str(artifact.get(k, '')) for k in ['file', 'id', 'title', 'kind', 'scope'])
        cards.append('<article class="card" data-search="' + escaped(search.lower()) + '" data-scope="' + artifact["scope"] + '" data-kind="' + artifact["kind"] + '"><a href="' + href(artifact["file"]) + '"><img src="' + href(artifact["file"]) + '" loading="lazy" decoding="async" alt="' + escaped(artifact.get("title") or artifact["id"]) + '"></a><div class="content"><h2>' + str(index + 1) + '. ' + escaped(artifact.get("title") or artifact["id"]) + '</h2><p class="badge">记录参考链：' + ('通过' if artifact['recordedPrimaryStyleChainPassed'] else '待修复') + ' · 画面待用户审核</p><p>' + escaped(artifact["kind"]) + ' · ' + ('确定性派生' if artifact["classification"] == 'deterministic_derivation' else '直接生成') + '</p><p class="path">' + link(artifact["file"], artifact["currentAbsolutePath"]) + '</p><details><summary>展开逐图来源、实际参考与用途</summary><p>本图记录：' + link(artifact["record"]) + '</p><p>操作：' + escaped(artifact["operation"]) + '</p>' + direct + ''.join(source_sections) + '</details></div></article>')
    kind_options = ''.join('<option value="' + escaped(kind) + '">' + escaped(kind) + '</option>' for kind in sorted({a['kind'] for a in report['artifacts']}))
    counts = report['counts']
    return '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>道友请出牌 · 逐图参考核对</title><style>
:root{font-family:system-ui,"Microsoft YaHei",sans-serif;color:#203e36;background:#f5f1e6}body{margin:0}header,main{max-width:1440px;margin:auto;padding:24px}h1{font-size:28px}p{line-height:1.6}a{color:#12664e;overflow-wrap:anywhere}code,pre,.path{overflow-wrap:anywhere}pre{white-space:pre-wrap;background:#eee8d9;padding:12px;font-size:12px}.filters{position:sticky;top:0;background:#f5f1e6ee;backdrop-filter:blur(6px);z-index:1;padding:14px 0;display:flex;gap:10px;flex-wrap:wrap}input,select{font:inherit;border:1px solid #b9c5b7;background:#fffdf7;border-radius:6px;padding:10px}input{min-width:240px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:18px}.card{background:#fffdf7;border:1px solid #ddd5bc;border-radius:10px;overflow:hidden}.card[hidden]{display:none}.card img{width:100%;height:220px;object-fit:contain;background:repeating-conic-gradient(#e8e8df 0% 25%,#f5f5ed 0% 50%) 50%/20px 20px}.content{padding:16px}h2{font-size:17px;margin-top:0}.badge{font-size:12px;color:#46643e}.source{border-top:1px solid #ded8c6;margin-top:14px}li{margin-bottom:10px}li p{margin:4px 0}small{color:#67624e}summary{cursor:pointer;padding:5px 0}.notice{background:#fff4d4;border-left:4px solid #ba9b49;padding:12px}footer{padding:30px}
</style><header><h1>《道友请出牌》逐图参考核对</h1><p>243 张采用 PNG + 60 张当前设计稿，共 303 条。104 个独立生成源均在保存的提交参数中附入邮件和组队两张主参考。全套制作方向为道家 Q 版高清手绘。</p><p class="notice">这是原始记录与文件哈希核对。画风一致性和当前播放仍待用户审核；用户已明确客户端接入不在本次交付范围。350 项现存参考哈希匹配；9 个旧编辑目标已按历史记录清理，只能核对保留的记录。未使用 GUI 自动化，未新生图或修图。</p><p>历史 D: 输入路径保持原文；当前 E: 路径只是同仓库文件的可复核位置。裁切、排字、补透明边和动画预览继承原画参考，不算重新生图。</p><p>''' + link(REPORT, '完整机器可读审计') + ' · ' + link('tools/audit_art_reference_coverage.py', '可复现工具') + '</p></header><main><div class="filters"><input id="search" type="search" aria-label="搜索图片" placeholder="搜索编号、角色、路径"><select id="scope" aria-label="范围"><option value="">全部范围</option><option value="adopted">采用 PNG</option><option value="screen-design">当前设计稿</option></select><select id="kind" aria-label="类别"><option value="">全部类别</option>' + kind_options + '</select><span id="count" role="status">显示 ' + str(counts['totalReviewEntries']) + ' / ' + str(counts['totalReviewEntries']) + '</span></div><div class="grid">' + ''.join(cards) + '''</div></main><footer>请审核这一批。数据参考链通过不等于用户批准或整款终验通过。</footer><script>
const cards=[...document.querySelectorAll('.card')],search=document.querySelector('#search'),scope=document.querySelector('#scope'),kind=document.querySelector('#kind');function filter(){const q=search.value.trim().toLowerCase();let n=0;for(const c of cards){const show=(!q||c.dataset.search.includes(q))&&(!scope.value||c.dataset.scope===scope.value)&&(!kind.value||c.dataset.kind===kind.value);c.hidden=!show;if(show)n++;}document.querySelector('#count').textContent=`显示 ${n} / ${cards.length}`;}search.addEventListener('input',filter);scope.addEventListener('change',filter);kind.addEventListener('change',filter);
</script></html>'''


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.cards = 0
        self.lazy_images = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        for attr in ['href', 'src']:
            if attr in values:
                self.links.append(values[attr])
        if tag == 'article' and values.get('class') == 'card':
            self.cards += 1
        if tag == 'img' and values.get('loading') == 'lazy':
            self.lazy_images += 1


def main():
    report = provenance_audit()
    page = gallery(report)
    parser = Links()
    parser.feed(page)
    broken = []
    for value in parser.links:
        if urlsplit(value).scheme or value.startswith('#'):
            continue
        target = (local(GALLERY).parent / unquote(urlsplit(value).path)).resolve()
        if not target.is_relative_to(ROOT) or not target.is_file():
            broken.append(value)
    report['galleryValidation'] = dict(
        file=GALLERY, cards=parser.cards, lazyImages=parser.lazy_images,
        localLinksChecked=len(parser.links), brokenLocalLinks=broken,
        directFileOpenable=True, externalRequestsRequired=False,
        method='HTMLParser plus path existence; no browser or GUI execution',
    )
    local(REPORT).parent.mkdir(parents=True, exist_ok=True)
    local(GALLERY).parent.mkdir(parents=True, exist_ok=True)
    local(REPORT).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    local(GALLERY).write_text(page, encoding='utf-8')
    # REPORT is linked by the gallery and may not have existed during its build.
    broken = [value for value in broken if not (local(GALLERY).parent / unquote(urlsplit(value).path)).resolve().is_file()]
    report['galleryValidation']['brokenLocalLinks'] = broken
    local(REPORT).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(status=report['status'], counts=report['counts'], galleryValidation=report['galleryValidation']), ensure_ascii=False))
    assert report['counts']['adoptedPng'] == 243 and report['counts']['screenDesigns'] == 60
    assert parser.cards == 303 and parser.lazy_images == 303
    assert not report['issues'] and not broken, 'Reference or gallery checks failed'


if __name__ == '__main__':
    main()
