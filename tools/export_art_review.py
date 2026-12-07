"""Package the current art review for offline viewing."""

from argparse import ArgumentParser
from collections import Counter, deque
from hashlib import file_digest
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path, PurePosixPath
import json
import os
import posixpath
import re
from urllib.parse import parse_qs, unquote, urlencode, urlsplit
from zipfile import ZipFile

from PIL import Image

from export_launch_art import BRAND, PLATFORM_BRAND, ROOT, file_path, hash_bytes, json_bytes, member, read, safe_archive_name

DEFAULT_ZIP = '.work/delivery/daoyou-doudizhu-art-review.zip'
REPORT = 'docs/ART_OFFLINE_REVIEW_VALIDATION.json'
CATALOG = 'preview/full-launch-art/catalog.js'
FULL_REVIEW = 'preview/full-launch-art/index.html'
ACTOR_REVIEW = 'preview/native-playback-20261128/index.html'
PROVENANCE = 'docs/UI_SIX_PROVENANCE_20261206.json'
PORTAL = 'preview/review-current.html'
INTERACTION_GENERATIONS = tuple(
    f'designs/ui/table-emotes-20261206/{name}-native-v1.png.generation.json'
    for name in ('gourd', 'thunder')
)
LEGACY_PAGES = {
    'preview/index.html': 'index.html',
    'preview/review-20261111/index.html': FULL_REVIEW,
    'preview/review-20261111/motion/index.html': ACTOR_REVIEW,
    'preview/review-20261128/index.html': FULL_REVIEW,
    'preview/review-20261130/index.html': 'preview/release-art-20261206/index.html',
    'assets/animations/characters/index.html': ACTOR_REVIEW,
    'runtime/art-preview.html': FULL_REVIEW,
}
LINK_ATTRS = {'href', 'src', 'poster', 'data-play', 'data-review'}
CSS_URL = re.compile(r'''\burl\(\s*["']?([^\s()"']+)["']?\s*\)''')
HTML_HREF = re.compile(r'''(?P<attr>\bhref\s*=)(?P<quote>["'])(?P<value>[^"']*)(?P=quote)''')


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = set(CSS_URL.findall(text))
        self.fragments = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in LINK_ATTRS:
                self.links.add(value)
            if value and (name == 'id' or tag == 'a' and name == 'name'):
                self.fragments.add(value)


def resolve(origin, url):
    parts = urlsplit(url)
    if parts.netloc or parts.scheme:
        return None, None
    target = posixpath.normpath(posixpath.join(posixpath.dirname(origin), unquote(parts.path))) if parts.path else origin
    safe_archive_name(target)
    return target, unquote(parts.fragment)


def archive_page(name, data):
    def replace_link(match):
        target, _ = resolve(name, match['value'])
        if target not in LEGACY_PAGES:
            return match[0]
        url = posixpath.relpath(LEGACY_PAGES[target], posixpath.dirname(name))
        if target == 'runtime/art-preview.html':
            params = parse_qs(urlsplit(match['value'].replace('&amp;', '&')).query)
            route = {key: params[key][0] for key in ('screen', 'state') if key in params}
            if 'aspect' in params:
                route['ratio'] = params['aspect'][0]
            if route:
                url += '#' + urlencode(route)
        return f'{match["attr"]}{match["quote"]}{escape(url)}{match["quote"]}'

    return HTML_HREF.sub(replace_link, data)


def read_catalog(data):
    prefix = 'globalThis.LAUNCH_ART_CATALOG = '
    if not data.startswith(prefix):
        raise ValueError('Invalid offline catalog')
    catalog = json.loads(data[len(prefix):].strip().removesuffix(';'))
    paths = set()
    for screen in catalog['screens']:
        for section in ('views', 'records'):
            paths.update(screen[section].values())
        for state in screen['states']:
            for section in ('backdrops', 'backdropRecords'):
                paths.update(state.get(section, {}).values())
            if 'atlas' in state:
                paths.add(state['atlas']['file'])
    return paths, catalog


def evidence():
    references = {}
    for row in read(PROVENANCE)['assets']:
        for record in (row['native'], row['prompt'], *row['invocation']['references']):
            references[record['file']] = record['sha256']
    for name in INTERACTION_GENERATIONS:
        record = read(name)
        references[record['file']] = record['sha256']
        references[record['prompt']] = record['promptSha256']
        for reference in record['references']:
            references[reference['file']] = reference['sha256']
    for manifest in (BRAND, PLATFORM_BRAND):
        brand = read(manifest)
        for row in brand['exports']:
            references[row['file']] = row['sha256']
            for source in row['derivedFrom']:
                references[source['file']] = source['sha256']
        if 'review' in brand:
            row = brand['review']
            references[row['file']] = row['sha256']
    return references


