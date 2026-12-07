"""Build the 60-screen art review and all canonical state layers."""
from argparse import ArgumentParser
from collections import Counter
from importlib import import_module
from pathlib import Path
import json
import posixpath

from PIL import Image

from launch_art import full_states
from render_launch_art import Artwork, FONT_FILES, ROOT, VIEWS, digest, intersects, publish

OUT = Path('preview/full-launch-art')
CURRENT = Path('preview/launch-visuals-20261206/manifest.json')
EXTENDED_RELEASE = Path('preview/release-mode-art/manifest.json')
STATE_FILE = Path('runtime/state-art.json')
SCOPE = Path('runtime/screens.json')
COPY = Path('runtime/copy.zh-CN.json')
REPORT = Path('docs/FULL_LAUNCH_ART_VALIDATION.json')
REFERENCE_WIDTH = 1440
QUALITY = 87
ATLAS_SIZE = (2048, 1740)
GUTTER = 4
PARTS = ('full_front', 'full_table', 'full_progress', 'full_tools')
REUSED_ART = ('front_door', 'table', 'progression', 'collections')


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, document):
    (ROOT / path).write_text(json.dumps(document, ensure_ascii=False, indent=2)+'\n',
                             encoding='utf-8', newline='\n')


def relative(path):
    return posixpath.relpath(path, OUT.as_posix())


def painters(part_names):
    screens = {}
    states = {}
    for name in part_names:
        module = import_module('launch_art.'+name)
        assert not screens.keys() & module.SCREENS.keys(), name
        screens.update(module.SCREENS)
        overrides = getattr(module, 'STATE_PAINTERS', {})
        assert not states.keys() & overrides.keys(), name
        states.update(overrides)
    return screens, states


def reusable_previews():
    prior = {(item['case'], item['layout']): item for item in read(CURRENT)['compositions']}
    return {fn: {view: prior[case, view] for view in VIEWS}
            for module in REUSED_ART for case, _, fn in import_module('launch_art.'+module).CASES}


def context_painters():
    from launch_art.full_progress import STATE_CONTEXTS as PROGRESSION_CONTEXTS
    from launch_art.full_table import STATE_CONTEXTS
    from launch_art.full_tools import offline_live

    extra = {'offline-table': ('单机练习进行中',offline_live),
             'neutral-feedback': ('春节庭院 · 独立反馈画面',full_states.notice_scene)}
    state_contexts = STATE_CONTEXTS | PROGRESSION_CONTEXTS
    extra.update((key,(title,fn)) for key,title,fn in state_contexts.values())
    direct = {key: spec[0] for key,spec in state_contexts.items()}
    direct['56-offline.state.1'] = 'offline-table'
    if (ROOT / EXTENDED_RELEASE).is_file():
        direct['13-double.state.3'] = 'table-open-hand-confirmed'
    return extra,direct


def paint_contexts(extra):
    rendered = {key:{view: publish(ROOT / OUT / 'screens','56-active-table' if key=='offline-table' else key,
                                   title,'state-context',view,fn,
                                   quality=QUALITY,method=3) for view in VIEWS}
                for key,(title,fn) in extra.items()}
    if (ROOT / EXTENDED_RELEASE).is_file():
        key = 'table-open-hand-confirmed'
        rendered[key] = {entry['layout']:entry for entry in read(EXTENDED_RELEASE)['compositions']
                         if entry['case']==key}
        assert rendered[key].keys()==VIEWS.keys()
    return rendered


def paint_base(screens, painter_by_id, reused):
    copies = read(COPY)['screens']
    rows = {}
    for descriptor in screens:
        ident = descriptor['id']
        title = copies[ident]['title']
        painter = painter_by_id[ident]
        versions = reused.get(painter)
        if versions is None:
            versions = {}
            for view in VIEWS:
                try:
                    versions[view] = publish(ROOT / OUT / 'screens', ident, title, descriptor['template'],
                                             view, painter, quality=QUALITY, method=3)
                except Exception as error:
                    raise ValueError(f'{ident} / {view}: {error}') from error
        rows[ident] = {'title': title, 'template': descriptor['template'], 'views': versions,
                       'reusedArt': painter in reused}
    return rows