def collect_members():
    refs = evidence()
    platform = read(PLATFORM_BRAND)
    brand_proof = [row['record'] for row in read(BRAND)['exports']]
    pending = deque(['index.html', BRAND, PLATFORM_BRAND, platform['source']['record'],
                     *brand_proof, *INTERACTION_GENERATIONS, *refs])
    files = {}
    while pending:
        name = pending.popleft()
        if name in files:
            continue
        if name == 'index.html':
            data = file_path('review-launch-art.html').read_text(encoding='utf-8')
        elif name == PORTAL:
            data = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>美术审核</title><meta http-equiv="refresh" content="0; url=../index.html"><a href="../index.html">返回美术审核总览</a></html>'
        elif name.endswith('.html'):
            data = archive_page(name, file_path(name).read_text(encoding='utf-8'))
        else:
            path = file_path(name)
            if name in refs and hash_bytes(path.read_bytes()) != refs[name]:
                raise ValueError(f'Provenance checksum differs: {name}')
            files[name] = path
            if name == CATALOG:
                links, _ = read_catalog(path.read_text(encoding='utf-8'))
                pending.extend(resolve(name, link)[0] for link in sorted(links))
            continue
        files[name] = data.encode('utf-8')
        pending.extend(target for target, _ in (resolve(name, link) for link in sorted(Page(data).links)) if target)
    return files, refs


def verify(path):
    with ZipFile(path) as archive:
        members = archive.namelist()
        manifest = json.loads(archive.read('manifest.json'))
        assert len(members) == len(set(members))
        assert set(members) == set(manifest['files']) | {'manifest.json'}
        pages, formats = {}, Counter()
        for name, expected in manifest['files'].items():
            safe_archive_name(name)
            data = archive.read(name)
            assert {'bytes': len(data), 'sha256': hash_bytes(data)} == expected, name
            extension = PurePosixPath(name).suffix.lower()
            if extension == '.html':
                pages[name] = Page(data.decode('utf-8'))
            if extension in ('.png', '.webp', '.jpg', '.jpeg'):
                with Image.open(BytesIO(data)) as image:
                    image.load()
                    formats[image.format] += 1
                    if getattr(image, 'is_animated', False):
                        image.seek(image.n_frames - 1)
                        image.load()
                        formats['animated'] += 1
        paths, catalog = read_catalog(archive.read(CATALOG).decode('utf-8'))
        screen_states = {row['id']: {str(state['index']) for state in row['states']} for row in catalog['screens']}
        links = 0
        for name, page in pages.items():
            for url in page.links:
                target, fragment = resolve(name, url)
                if target:
                    assert target in manifest['files'], (name, url)
                    if target == FULL_REVIEW and '=' in fragment:
                        params = {key: values[0] for key, values in parse_qs(fragment).items()}
                        assert params['screen'] in screen_states, (name, url)
                        assert 'state' not in params or params['state'] in screen_states[params['screen']], (name, url)
                        assert 'ratio' not in params or params['ratio'] in catalog['views'], (name, url)
                    elif fragment and target in pages:
                        assert fragment in pages[target].fragments, (name, url)
                    links += 1
        for url in paths:
            assert resolve(CATALOG, url)[0] in manifest['files'], url
        for name, checksum in manifest['evidence'].items():
            assert manifest['files'][name]['sha256'] == checksum, name
        return {
            'checkedArchiveEntries': len(manifest['files']), 'htmlPages': len(pages),
            'verifiedStaticLocalLinks': links, 'verifiedCatalogPaths': len(paths),
            'screens': len(screen_states), 'states': sum(map(len, screen_states.values())), 'decodedImages': dict(formats),
            'reviewedEvidenceFiles': len(manifest['evidence']),
        }


def write(output):
    files, refs = collect_members()
    manifest = {'schemaVersion': 1, 'entry': 'index.html', 'files': {}, 'evidence': refs}
    temp = output.with_suffix('.zip.tmp')
    try:
        with ZipFile(temp, 'w', allowZip64=True) as archive:
            for name, item in sorted(files.items()):
                data = item.read_bytes() if isinstance(item, Path) else item
                manifest['files'][name] = {'bytes': len(data), 'sha256': hash_bytes(data)}
                member(archive, name, data)
            member(archive, 'manifest.json', json_bytes(manifest))
        result = verify(temp)
        os.replace(temp, output)
        return result
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', default=DEFAULT_ZIP)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    output = (ROOT / args.out).resolve()
    if not output.is_relative_to(ROOT):
        raise ValueError('The archive must be written inside the art repository.')
    output.parent.mkdir(parents=True, exist_ok=True)
    result = verify(output) if args.verify_only else write(output)
    with output.open('rb') as stream:
        checksum = file_digest(stream, 'sha256').hexdigest()
    report = {'schemaVersion': 1, 'filename': output.name, 'bytes': output.stat().st_size,
              'sha256': checksum, 'entry': 'index.html', 'validation': result, 'userArtApproval': False}
    if not args.verify_only:
        (ROOT / REPORT).write_bytes(json_bytes(report))
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