def paint_state(state, overrides, direct):
    ident = state['id']
    title, _ = full_states.copy_for(state)
    detail = {'id': ident, 'screen': state['screen'], 'index': state['index'], 'name': state['name'],
              'title': title, 'layout': state['layout']}
    if ident in direct:
        detail.update(mode='context', context=direct[ident])
        return detail,None
    context = state.get('visualBinding', {}).get('stageMode')
    if not context and state['layout'] in ('empty','result'):
        context = 'neutral-feedback'
    if context:
        detail['context'] = context
    if ident in full_states.BASE_EQUIVALENTS and ident not in overrides:
        detail['mode'] = 'base'
        return detail, None
    board = Artwork(REFERENCE_WIDTH, 810)
    board.image = Image.new('RGBA', (REFERENCE_WIDTH, 810))
    try:
        dim = overrides[ident](board, state) if ident in overrides else full_states.paint(board, state)
    except Exception as error:
        raise ValueError(f'{ident}: {error}') from error
    box = board.image.getchannel('A').getbbox()
    if box is None:
        raise ValueError(f'Empty state art: {ident}')
    detail.update(mode='layer', modal=bool(dim), position=[box[0]-REFERENCE_WIDTH//2, box[1]],
                  assetGeometries=board.layers, typesetText=board.texts, checkedBounds=board.guards,
                  derivedFrom=list(board.sources.values()))
    return detail, board.image.crop(box)


def atlas_layout(sizes):
    """Use height-sorted shelves with transparent gutters around each crop."""
    pages = []
    for ident, width, height in sorted(sizes, key=lambda row: (-row[2], -row[1], row[0])):
        found = None
        for page in pages:
            for shelf in page['shelves']:
                x, y, shelf_height = shelf
                if height <= shelf_height and x+width+GUTTER <= ATLAS_SIZE[0]:
                    found = (page, shelf)
                    break
            if found is not None:
                break
            bottom = page['height']+GUTTER
            if bottom+height+GUTTER <= ATLAS_SIZE[1]:
                shelf = [GUTTER, bottom, height]
                page['shelves'].append(shelf)
                found = (page, shelf)
                break
        if found is None:
            shelf = [GUTTER, GUTTER, height]
            page = {'shelves': [shelf], 'tiles': {}, 'height': 0, 'width': 0}
            pages.append(page)
        else:
            page, shelf = found
        x, y, _ = shelf
        page['tiles'][ident] = [x, y, width, height]
        shelf[0] += width+GUTTER
        page['height'] = max(page['height'], y+height)
        page['width'] = max(page['width'], x+width)
    return pages


def paint_states(states, overrides, direct):
    detailed = {}
    tiles = {}
    for state in states:
        detail, tile = paint_state(state, overrides, direct)
        detailed[state['id']] = detail
        if tile is not None:
            tiles[state['id']] = tile
    atlas = []
    for number, page in enumerate(atlas_layout((ident, *image.size) for ident, image in tiles.items()), 1):
        sheet = Image.new('RGBA', (page['width']+GUTTER, page['height']+GUTTER))
        path = OUT / 'states' / f'atlas-{number:02}.webp'
        for ident, rect in page['tiles'].items():
            sheet.alpha_composite(tiles.pop(ident), tuple(rect[:2]))
            detailed[ident]['atlas'] = {'file': path.as_posix(), 'rect': rect}
        sheet.save(ROOT / path, 'WEBP', quality=QUALITY, method=4, exact=True, alpha_quality=100)
        atlas.append({'file': path.as_posix(), 'size': list(sheet.size), 'sha256': digest(ROOT / path),
                      'crops': len(page['tiles'])})
    return detailed, atlas


def show_catalog(manifest):
    states = manifest['states']
    catalog = {'views': VIEWS, 'screens': []}
    for ident, screen in manifest['screens'].items():
        row = {'id': ident, 'name': screen['title'],
               'views': {view: relative(entry['file']) for view, entry in screen['views'].items()},
               'records': {view: relative(entry['record']) for view, entry in screen['views'].items()}, 'states': []}
        for state in states.values():
            if state['screen'] != ident:
                continue
            props = {key: state[key] for key in ('id', 'index', 'name', 'mode')}
            if 'context' in state:
                context = manifest['contexts'][state['context']]
                props['backdrops'] = {view: relative(d['file']) for view,d in context.items()}
                props['backdropRecords'] = {view: relative(d['record']) for view,d in context.items()}
            if props['mode'] == 'layer':
                props.update(position=state['position'], modal=state['modal'],
                             atlas={'file': relative(state['atlas']['file']), 'rect': state['atlas']['rect']})
            row['states'].append(props)
        catalog['screens'].append(row)
    data = 'globalThis.LAUNCH_ART_CATALOG = '+json.dumps(catalog, ensure_ascii=False, separators=(',', ':'))+';\n'
    (ROOT / OUT / 'catalog.js').write_text(data, encoding='utf-8', newline='\n')


def inside(box, container):
    return container[0] <= box[0] < box[2] <= container[2] and container[1] <= box[1] < box[3] <= container[3]


def verify(manifest, screen_data, state_data):
    counts = Counter()
    known = {}
    base_hashes = set()
    actual = manifest['screens']
    detailed = manifest['states']
    assert tuple(actual) == tuple(row['id'] for row in screen_data)
    assert tuple(detailed) == tuple(row['id'] for row in state_data)
    assert all(v == digest(ROOT / k) for k, v in manifest['scopeSha256'].items())

    def verify_sources(record):
        layer_inputs = {x['file'] for x in record['assetGeometries'] if 'file' in x}
        assert {x['file'] for x in record['derivedFrom']} == layer_inputs
        for source in record['derivedFrom']:
            file = source['file']
            if file not in known:
                known[file] = digest(ROOT / file)
            assert known[file] == source['sha256'] and source['purposes'], file

    def verify_base(versions):
        assert versions.keys() == VIEWS.keys()
        for view, data in versions.items():
            path = ROOT / data['file']
            with Image.open(path) as image:
                assert image.format == 'WEBP' and image.size == VIEWS[view], path
                image.load()
            record = read(data['record'])
            assert digest(path) == data['sha256'] == record['sha256'] not in base_hashes, path
            base_hashes.add(record['sha256'])
            assert record['assetGeometries'] and record['typesetText'], path
            for guard in record['checkedBounds']:
                assert inside(guard['rect'], record['safeRect']), (path,guard['purpose'])
            verify_sources(record)
    for row in actual.values():
        verify_base(row['views'])
        counts['baseViews'] += len(row['views'])
        counts['priorBaseScreens' if row['reusedArt'] else 'newBaseScreens'] += 1
    for versions in manifest['contexts'].values():
        verify_base(versions)
        counts['alternateContextViews'] += len(versions)

    atlas = {}
    positions = {}
    _,direct = context_painters()
    for sheet in manifest['atlases']:
        with Image.open(ROOT / sheet['file']) as opened:
            assert opened.size == tuple(sheet['size']) and opened.mode == 'RGBA', sheet['file']
            atlas[sheet['file']] = opened.getchannel('A')
        assert digest(ROOT / sheet['file']) == sheet['sha256'], sheet['file']
        positions[sheet['file']] = []
    for expected in state_data:
        name = expected['id']
        row = detailed[name]
        keys = ('screen', 'index', 'name', 'layout')
        assert tuple(row[k] for k in keys) == tuple(expected[k] for k in keys), name
        assert row['screen'] in actual, name
        if 'context' in row:
            assert manifest['contexts'][row['context']], name
        if row['mode'] == 'context':
            assert direct[name] == row['context'], name
            counts['directContextStates'] += 1
            continue
        if row['mode'] == 'base':
            assert name in full_states.BASE_EQUIVALENTS, name
            counts['baseEquivalentStates'] += 1
            continue
        coords = row['atlas']['rect']
        file = row['atlas']['file']
        x, y, w, h = coords
        sheet = atlas[file]
        bounds = (x, y, x+w, y+h)
        assert inside(bounds, (0, 0, *sheet.size)), name
        assert not any(intersects(bounds, prior) for prior in positions[file]), name
        positions[file].append(bounds)
        assert sheet.crop(bounds).getextrema()[1] > 150, name
        # Transparent one-pixel gutters avoid bleeding from neighboring crops.
        assert sheet.crop((x-1, y, x, y+h)).getbbox() is None, name
        assert sheet.crop((x, y-1, x+w, y)).getbbox() is None, name
        for view, (width, height) in VIEWS.items():
            left, top = row['position']
            left += width//2
            assert inside((left, top, left+w, top+h), (0, 32, width, height-32)), (name, view)
            counts['safeStatePlacements'] += 1
        verify_sources(row)
        text_rows = row['typesetText']
        assert text_rows and not any(old in t['text'] for t in text_rows for old in ('仙豆', '玉珠', '欢乐豆')), name
        counts['stateLayers'] += 1
        counts['stateTextRuns'] += len(text_rows)
    assert all(len(positions[r['file']]) == r['crops'] for r in manifest['atlases'])
    catalog_file = (ROOT / OUT / 'catalog.js').read_text(encoding='utf-8').strip()
    catalog = json.loads(catalog_file.removeprefix('globalThis.LAUNCH_ART_CATALOG = ').removesuffix(';'))
    assert len(catalog['screens']) == len(actual)
    for screen in catalog['screens']:
        links = list(screen['views'].values())+list(screen['records'].values())
        links.extend(s['atlas']['file'] for s in screen['states'] if s['mode'] == 'layer')
        for state in screen['states']:
            links.extend(state.get('backdrops',{}).values())
            links.extend(state.get('backdropRecords',{}).values())
        assert all((ROOT / OUT / k).is_file() for k in links), (screen['id'], links)
    assert sum(len(screen['states']) for screen in catalog['screens']) == len(detailed)
    return dict(screens=len(actual), requiredStates=len(detailed), sourcePngs=len(known),
                stateAtlasPages=len(atlas), **counts)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    screen_data = read(SCOPE)['screens']
    state_data = read(STATE_FILE)['states']
    assert len(screen_data) == 60 and len(state_data) == 223
    for folder in ('screens', 'states'):
        (ROOT / OUT / folder).mkdir(parents=True, exist_ok=True)
    if args.verify_only:
        manifest = read(OUT / 'manifest.json')
    else:
        screen_painters, state_painters = painters(PARTS)
        assert screen_painters.keys() == {k['id'] for k in screen_data}, set(screen_painters)^set(k['id'] for k in screen_data)
        assert state_painters.keys() <= {k['id'] for k in state_data}, set(state_painters)-{k['id'] for k in state_data}
        extra,direct = context_painters()
        state_rows, atlases = paint_states(state_data, state_painters,direct)
        print(f'Built {len(state_rows)} states on {len(atlases)} sheets.', flush=True)
        manifest = {
            'schemaVersion': 1, 'review': 'art_candidate_pending_user_review', 'userArtApproval': False,
            'scopeSha256': {p.as_posix(): digest(ROOT / p) for p in (SCOPE, STATE_FILE, COPY)},
            'stateCoordinateSpace': {'canvas': [REFERENCE_WIDTH, 810],
                                     'atlasOverlayOrigin': 'x relative to canvas center, y relative to top'},
            'fonts': {role: {'file': path.as_posix(), 'sha256': digest(path)} for role, path in FONT_FILES.items()},
            'screens': paint_base(screen_data, screen_painters, reusable_previews()),
            'contexts': paint_contexts(extra),
            'states': state_rows, 'atlases': atlases,
        }
        write(OUT / 'manifest.json', manifest)
        show_catalog(manifest)
    counts = verify(manifest, screen_data, state_data)
    write(REPORT, {
        'schemaVersion': 1, 'status': 'full_launch_art_artifact_verified_pending_user_review',
        'candidate': (OUT / 'index.html').as_posix(), 'manifest': (OUT / 'manifest.json').as_posix(),
        'userArtApproval': False, 'clientCapture': False, 'canvas': VIEWS, 'counts': counts,
        'checks': ['Canonical 60 screen keys and all 223 state keys',
                   'Every base WebP decoded and its PNG source hash verified',
                   'All state overlays use PNG layer sources and independently measured text',
                   'Each state crop fits the atlas and all target canvas placements',
                   'Generated catalog links resolved'],
    })
    print(json.dumps(counts, ensure_ascii=False))


if __name__ == '__main__':
    main()
